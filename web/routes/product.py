from flask import Blueprint, render_template, session, flash, redirect, url_for, request
from utils import (
    fillInData,
    httpSession,
    canRegisterProduct,
    canRegisterModel,
    canCleanupLegacy,
    canEditProduct,
    getAllowedModelKeys,
    getBlockchainSyncStatus,
)
from product_models import (
    getProductModel,
    FIXED_FIELD_LABELS,
    PRODUCT_MODELS,
    getGroupedModelChoices,
    getModelDynamicFields,
    getModelServiceFields,
    getModelIdField,
    getModelIdFieldLabel,
    getModelPilot,
    SERVICE_FIELD_LABELS,
    SERVICE_FIELD_UNITS,
    SERVICE_FIELD_DESCRIPTIONS,
    SERVICE_FIELD_TYPES,
    SERVICE_FIELD_CHOICES,
    LIFECYCLE_FIELD_LABELS,
    getLifecycleDefaults,
)

SEARCH_PAGE_SIZE = 20
import config
import forms
import logging
import requests
from datetime import date
from urllib.parse import quote

# Logging and Blueprint setup
logger = logging.getLogger(__name__)
productBP = Blueprint('product', __name__)


def isMissingValue(value):
    if value is None:
        return True
    if isinstance(value, str):
        return value.strip() == ""
    return False


def validateRequiredRegistrationFields(form, fieldNames):
    isValid = True
    for fieldName in fieldNames:
        field = getattr(form, fieldName, None)
        if not field:
            continue
        if isMissingValue(field.data):
            if "This field is required" not in field.errors:
                field.errors.append("This field is required")
            isValid = False
    return isValid


def getProductModelByName(modelName):
    for modelKey, modelConfig in PRODUCT_MODELS.items():
        if modelConfig.get("modelName") == modelName:
            return modelKey, modelConfig
    return None, None


def buildServiceFieldMetadata(serviceFieldKeys):
    metadata = []
    for fieldName in serviceFieldKeys:
        metadata.append({
            "key": fieldName,
            "label": SERVICE_FIELD_LABELS.get(fieldName, fieldName),
            "unit": SERVICE_FIELD_UNITS.get(fieldName, ""),
            "description": SERVICE_FIELD_DESCRIPTIONS.get(fieldName, ""),
            "inputType": SERVICE_FIELD_TYPES.get(fieldName, "text"),
            "choices": SERVICE_FIELD_CHOICES.get(fieldName, []),
        })
    return metadata


def buildDynamicFieldMetadata(dynamicFieldKeys):
    return buildServiceFieldMetadata(dynamicFieldKeys)


def buildAdditionalLifecycleFieldMetadata(lifecycleDefaults):
    excludedFields = {
        "status",
        "numberOfUses",
        "condition",
        "currentLocation",
        "lastMaintenanceDate",
        "lifecycleCarbonFootprint",
    }

    metadata = []
    for fieldName in lifecycleDefaults.keys():
        if fieldName in excludedFields:
            continue
        metadata.append({
            "key": fieldName,
            "label": LIFECYCLE_FIELD_LABELS.get(fieldName, fieldName),
        })

    return metadata


def getProductInstanceId(product, modelKey=None):
    """Resolve display/route ID from model idField (partNumber, plateNumber, batchNumber)."""
    if modelKey:
        idField = getModelIdField(modelKey)
        value = product.get(idField)
        if not isMissingValue(value):
            return str(value).strip()

    for fieldName in ("partNumber", "plateNumber", "batchNumber"):
        value = product.get(fieldName)
        if not isMissingValue(value):
            return str(value).strip()

    entityId = str(product.get("id") or "")
    if ":" in entityId:
        return entityId.rsplit(":", 1)[-1]
    return entityId


