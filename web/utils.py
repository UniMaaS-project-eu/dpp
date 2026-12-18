import requests
import logging
import config
import time

# Get logger instance that will use the configuration from main.py
logger = logging.getLogger(__name__)

# Global session for HTTP requests
httpSession = requests.Session()

def buildURL(base, params):
    return f"{base}?{'&'.join([f'{key}={value}' for key, value in params.items()])}"


def toSerializableValue(value):
    if hasattr(value, "isoformat"):
        return value.isoformat()
    return value

def fillInData(form, productModel, modelKey=None, userEmail=None):
    """
    Build NGSI-LD payload from the form data and product model.
    Combines fixed fields (from model), dynamic fields (from form), and lifecycle defaults.
    """
    from product_models import (
        getLifecycleDefaults,
        getModelDynamicFields,
        getModelServiceFields,
        getModelIdField,
        SERVICE_FIELD_UNIT_CODES,
    )

    idField = getModelIdField(modelKey) if modelKey else "partNumber"
    idFieldObj = getattr(form, idField, None)
    instanceId = str(idFieldObj.data).strip() if idFieldObj and idFieldObj.data is not None else ""
    if not instanceId:
        raise ValueError(f"Missing required identifier field: {idField}")

    lifecycleDefaults = getLifecycleDefaults(modelKey)
    dynamicFields = getModelDynamicFields(modelKey) if modelKey else []
    serviceFields = getModelServiceFields(modelKey) if modelKey else []

    data = {
        "@context": [
            "https://uri.etsi.org/ngsi-ld/v1/ngsi-ld-core-context.jsonld"
        ],
        "id": f"urn:ngsi-ld:Product:{instanceId}",
        "type": "Product",
        idField: {"type": "Property", "value": instanceId},
    }

    if "manufacturingDate" in dynamicFields and form.manufacturingDate.data is not None:
        data["manufacturingDate"] = {
            "type": "Property",
            "value": toSerializableValue(form.manufacturingDate.data),
        }

    if "status" in lifecycleDefaults:
        data["status"] = {"type": "Property", "value": toSerializableValue(lifecycleDefaults["status"])}
    if "condition" in lifecycleDefaults:
        data["condition"] = {"type": "Property", "value": toSerializableValue(lifecycleDefaults["condition"])}

    if "numberOfUses" in lifecycleDefaults:
        data["numberOfUses"] = {
            "type": "Property",
            "value": toSerializableValue(lifecycleDefaults["numberOfUses"]),
        }

    modelMetadataKeys = {
        "dynamicFields",
        "serviceFields",
        "lifecycleDefaults",
        "hasReturnRatio",
        "additionalFixedFields",
        "requiredFixedFields",
        "lifecycleExcludedFields",
        "idField",
    }

    for fieldName, fieldValue in productModel.items():
        if fieldName in modelMetadataKeys:
            continue
        if fieldValue is None:
            continue

        payload = {"type": "Property", "value": toSerializableValue(fieldValue)}
        if fieldName == "manufacturingCarbonFootprint":
            payload["unitCode"] = "KGM"

        data[fieldName] = payload

    currentLocation = None
    if "currentLocation" in dynamicFields:
        currentLocation = form.currentLocation.data
    elif lifecycleDefaults.get("currentLocation") not in [None, ""]:
        currentLocation = lifecycleDefaults.get("currentLocation")

    if currentLocation not in [None, ""]:
        data["currentLocation"] = {"type": "Property", "value": toSerializableValue(currentLocation)}

    lifecycleCF = lifecycleDefaults.get("lifecycleCarbonFootprint")
    if lifecycleCF is None:
        lifecycleCF = productModel.get("manufacturingCarbonFootprint")
    if lifecycleCF is None and "manufacturingCarbonFootprint" in serviceFields:
        lifecycleCF = form.manufacturingCarbonFootprint.data
    if lifecycleCF is not None:
        data["lifecycleCarbonFootprint"] = {
            "type": "Property",
            "value": toSerializableValue(lifecycleCF),
            "unitCode": "KGM",
        }

    lastMaintenanceDate = lifecycleDefaults.get("lastMaintenanceDate")
    if lastMaintenanceDate is not None:
        formattedLastMaintenance = toSerializableValue(lastMaintenanceDate)
        data["lastMaintenanceDate"] = {"type": "Property", "value": formattedLastMaintenance}

    for fieldName, fieldValue in lifecycleDefaults.items():
        if fieldName in data:
            continue
        if fieldValue in [None, ""]:
            continue
        data[fieldName] = {"type": "Property", "value": toSerializableValue(fieldValue)}

    if productModel.get("hasReturnRatio") and form.returnRatio.data is not None:
        data["returnRatio"] = {"type": "Property", "value": form.returnRatio.data}

    # Instance/dynamic fields from the form (except the id field already set)
    for fieldName in dynamicFields:
        if fieldName == idField:
            continue
        field = getattr(form, fieldName, None)
        if not field:
            continue
        if field.data in [None, ""]:
            continue
        payload = {"type": "Property", "value": toSerializableValue(field.data)}
        unitCode = SERVICE_FIELD_UNIT_CODES.get(fieldName)
        if unitCode:
            payload["unitCode"] = unitCode
        data[fieldName] = payload

    for fieldName in serviceFields:
        field = getattr(form, fieldName, None)
        if not field:
            continue
        if field.data in [None, ""]:
            continue
        payload = {"type": "Property", "value": toSerializableValue(field.data)}
        unitCode = SERVICE_FIELD_UNIT_CODES.get(fieldName)
        if unitCode:
            payload["unitCode"] = unitCode
        data[fieldName] = payload

    if userEmail:
        data["registeredBy"] = {"type": "Property", "value": userEmail}

    return data