@productBP.route("/registerProduct", methods=['GET', 'POST'])
def registerProduct():
    """Step 1: Select a Product Model."""
    userinfo = session.get("userinfo", {})
    allowedModelKeys = getAllowedModelKeys(userinfo)

    if not canRegisterProduct(userinfo):
        flash('You must have permissions to access this function.', 'warning')
        return redirect(url_for('general.home'))

    form = forms.SelectModelForm(allowedModelKeys=allowedModelKeys)

    if form.validate_on_submit():
        modelKey = form.modelKey.data
        if not canRegisterModel(userinfo, modelKey):
            flash('You are not allowed to register products for this pilot.', 'danger')
            return redirect(url_for('product.registerProduct'))
        return redirect(url_for('product.registerProductInstance', modelKey=modelKey))

    visibleModels = {
        key: model for key, model in PRODUCT_MODELS.items()
        if key in allowedModelKeys
    }

    return render_template(
        'select_model.html',
        title='Register product',
        form=form,
        userinfo=userinfo,
        productModels=visibleModels,
    )


@productBP.route("/registerProduct/<modelKey>", methods=['GET', 'POST'])
def registerProductInstance(modelKey):
    """Step 2: Fill in dynamic fields for the selected Product Model."""
    userinfo = session.get("userinfo", {})

    if not canRegisterProduct(userinfo):
        flash('You must have permissions to access this function.', 'warning')
        return redirect(url_for('general.home'))

    productModel = getProductModel(modelKey)
    if not productModel:
        flash('Invalid product model selected.', 'danger')
        return redirect(url_for('product.registerProduct'))

    if not canRegisterModel(userinfo, modelKey):
        flash('You are not allowed to register products for this pilot.', 'danger')
        return redirect(url_for('product.registerProduct'))

    form = forms.RegisterProductForm()

    dynamicFieldKeys = getModelDynamicFields(modelKey)
    serviceFieldKeys = getModelServiceFields(modelKey)
    dynamicFieldMetadata = buildDynamicFieldMetadata(dynamicFieldKeys)
    serviceFieldMetadata = buildServiceFieldMetadata(serviceFieldKeys)
    lifecycleDefaults = getLifecycleDefaults(modelKey)
    additionalLifecycleFields = buildAdditionalLifecycleFieldMetadata(lifecycleDefaults)
    idField = getModelIdField(modelKey)

    showNumberOfUses = "numberOfUses" in lifecycleDefaults
    showLastMaintenanceDate = "lastMaintenanceDate" in lifecycleDefaults
    showLifecycleCarbonFootprint = (
        "lifecycleCarbonFootprint" in lifecycleDefaults
        or productModel.get("manufacturingCarbonFootprint") is not None
        or "manufacturingCarbonFootprint" in serviceFieldKeys
    )

    requiredDynamicFields = [idField]
    for fieldName in dynamicFieldKeys:
        if fieldName == idField:
            continue
        if fieldName == "refrigeratedVehicle":
            continue
        requiredDynamicFields.append(fieldName)
    requiredDynamicFields.extend(serviceFieldKeys)

    if form.validate_on_submit():
        if not validateRequiredRegistrationFields(form, requiredDynamicFields):
            flash('Please complete the required fields for this model.', 'warning')
        else:
            userEmail = (userinfo.get("email") or "").strip().lower()
            try:
                data = fillInData(form, productModel, modelKey=modelKey, userEmail=userEmail)
            except ValueError as e:
                flash(str(e), 'warning')
                data = None

            if data is not None:
                orionURL = f"{config.orionURL}/ngsi-ld/v1/entities"
                headers = {
                    "Content-Type": "application/ld+json"
                }

                try:
                    response = httpSession.post(orionURL, json=data, headers=headers)
                    if response.status_code in [201, 204]:
                        instanceId = str(getattr(form, idField).data).strip()
                        idLabel = getModelIdFieldLabel(modelKey)
                        flash(
                            (
                                f'Product saved in Orion-LD ({idLabel}: {instanceId}). '
                                f'Blockchain storage runs asynchronously — check Persistence on the detail page.'
                            ),
                            'success',
                        )
                        return redirect(url_for('product.productDetail', partNumber=instanceId))
                    else:
                        flash(f'Error registering product in Orion-LD: {response.status_code} - {response.text}', 'danger')
                except requests.exceptions.RequestException as e:
                    logger.error(f"Connection error to Orion-LD: {e}")
                    flash(f'Connection error with Orion-LD: {str(e)}', 'danger')

    return render_template(
        'register_product.html',
        title=f'Register {productModel["modelName"]}',
        form=form,
        userinfo=userinfo,
        productModel=productModel,
        modelKey=modelKey,
        fixedFieldLabels=FIXED_FIELD_LABELS,
        dynamicFieldMetadata=dynamicFieldMetadata,
        showNumberOfUses=showNumberOfUses,
        showLastMaintenanceDate=showLastMaintenanceDate,
        serviceFieldMetadata=serviceFieldMetadata,
        lifecycleDefaults=lifecycleDefaults,
        additionalLifecycleFields=additionalLifecycleFields,
        showLifecycleCarbonFootprint=showLifecycleCarbonFootprint,
    )


@productBP.route("/search", methods=['GET', 'POST'])
def search():
    itemsSearch = None
    searchQuery = ""
    selectedModelKey = ""
    warningMsg = ""
    cleanupSummary = None
    page = 1
    totalCount = 0
    totalPages = 1

    userinfo = session.get("userinfo", {})
    modelChoicesGrouped = getGroupedModelChoices()
    canCleanup = canCleanupLegacy(userinfo)

    if request.method == 'POST':
        action = (request.form.get('action') or 'search').strip().lower()
        searchQuery = (request.form.get('search') or '').strip()
        selectedModelKey = (request.form.get('modelKey') or '').strip()
        try:
            page = max(1, int(request.form.get('page') or 1))
        except (TypeError, ValueError):
            page = 1

        if action == 'cleanup':
            if not canCleanup:
                flash('Only administrators can run legacy cleanup.', 'danger')
            else:
                cleanupSummary = cleanupLegacyEntities()
                if cleanupSummary["errors"] == 0:
                    flash(
                        (
                            f"Legacy cleanup completed. "
                            f"Deleted {cleanupSummary['deleted_assets']} Asset entities and "
                            f"{cleanupSummary['deleted_invalid_products']} invalid Product entities."
                        ),
                        'success'
                    )
                else:
                    flash(
                        (
                            f"Cleanup completed with {cleanupSummary['errors']} errors. "
                            f"Deleted {cleanupSummary['deleted_assets']} Asset entities and "
                            f"{cleanupSummary['deleted_invalid_products']} invalid Product entities."
                        ),
                        'warning'
                    )
            page = 1
        elif action == 'search':
            page = 1
    else:
        searchQuery = (request.args.get('search') or '').strip()
        selectedModelKey = (request.args.get('modelKey') or '').strip()
        try:
            page = max(1, int(request.args.get('page') or 1))
        except (TypeError, ValueError):
            page = 1

    if selectedModelKey and not getProductModel(selectedModelKey):
        warningMsg = "You must select a valid Product Model"
        itemsSearch = []
    else:
        allItems = searchProducts(selectedModelKey, searchQuery)
        totalCount = len(allItems)
        totalPages = max(1, (totalCount + SEARCH_PAGE_SIZE - 1) // SEARCH_PAGE_SIZE)
        if page > totalPages:
            page = totalPages
        start = (page - 1) * SEARCH_PAGE_SIZE
        itemsSearch = allItems[start:start + SEARCH_PAGE_SIZE]
        if config.debug:
            logger.info(f"Products search page={page}/{totalPages} count={totalCount}")

    return render_template(
        'search.html',
        title='Search products',
        items_search=itemsSearch,
        search_query=searchQuery,
        selected_model_key=selectedModelKey,
        model_choices_grouped=modelChoicesGrouped,
        warning_message=warningMsg,
        cleanup_summary=cleanupSummary,
        can_cleanup=canCleanup,
        userinfo=userinfo,
        page=page,
        total_count=totalCount,
        total_pages=totalPages,
        page_size=SEARCH_PAGE_SIZE,
    )


@productBP.route("/product/<partNumber>")
def productDetail(partNumber):
    """View full product details."""
    userinfo = session.get("userinfo", {})
    product = fetchProductByPartNumber(partNumber)

    if not product:
        flash('Product not found.', 'warning')
        return redirect(url_for('product.search'))

    modelKey, modelConfig = getProductModelByName(product.get("modelName"))
    canEdit = canEditProduct(userinfo, product, modelKey=modelKey)
    dynamicFieldKeys = getModelDynamicFields(modelKey) if modelConfig else []
    dynamicFieldMetadata = buildDynamicFieldMetadata(dynamicFieldKeys)
    serviceFieldMetadata = buildServiceFieldMetadata(modelConfig.get("serviceFields", []) if modelConfig else [])
    lifecycleDefaults = getLifecycleDefaults(modelKey) if modelConfig else {}
    additionalLifecycleFields = buildAdditionalLifecycleFieldMetadata(lifecycleDefaults)
    additionalLifecycleFieldKeys = [field["key"] for field in additionalLifecycleFields]
    showLifecycleCarbonFootprint = not isMissingValue(product.get("lifecycleCarbonFootprint"))
    instanceId = getProductInstanceId(product, modelKey)
    idFieldLabel = getModelIdFieldLabel(modelKey) if modelKey else "ID"
    idField = getModelIdField(modelKey) if modelKey else "partNumber"
    blockchainSync = getBlockchainSyncStatus(idField, instanceId)

    return render_template(
        'product_detail.html',
        title=f'{idFieldLabel} {instanceId}',
        product=product,
        instanceId=instanceId,
        idFieldLabel=idFieldLabel,
        userinfo=userinfo,
        canEdit=canEdit,
        fixedFieldLabels=FIXED_FIELD_LABELS,
        dynamicFieldMetadata=dynamicFieldMetadata,
        serviceFieldMetadata=serviceFieldMetadata,
        additionalLifecycleFields=additionalLifecycleFields,
        additionalLifecycleFieldKeys=additionalLifecycleFieldKeys,
        showLifecycleCarbonFootprint=showLifecycleCarbonFootprint,
        showStatus="status" in lifecycleDefaults or not isMissingValue(product.get("status")),
        showCondition="condition" in lifecycleDefaults or not isMissingValue(product.get("condition")),
        showCurrentLocation="currentLocation" in lifecycleDefaults or not isMissingValue(product.get("currentLocation")),
        showNumberOfUses="numberOfUses" in lifecycleDefaults or not isMissingValue(product.get("numberOfUses")),
        showLastMaintenanceDate="lastMaintenanceDate" in lifecycleDefaults or not isMissingValue(product.get("lastMaintenanceDate")),
        blockchain_sync=blockchainSync,
    )


@productBP.route("/product/<partNumber>/edit", methods=['GET', 'POST'])
def editProduct(partNumber):
    """Edit lifecycle fields of a product (only by owner)."""
    userinfo = session.get("userinfo", {})

    if not userinfo:
        flash('You must be logged in to edit a product.', 'warning')
        return redirect(url_for('auth.login'))

    product = fetchProductByPartNumber(partNumber)
    if not product:
        flash('Product not found.', 'warning')
        return redirect(url_for('product.search'))

    modelKey, modelConfig = getProductModelByName(product.get("modelName"))
    if not canEditProduct(userinfo, product, modelKey=modelKey):
        flash('You do not have permission to edit this product.', 'danger')
        return redirect(url_for('product.productDetail', partNumber=partNumber))

    lifecycleDefaults = getLifecycleDefaults(modelKey) if modelConfig else {}
    additionalLifecycleFields = buildAdditionalLifecycleFieldMetadata(lifecycleDefaults)
    instanceId = getProductInstanceId(product, modelKey)
    idFieldLabel = getModelIdFieldLabel(modelKey) if modelKey else "ID"

    showStatus = "status" in lifecycleDefaults
    showCondition = "condition" in lifecycleDefaults
    showCurrentLocation = "currentLocation" in lifecycleDefaults
    showNumberOfUses = "numberOfUses" in lifecycleDefaults
    showLastMaintenanceDate = "lastMaintenanceDate" in lifecycleDefaults
    showLifecycleCarbonFootprint = (
        not isMissingValue(product.get("lifecycleCarbonFootprint"))
        or (modelConfig and modelConfig.get("manufacturingCarbonFootprint") is not None)
        or (modelConfig and "manufacturingCarbonFootprint" in modelConfig.get("serviceFields", []))
    )
    # Truck uses operationalStatus instead of classic status
    showOperationalStatus = "operationalStatus" in (modelConfig.get("dynamicFields", []) if modelConfig else [])

    form = forms.EditProductForm(
        modelKey=modelKey,
        currentStatus=product.get("status"),
        currentCondition=product.get("condition"),
    )

    if form.validate_on_submit():
        if showNumberOfUses and isMissingValue(form.numberOfUses.data):
            if "This field is required" not in form.numberOfUses.errors:
                form.numberOfUses.errors.append("This field is required")
            flash('Please complete the required lifecycle fields for this model.', 'warning')
        else:
            updatePayload = buildEditPayload(
                form,
                includeStatus=showStatus,
                includeCondition=showCondition,
                includeCurrentLocation=showCurrentLocation,
                includeNumberOfUses=showNumberOfUses,
                includeLastMaintenanceDate=showLastMaintenanceDate,
                includeLifecycleCarbonFootprint=showLifecycleCarbonFootprint,
                includeOperationalStatus=showOperationalStatus,
                additionalLifecycleFieldKeys=[f["key"] for f in additionalLifecycleFields],
            )
            entityId = product["id"]

            orionURL = f"{config.orionURL}/ngsi-ld/v1/entities/{quote(entityId, safe='')}/attrs"
            headers = {"Content-Type": "application/json"}

            try:
                response = httpSession.patch(orionURL, json=updatePayload, headers=headers, timeout=10)
                if response.status_code in [204, 207]:
                    flash(
                        'Product updated in Orion-LD. Blockchain storage will refresh asynchronously.',
                        'success',
                    )
                    return redirect(url_for('product.productDetail', partNumber=instanceId))
                else:
                    flash(f'Error updating product: {response.status_code} - {response.text}', 'danger')
            except requests.exceptions.RequestException as e:
                logger.error(f"Connection error to Orion-LD: {e}")
                flash(f'Connection error with Orion-LD: {str(e)}', 'danger')

    elif request.method == 'GET':
        if showStatus:
            form.status.data = product.get("status", "manufactured")
        if showNumberOfUses:
            form.numberOfUses.data = product.get("numberOfUses", 0)
        if showCondition:
            form.condition.data = product.get("condition", "new")
        if showCurrentLocation:
            form.currentLocation.data = product.get("currentLocation", "")
        if showLastMaintenanceDate:
            lastMaintenance = product.get("lastMaintenanceDate")
            if lastMaintenance:
                try:
                    form.lastMaintenanceDate.data = date.fromisoformat(str(lastMaintenance))
                except (ValueError, TypeError):
                    pass
        if showLifecycleCarbonFootprint:
            form.lifecycleCarbonFootprint.data = product.get("lifecycleCarbonFootprint")
        if showOperationalStatus:
            form.operationalStatus.data = product.get("operationalStatus") or ""
        for fieldMeta in additionalLifecycleFields:
            field = getattr(form, fieldMeta["key"], None)
            if field is None:
                continue
            value = product.get(fieldMeta["key"])
            if fieldMeta["key"] in ("installationDate",) and value:
                try:
                    field.data = date.fromisoformat(str(value)[:10])
                except (ValueError, TypeError):
                    field.data = None
            else:
                field.data = value if value is not None else ""

    return render_template(
        'edit_product.html',
        title=f'Edit {idFieldLabel} {instanceId}',
        form=form,
        product=product,
        instanceId=instanceId,
        idFieldLabel=idFieldLabel,
        userinfo=userinfo,
        fixedFieldLabels=FIXED_FIELD_LABELS,
        additionalLifecycleFields=additionalLifecycleFields,
        showStatus=showStatus,
        showCondition=showCondition,
        showCurrentLocation=showCurrentLocation,
        showNumberOfUses=showNumberOfUses,
        showLastMaintenanceDate=showLastMaintenanceDate,
        showLifecycleCarbonFootprint=showLifecycleCarbonFootprint,
        showOperationalStatus=showOperationalStatus,
    )


def fetchProductByPartNumber(partNumber):
    """Fetch a single product entity by part number from Orion-LD."""
    normalizedPartNumber = str(partNumber).strip()
    if not normalizedPartNumber:
        return None

    entityId = f"urn:ngsi-ld:Product:{normalizedPartNumber}"
    try:
        url = f"{config.orionURL}/ngsi-ld/v1/entities/{quote(entityId, safe='')}"
        response = httpSession.get(url, headers={"Accept": "application/ld+json"}, timeout=10)
        if response.status_code == 200:
            entity = response.json()
            if isValidProductEntity(entity):
                return normalizeOrionProduct(entity)
        return None
    except Exception as e:
        logger.error(f"Error fetching product {normalizedPartNumber}: {e}")
        return None


def buildEditPayload(
    form,
    includeStatus=True,
    includeCondition=True,
    includeCurrentLocation=True,
    includeNumberOfUses=True,
    includeLastMaintenanceDate=True,
    includeLifecycleCarbonFootprint=True,
    includeOperationalStatus=False,
    additionalLifecycleFieldKeys=None,
):
    """Build NGSI-LD PATCH payload from edit form data."""
    payload = {}

    if includeStatus and not isMissingValue(form.status.data):
        payload["status"] = {"type": "Property", "value": form.status.data}
    if includeCondition and not isMissingValue(form.condition.data):
        payload["condition"] = {"type": "Property", "value": form.condition.data}
    if includeCurrentLocation and form.currentLocation.data is not None:
        payload["currentLocation"] = {"type": "Property", "value": form.currentLocation.data}

    if includeNumberOfUses and not isMissingValue(form.numberOfUses.data):
        payload["numberOfUses"] = {"type": "Property", "value": form.numberOfUses.data}

    if includeLifecycleCarbonFootprint and not isMissingValue(form.lifecycleCarbonFootprint.data):
        payload["lifecycleCarbonFootprint"] = {
            "type": "Property",
            "value": form.lifecycleCarbonFootprint.data,
            "unitCode": "KGM",
        }

    if includeLastMaintenanceDate and form.lastMaintenanceDate.data:
        payload["lastMaintenanceDate"] = {"type": "Property", "value": form.lastMaintenanceDate.data.isoformat()}

    if includeOperationalStatus and not isMissingValue(form.operationalStatus.data):
        payload["operationalStatus"] = {"type": "Property", "value": form.operationalStatus.data}

    for fieldName in additionalLifecycleFieldKeys or []:
        field = getattr(form, fieldName, None)
        if not field:
            continue
        if field.data is None or field.data == "":
            continue
        value = field.data
        if hasattr(value, "isoformat"):
            value = value.isoformat()
        payload[fieldName] = {"type": "Property", "value": value}

    return payload


def extractPropertyValue(entity, propertyName):
    propertyData = entity.get(propertyName, "")
    if isinstance(propertyData, dict):
        return propertyData.get("value", "")
    return propertyData


def normalizeOrionProduct(entity):
    normalized = {
        "id": entity.get("id", ""),
        "partNumber": extractPropertyValue(entity, "partNumber"),
        "manufacturingDate": extractPropertyValue(entity, "manufacturingDate"),
        "returnRatio": extractPropertyValue(entity, "returnRatio"),
        "status": extractPropertyValue(entity, "status"),
        "numberOfUses": extractPropertyValue(entity, "numberOfUses"),
        "condition": extractPropertyValue(entity, "condition"),
        "currentLocation": extractPropertyValue(entity, "currentLocation"),
        "lastMaintenanceDate": extractPropertyValue(entity, "lastMaintenanceDate"),
        "lifecycleCarbonFootprint": extractPropertyValue(entity, "lifecycleCarbonFootprint"),
        "registeredBy": extractPropertyValue(entity, "registeredBy"),
    }

    for lifecycleFieldName in LIFECYCLE_FIELD_LABELS.keys():
        normalized[lifecycleFieldName] = extractPropertyValue(entity, lifecycleFieldName)

    for fixedFieldName in FIXED_FIELD_LABELS.keys():
        normalized[fixedFieldName] = extractPropertyValue(entity, fixedFieldName)

    for serviceFieldName in SERVICE_FIELD_LABELS.keys():
        normalized[serviceFieldName] = extractPropertyValue(entity, serviceFieldName)

    modelKey, _ = getProductModelByName(normalized.get("modelName"))
    normalized["instanceId"] = getProductInstanceId(normalized, modelKey)
    normalized["idFieldLabel"] = getModelIdFieldLabel(modelKey) if modelKey else "ID"
    normalized["pilot"] = getModelPilot(modelKey) if modelKey else ""

    return normalized


def fetchEntitiesByType(entityType):
    orionEntitiesURL = f"{config.orionURL}/ngsi-ld/v1/entities?type={quote(entityType)}&limit=1000"
    response = httpSession.get(orionEntitiesURL, headers={"Accept": "application/ld+json"}, timeout=10)
    response.raise_for_status()

    entities = response.json()
    if isinstance(entities, list):
        return entities
    return []


def isValidProductEntity(entity):
    if entity.get("type") != "Product":
        return False

    modelName = extractPropertyValue(entity, "modelName")
    modelKey, modelConfig = getProductModelByName(modelName)
    if not modelConfig:
        return False

    idField = getModelIdField(modelKey)
    dynamicFields = getModelDynamicFields(modelKey)
    requiredFields = [idField]

    if "manufacturingDate" in dynamicFields:
        requiredFields.append("manufacturingDate")

    defaultRequiredFixedFields = [
        "modelName",
        "description",
        "usePurpose",
        "manufacturerName",
        "manufacturerAddress",
        "taricCode",
        "durabilityMinYears",
        "durabilityMaxYears",
        "repairability",
    ]

    if "requiredFixedFields" in modelConfig:
        requiredFields.extend(modelConfig["requiredFixedFields"])
    else:
        requiredFields.extend(defaultRequiredFixedFields)

    lifecycleDefaults = getLifecycleDefaults(modelKey)
    for fieldName in ("status", "condition", "currentLocation"):
        if fieldName in lifecycleDefaults and not isMissingValue(lifecycleDefaults.get(fieldName)):
            requiredFields.append(fieldName)

    if "numberOfUses" in lifecycleDefaults:
        requiredFields.append("numberOfUses")

    if modelConfig.get("manufacturingCarbonFootprint") is not None:
        requiredFields.append("manufacturingCarbonFootprint")

    requiredFields.extend(modelConfig.get("additionalFixedFields", []))

    if modelConfig.get("manufacturingCarbonFootprint") is not None or "lifecycleCarbonFootprint" in lifecycleDefaults:
        requiredFields.append("lifecycleCarbonFootprint")
    if "manufacturingCarbonFootprint" in modelConfig.get("serviceFields", []):
        requiredFields.append("lifecycleCarbonFootprint")

    for fieldName, fieldValue in lifecycleDefaults.items():
        if isMissingValue(fieldValue):
            continue
        if fieldName not in requiredFields:
            requiredFields.append(fieldName)

    for fieldName in modelConfig.get("serviceFields", []):
        if fieldName not in requiredFields:
            requiredFields.append(fieldName)

    if modelConfig.get("hasReturnRatio"):
        requiredFields.append("returnRatio")

    # Dynamic registration fields except optional booleans
    for fieldName in dynamicFields:
        if fieldName in ("refrigeratedVehicle",):
            continue
        if fieldName not in requiredFields:
            requiredFields.append(fieldName)

    for fieldName in requiredFields:
        value = extractPropertyValue(entity, fieldName)
        if isMissingValue(value):
            return False

    return True


def searchProducts(modelKey, searchQuery):
    try:
        entities = fetchEntitiesByType("Product")
    except requests.exceptions.RequestException as e:
        logger.error(f"Error querying Orion-LD Products: {e}")
        return []
    except ValueError:
        logger.error("The Orion-LD Product response is not valid JSON.")
        return []

    selectedModelName = ""
    if modelKey:
        productModel = getProductModel(modelKey)
        selectedModelName = productModel["modelName"] if productModel else ""

    searchTerm = (searchQuery or "").strip().lower()
    products = []

    for entity in entities:
        if not isValidProductEntity(entity):
            continue

        item = normalizeOrionProduct(entity)

        if selectedModelName and item.get("modelName") != selectedModelName:
            continue

        if searchTerm:
            searchableFields = [
                str(item.get("instanceId", "")),
                str(item.get("partNumber", "")),
                str(item.get("plateNumber", "")),
                str(item.get("batchNumber", "")),
                str(item.get("currentLocation", "")),
                str(item.get("status", "")),
                str(item.get("operationalStatus", "")),
                str(item.get("condition", "")),
                str(item.get("manufacturerName", "")),
                str(item.get("description", "")),
            ]
            for serviceFieldName in SERVICE_FIELD_LABELS.keys():
                searchableFields.append(str(item.get(serviceFieldName, "")))

            haystack = " ".join(searchableFields).lower()
            if searchTerm not in haystack:
                continue

        products.append(item)

    def instanceSortKey(item):
        value = str(item.get("instanceId") or item.get("partNumber") or "")
        if value.isdigit():
            return (0, int(value))
        return (1, value.lower())

    products.sort(key=instanceSortKey)
    return products


def cleanupLegacyEntities():
    summary = {
        "deleted_assets": 0,
        "deleted_invalid_products": 0,
        "errors": 0,
    }

    try:
        legacyAssets = fetchEntitiesByType("Asset")
        for entity in legacyAssets:
            entityId = entity.get("id")
            if not entityId:
                continue

            deleteURL = f"{config.orionURL}/ngsi-ld/v1/entities/{quote(entityId, safe='')}"
            response = httpSession.delete(deleteURL, timeout=10)

            if response.status_code in [204, 404]:
                summary["deleted_assets"] += 1
            else:
                summary["errors"] += 1
                logger.warning(f"Failed deleting legacy Asset {entityId}: {response.status_code} - {response.text}")
    except requests.exceptions.RequestException as e:
        summary["errors"] += 1
        logger.error(f"Error cleaning legacy Asset entities: {e}")

    try:
        products = fetchEntitiesByType("Product")
        for entity in products:
            if isValidProductEntity(entity):
                continue

            entityId = entity.get("id")
            if not entityId:
                continue

            deleteURL = f"{config.orionURL}/ngsi-ld/v1/entities/{quote(entityId, safe='')}"
            response = httpSession.delete(deleteURL, timeout=10)

            if response.status_code in [204, 404]:
                summary["deleted_invalid_products"] += 1
            else:
                summary["errors"] += 1
                logger.warning(f"Failed deleting invalid Product {entityId}: {response.status_code} - {response.text}")
    except requests.exceptions.RequestException as e:
        summary["errors"] += 1
        logger.error(f"Error cleaning invalid Product entities: {e}")

    return summary