ADMIN_ROLES = ("admin", "dpp_admin")
# Legacy local role that still grants full register access across pilots
LEGACY_FULL_ACCESS_ROLES = ("testRole1",)
PILOT_ROLES = ("adient", "catone", "aegean", "anv")
DEMO_FULL_ACCESS_EMAILS = ("demo@test.com",)


def getUserRoles(userinfo):
    return list(userinfo.get("roles") or [])


def isAdminUser(userinfo):
    userRoles = set(getUserRoles(userinfo))
    userEmail = (userinfo.get("email") or "").strip().lower()
    return bool(userRoles.intersection(ADMIN_ROLES)) or userEmail in DEMO_FULL_ACCESS_EMAILS


def hasFullModelAccess(userinfo):
    """Admin, demo, or legacy testRole1 can register/edit any pilot model."""
    userRoles = set(getUserRoles(userinfo))
    return isAdminUser(userinfo) or bool(userRoles.intersection(LEGACY_FULL_ACCESS_ROLES))


def getAllowedPilotRoles(userinfo):
    if hasFullModelAccess(userinfo):
        return set(PILOT_ROLES)
    return set(getUserRoles(userinfo)).intersection(PILOT_ROLES)


def getAllowedModelKeys(userinfo):
    from product_models import PRODUCT_MODELS, getModelPilotRole

    if hasFullModelAccess(userinfo):
        return set(PRODUCT_MODELS.keys())

    allowedPilots = getAllowedPilotRoles(userinfo)
    return {
        key for key in PRODUCT_MODELS.keys()
        if getModelPilotRole(key) in allowedPilots
    }


def canRegisterProduct(userinfo, rolesToCheck=None):
    """True if the user may open product registration (any allowed model)."""
    if rolesToCheck:
        # Backward-compatible call sites that pass an explicit role list
        userRoles = getUserRoles(userinfo)
        userEmail = (userinfo.get("email") or "").strip().lower()
        if userEmail in DEMO_FULL_ACCESS_EMAILS:
            return True
        return any(role in userRoles for role in rolesToCheck)

    return bool(getAllowedModelKeys(userinfo))


def canRegisterModel(userinfo, modelKey):
    return modelKey in getAllowedModelKeys(userinfo)


def canCleanupLegacy(userinfo):
    return isAdminUser(userinfo)


def canEditProduct(userinfo, product, modelKey=None):
    """Owner, admin/demo, or matching pilot role may edit lifecycle fields."""
    if not userinfo:
        return False

    if hasFullModelAccess(userinfo):
        return True

    userEmail = (userinfo.get("email") or "").strip().lower()
    productOwner = (product.get("registeredBy") or "").strip().lower()
    if userEmail and productOwner and userEmail == productOwner:
        return True

    if modelKey and canRegisterModel(userinfo, modelKey):
        return True

    return False


def getBlockchainSyncStatus(idField, instanceId):
    """
    Check whether a product instance is mirrored on the Fabric REST API.
    Returns dict: state in synced|pending|error|unavailable|unknown
    """
    characteristic = (idField or "partNumber").strip() or "partNumber"
    searchTerm = str(instanceId or "").strip()
    if not searchTerm:
        return {"state": "unknown", "httpStatus": None, "detail": "Missing identifier"}

    if not config.apiRestURL:
        return {"state": "unavailable", "httpStatus": None, "detail": "API_REST_URL not configured"}

    url = f"{config.apiRestURL.rstrip('/')}/unimaas/query"
    try:
        response = httpSession.get(
            url,
            params={"characteristic": characteristic, "searchTerm": searchTerm},
            timeout=5,
            verify=False,
        )
        if response.status_code == 200:
            return {"state": "synced", "httpStatus": 200, "detail": "Found on blockchain"}
        if response.status_code == 404:
            return {"state": "pending", "httpStatus": 404, "detail": "Not found yet on blockchain"}
        return {
            "state": "error",
            "httpStatus": response.status_code,
            "detail": (response.text or "")[:200],
        }
    except requests.exceptions.RequestException as exc:
        logger.warning(f"Blockchain sync check failed for {characteristic}={searchTerm}: {exc}")
        return {"state": "unavailable", "httpStatus": None, "detail": str(exc)}

def createSubscription(subscriptionData):
    """
    Create a single subscription in Orion-LD.
    """
    try:
        url = f"{config.orionURL}/ngsi-ld/v1/subscriptions/"
        headers = {'Content-Type': 'application/ld+json'}
        
        subscriptionId = subscriptionData.get('id', 'Unknown')
        response = httpSession.post(url, json=subscriptionData, headers=headers)
        
        if response.status_code == 201:
            logger.info(f"Created subscription: {subscriptionId}")
            return True
        else:
            logger.error(f"Failed to create subscription {subscriptionId}: {response.status_code}")
            return False
            
    except Exception as e:
        logger.error(f"Error creating subscription: {e}")
        return False

def setupOrionSubscriptions():
    """
    Check and create required Orion-LD subscriptions if they don't exist.
    """
    logger.info("Setting up Orion-LD subscriptions")
    
    # Test connection to Orion with retries
    maxRetries = 3
    for attempt in range(1, maxRetries + 1):
        try:
            testUrl = f"{config.orionURL}/version"
            response = httpSession.get(testUrl, timeout=5)
            
            if response.status_code == 200:
                logger.info(f"Connected to Orion-LD on attempt {attempt}")
                break
            else:
                logger.warning(f"Orion-LD connection attempt {attempt} failed: {response.status_code}")
                
        except Exception as e:
            logger.warning(f"Orion-LD connection attempt {attempt} failed: {e}")
            
        if attempt < maxRetries:
            logger.info(f"Waiting 3 seconds before retry...")
            time.sleep(3)
        else:
            logger.error("Cannot connect to Orion-LD after 3 attempts")
            return
    
    # Align with production: Orion notifies /unimaas/sync (upsert), without opType filters.
    # Legacy create/update subscriptions (opType==1/2) are removed if present.
    legacySubscriptionIds = [
        "urn:ngsi-ld:Subscription:Product-Blockchain",
        "urn:ngsi-ld:Subscription:Product-Update",
    ]
    for legacyId in legacySubscriptionIds:
        try:
            deleteUrl = f"{config.orionURL}/ngsi-ld/v1/subscriptions/{legacyId}"
            response = httpSession.delete(deleteUrl, timeout=10)
            if response.status_code in [204, 404]:
                logger.info(f"Removed legacy subscription: {legacyId}")
            else:
                logger.warning(
                    f"Could not remove legacy subscription {legacyId}: "
                    f"{response.status_code} - {response.text}"
                )
        except Exception as e:
            logger.warning(f"Error removing legacy subscription {legacyId}: {e}")

    subscriptionsToCreate = []

    # Same pattern as production Product-Blockchain-Sync
    subscriptionSyncData = {
        "id": "urn:ngsi-ld:Subscription:Product-Blockchain-Sync",
        "type": "Subscription",
        "description": "Notification to sync product on Blockchain (create or update)",
        "entities": [{"type": "Product"}],
        "watchedAttributes": [
            "status", "numberOfUses", "condition", "currentLocation",
            "lastMaintenanceDate", "lifecycleCarbonFootprint",
            "plateNumber", "batchNumber", "driverId", "orderId", "destination",
            "operationalStatus", "maximumPalletCapacity", "refrigeratedVehicle",
            "gpsLocation", "averageSpeed", "remainingDistance", "currentLoad",
            "productType", "provider", "storageCategory", "storageRequirements",
            "expirationDate", "warehouseDock", "storageCell",
            # ANV
            "dimensions", "totalCost", "manufacturingCarbonFootprint",
            "technicalDocumentationReference", "material", "conformityStandards",
            "customizationLevel", "installationDate", "endOfLifeStatus",
            "confidentialityLevel",
            # AEGEAN
            "maintenanceProgramReference", "averageCheckInterval",
            "documentIssueDate", "revisionNumber", "paperSafetyInfo",
            "maintenanceInstructionsURL", "endOfLifeInstructionsURL",
            "technicalDocumentationURL", "certificatesURL", "userManualURL",
            "documentOwner", "manufacturerId", "operatorName",
            "facilityIds", "facilityType",
        ],
        "status": "active",
        "isActive": True,
        "notification": {
            "format": "normalized",
            "endpoint": {
                "uri": f"{config.apiRestURL}/unimaas/sync",
                "accept": "application/json"
            },
            "status": "ok"
        },
        "expiresAt": "2040-01-01T14:00:00.000Z",
        "throttling": 5,
        "@context": "https://uri.etsi.org/ngsi-ld/v1/ngsi-ld-core-context-v1.8.jsonld"
    }

    targetSubscriptions = [subscriptionSyncData]

    # Ensure Sync subscription exists and points to the local API REST URL
    for subscriptionData in targetSubscriptions:
        subscriptionId = subscriptionData["id"]
        expectedUri = subscriptionData["notification"]["endpoint"]["uri"]
        expectedWatched = sorted(subscriptionData.get("watchedAttributes") or [])

        try:
            checkUrl = f"{config.orionURL}/ngsi-ld/v1/subscriptions/{subscriptionId}"
            response = httpSession.get(checkUrl, timeout=10)

            if response.status_code == 200:
                existing = response.json()
                existingUri = (
                    existing.get("notification", {})
                    .get("endpoint", {})
                    .get("uri")
                )
                existingWatched = sorted(existing.get("watchedAttributes") or [])
                needsRecreate = (
                    existingUri != expectedUri
                    or existingWatched != expectedWatched
                )
                if needsRecreate:
                    logger.info(
                        f"Subscription {subscriptionId} outdated "
                        f"(uri={existingUri}, watched={existingWatched}); "
                        f"recreating with uri={expectedUri}"
                    )
                    deleteResponse = httpSession.delete(checkUrl, timeout=10)
                    if deleteResponse.status_code not in [204, 404]:
                        logger.error(
                            f"Failed deleting outdated subscription {subscriptionId}: "
                            f"{deleteResponse.status_code}"
                        )
                        return
                    subscriptionsToCreate.append(subscriptionData)
                else:
                    logger.info(f"Subscription {subscriptionId} exists")
            elif response.status_code == 404:
                subscriptionsToCreate.append(subscriptionData)
            else:
                logger.error(
                    f"Unexpected status checking {subscriptionId}: {response.status_code}"
                )

        except Exception as e:
            logger.error(f"Error checking {subscriptionId}: {e}")

    if subscriptionsToCreate:
        logger.info(f"Creating {len(subscriptionsToCreate)} missing subscriptions")

        for subscriptionData in subscriptionsToCreate:
            success = createSubscription(subscriptionData)
            if not success:
                logger.error("Failed to create subscription - stopping setup")
                return

    logger.info("Orion-LD subscription setup completed")