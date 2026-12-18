# Product Model definitions
# Each model defines fixed fields and optional metadata for registration forms.

PRODUCT_MODELS = {
    "magnum_optimum": {
        "modelName": "Magnum optimum",
        "description": "Plastic returnable and foldable container",
        "usePurpose": "Transport raw materials and finished goods between manufacturing plants",
        "manufacturerName": "Schoeller Allibert GmbH",
        "manufacturerAddress": "Sacktannen 30, 19057 Schwerin, Germany",
        "taricCode": "39231090",
        "durabilityMinYears": 5,
        "durabilityMaxYears": 15,
        "repairability": "repairable_with_spare_parts",
        "manufacturingCarbonFootprint": 176.58,
        "hasReturnRatio": True,
        "dynamicFields": ["partNumber", "manufacturingDate", "returnRatio", "currentLocation"],
        "lifecycleDefaults": {
            "status": "manufactured",
            "numberOfUses": 0,
            "condition": "new",
            "lastMaintenanceDate": None,
        },
    },
    "europallet": {
        "modelName": "Europallet",
        "description": "Wooden pallet with 1.2x1.08 metres",
        "usePurpose": "Transport raw materials and finished goods between manufacturing plants",
        "manufacturerName": "DS Smith Poland",
        "manufacturerAddress": "ul. Malików 150, 25-639 Kielce, Poland",
        "taricCode": "4415202000",
        "durabilityMinYears": "indefinitely",
        "durabilityMaxYears": "indefinitely",
        "repairability": "repairable",
        "manufacturingCarbonFootprint": 7.75,
        "hasReturnRatio": False,
        "dynamicFields": ["partNumber", "manufacturingDate", "currentLocation"],
        "lifecycleDefaults": {
            "status": "manufactured",
            "numberOfUses": 0,
            "condition": "new",
            "lastMaintenanceDate": None,
        },
    },
    "b_container": {
        "modelName": "B-container",
        "description": "Metal returnable and foldable container",
        "usePurpose": "Transport raw materials and finished goods between manufacturing plants",
        "manufacturerName": "STRUMET sp. z o.o.",
        "manufacturerAddress": "ul. Ks. Londzina 61, 43-246 Strumień, Poland",
        "taricCode": "7326901000",
        "durabilityMinYears": 5,
        "durabilityMaxYears": 15,
        "repairability": "repairable_with_spare_parts",
        "manufacturingCarbonFootprint": 427.9,
        "hasReturnRatio": True,
        "dynamicFields": ["partNumber", "manufacturingDate", "returnRatio", "currentLocation"],
        "lifecycleDefaults": {
            "status": "manufactured",
            "numberOfUses": 0,
            "condition": "new",
            "lastMaintenanceDate": None,
        },
    },
    "catone_truck": {
        "modelName": "Truck",
        "description": "Logistics truck for pallet transport and delivery operations",
        "usePurpose": "Transport goods between warehouses, docks and destinations",
        "manufacturerName": "Catone Logistica Srl",
        "idField": "plateNumber",
        "dynamicFields": [
            "plateNumber",
            "driverId",
            "orderId",
            "destination",
            "operationalStatus",
            "maximumPalletCapacity",
            "refrigeratedVehicle",
        ],
        "serviceFields": [],
        "lifecycleExcludedFields": [
            "numberOfUses",
            "condition",
            "lastMaintenanceDate",
            "lifecycleCarbonFootprint",
            "status",
        ],
        "lifecycleDefaults": {
            "gpsLocation": "",
            "averageSpeed": 0,
            "remainingDistance": 0,
            "currentLoad": 0,
        },
        "requiredFixedFields": [
            "modelName",
            "description",
            "usePurpose",
            "manufacturerName",
        ],
    },
    "catone_frozen_goods": {
        "modelName": "Frozen Goods",
        "description": "Perishable goods batch managed in cold-chain logistics",
        "usePurpose": "Track storage and delivery of refrigerated or frozen products",
        "manufacturerName": "Catone Logistica Srl",
        "idField": "batchNumber",
        "dynamicFields": [
            "batchNumber",
            "expirationDate",
            "productType",
            "provider",
            "storageCategory",
            "storageRequirements",
        ],
        "serviceFields": [],
        "lifecycleExcludedFields": [
            "numberOfUses",
            "condition",
            "lastMaintenanceDate",
            "lifecycleCarbonFootprint",
        ],
        "lifecycleDefaults": {
            "status": "stored",
            "currentLocation": "",
            "warehouseDock": "",
            "storageCell": "",
        },
        "requiredFixedFields": [
            "modelName",
            "description",
            "usePurpose",
            "manufacturerName",
        ],
    },
    "aegean_commercial_passenger_aircraft_single_aisle": {
        "modelName": "Commercial Passenger Aircraft - single aisle",
        "description": "Commercial aircraft for short/medium haul",
        "usePurpose": "Passenger air transport",
        "manufacturerName": "Restricted",
        "manufacturerAddress": "Restricted",
        "taricCode": "N/A",
        "durabilityMinYears": 25,
        "durabilityMaxYears": 30,
        "repairability": "Internal maintenance score",
        "maintenanceInstructionsURL": "Restricted internal portal",
        "endOfLifeInstructionsURL": "Restricted",
        "technicalDocumentationURL": "Restricted",
        "certificatesURL": "Restricted",
        "userManualURL": "Restricted",
        "documentOwner": "Aircraft OEM / Airline Operator",
        "confidentialityLevel": "restricted",
        "manufacturerId": "Restricted",
        "operatorName": "AEGEAN Airlines",
        "facilityIds": "Internal IDs",
        "facilityType": "service / maintenance",
        "dynamicFields": ["partNumber", "manufacturingDate"],
        "serviceFields": [
            "maintenanceProgramReference",
            "averageCheckInterval",
            "documentIssueDate",
            "revisionNumber",
            "paperSafetyInfo",
        ],
        "additionalFixedFields": [
            "maintenanceInstructionsURL",
            "endOfLifeInstructionsURL",
            "technicalDocumentationURL",
            "certificatesURL",
            "userManualURL",
            "documentOwner",
            "confidentialityLevel",
            "manufacturerId",
            "operatorName",
            "facilityIds",
            "facilityType",
        ],
        "lifecycleExcludedFields": ["lifecycleCarbonFootprint"],
        "lifecycleDefaults": {
            "status": "in-use",
            "numberOfUses": 0,
            "condition": "good",
            "currentLocation": "ATH Airport",
            "lastMaintenanceDate": None,
        },
        # Maintenance clocks (flight hours / cycles) intentionally deferred — future sprint
    },
    "anv_precast_technical_stairs": {
        "modelName": "Precast Technical Stairs",
        "description": "Precast vertical communication element",
        "usePurpose": "Reduce construction time",
        "manufacturerName": "ANV / PIAP",
        "material": "3D printing concrete",
        "durabilityMinYears": 50,
        "durabilityMaxYears": 75,
        "repairability": 3,
        "dynamicFields": ["partNumber", "manufacturingDate"],
        "serviceFields": ["dimensions", "totalCost", "manufacturingCarbonFootprint"],
        "additionalFixedFields": ["material"],
        "requiredFixedFields": [
            "modelName",
            "description",
            "usePurpose",
            "manufacturerName",
            "durabilityMinYears",
            "durabilityMaxYears",
            "repairability",
            "material",
        ],
        "lifecycleExcludedFields": ["numberOfUses", "lastMaintenanceDate"],
        "lifecycleDefaults": {
            "status": "manufactured",
            "condition": "new",
            "currentLocation": "construction_site",
            # Initialized from manufacturingCarbonFootprint at registration
            "lifecycleCarbonFootprint": None,
        },
    },
    "anv_foundation_footing": {
        "modelName": "Foundation (footing)",
        "description": "Wide-base reinforced concrete foundation component",
        "usePurpose": "Transfers and distributes structural loads to soil",
        "manufacturerName": "ANV / PIAP",
        "material": "Reinforced concrete",
        "durabilityMinYears": 50,
        "durabilityMaxYears": 75,
        "repairability": 3,
        "conformityStandards": "EN 196-1, EN 13412, ASTM C109, ASTM C469, ASTM C348",
        "dynamicFields": ["partNumber", "manufacturingDate"],
        "serviceFields": ["technicalDocumentationReference"],
        "additionalFixedFields": ["material", "conformityStandards"],
        "requiredFixedFields": [
            "modelName",
            "description",
            "usePurpose",
            "manufacturerName",
            "durabilityMinYears",
            "durabilityMaxYears",
            "repairability",
            "material",
            "conformityStandards",
        ],
        "lifecycleExcludedFields": ["numberOfUses"],
        "lifecycleDefaults": {
            "status": "manufactured",
            "condition": "new",
            "currentLocation": "construction_site",
            "installationDate": None,
            "lastMaintenanceDate": None,
            "endOfLifeStatus": None,
            "confidentialityLevel": "restricted",
        },
    },
    "anv_precast_parkour_elements": {
        "modelName": "Precast Parkour Elements",
        "description": "Durable outdoor training facility for free running, vaulting, climbing and balancing",
        "usePurpose": "Creates customizable playgrounds and training areas",
        "manufacturerName": "ANV / PIAP",
        "material": "3D printed concrete",
        "durabilityMinYears": 50,
        "durabilityMaxYears": 75,
        "repairability": 3,
        "customizationLevel": "High",
        "conformityStandards": "EN 196-1, EN 13412, ASTM C109, ASTM C469, ASTM C348",
        "dynamicFields": ["partNumber", "manufacturingDate"],
        "serviceFields": ["technicalDocumentationReference"],
        "additionalFixedFields": ["material", "customizationLevel", "conformityStandards"],
        "requiredFixedFields": [
            "modelName",
            "description",
            "usePurpose",
            "manufacturerName",
            "durabilityMinYears",
            "durabilityMaxYears",
            "repairability",
            "material",
            "customizationLevel",
            "conformityStandards",
        ],
        "lifecycleExcludedFields": ["numberOfUses"],
        "lifecycleDefaults": {
            "status": "manufactured",
            "condition": "new",
            "currentLocation": "construction_site",
            "installationDate": None,
            "lastMaintenanceDate": None,
            "endOfLifeStatus": None,
            "confidentialityLevel": "restricted",
        },
    },
}

# Dynamic fields used in registration.
DEFAULT_DYNAMIC_FIELDS = ["partNumber", "manufacturingDate", "currentLocation"]

# Service-specific / instance field metadata (also used for CATONE dynamic fields in UI).
SERVICE_FIELD_LABELS = {
    "partNumber": "Part Number",
    "manufacturingDate": "Manufacturing Date",
    "returnRatio": "Return Ratio",
    "currentLocation": "Current Location",
    "plateNumber": "Plate Number",
    "maximumPalletCapacity": "Maximum Pallet Capacity",
    "refrigeratedVehicle": "Refrigerated Vehicle",
    "driverId": "Driver ID",
    "orderId": "Order ID",
    "destination": "Destination",
    "operationalStatus": "Operational Status",
    "productType": "Product Type",
    "provider": "Provider",
    "storageCategory": "Storage Category",
    "storageRequirements": "Storage Requirements",
    "batchNumber": "Batch Number",
    "expirationDate": "Expiration Date",
    "maintenanceProgramReference": "Maintenance Program Reference",
    "averageCheckInterval": "Average Check Interval",
    "documentIssueDate": "Document Issue Date",
    "revisionNumber": "Revision Number",
    "paperSafetyInfo": "Paper Safety Information",
    "dimensions": "Dimensions",
    "totalCost": "Total Cost",
    "technicalDocumentationReference": "Technical Documentation Reference",
    "manufacturingCarbonFootprint": "Manufacturing Carbon Footprint",
}

SERVICE_FIELD_UNITS = {
    "maximumPalletCapacity": "pallets",
    "averageSpeed": "km/h",
    "remainingDistance": "km",
    "currentLoad": "pallets",
    "averageCheckInterval": "flight hours / cycles / days",
    "totalCost": "EUR",
    "manufacturingCarbonFootprint": "kgCO2",
}

SERVICE_FIELD_DESCRIPTIONS = {
    "partNumber": "Unique identifier (letters, numbers, hyphen or underscore)",
    "manufacturingDate": "ISO 8601 format (YYYY-MM-DD)",
    "returnRatio": "Number of foldable containers that fit inside another (1–10)",
    "currentLocation": "Current facility or warehouse location",
    "plateNumber": "Vehicle plate / license number (unique identifier)",
    "maximumPalletCapacity": "Maximum number of pallets the truck can carry",
    "refrigeratedVehicle": "Whether the truck has refrigeration",
    "driverId": "Internal driver identifier",
    "orderId": "Internal order identifier",
    "destination": "Destination facility or location",
    "operationalStatus": "Current truck operational status",
    "productType": "Type of goods (e.g. frozen food, milk)",
    "provider": "Provider / company identifier",
    "storageCategory": "Storage category: frozen, fresh or ambient",
    "storageRequirements": "Temperature range or storage conditions",
    "batchNumber": "Batch / lot identifier (unique)",
    "expirationDate": "Expiration date (YYYY-MM-DD)",
    "maintenanceProgramReference": "Maintenance program identifier",
    "averageCheckInterval": "Planned maintenance interval",
    "documentIssueDate": "Issue date of compliance and safety documentation",
    "revisionNumber": "Documentation revision number",
    "paperSafetyInfo": "Whether paper safety documentation is available",
    "dimensions": "Product dimensions (LxWxH in meters)",
    "totalCost": "Total production cost",
    "technicalDocumentationReference": "Individual technical documentation (text or URL)",
    "manufacturingCarbonFootprint": "Carbon footprint during manufacturing",
}

SERVICE_FIELD_TYPES = {
    "partNumber": "text",
    "manufacturingDate": "date",
    "returnRatio": "number",
    "currentLocation": "text",
    "plateNumber": "text",
    "maximumPalletCapacity": "number",
    "refrigeratedVehicle": "boolean",
    "driverId": "text",
    "orderId": "text",
    "destination": "text",
    "operationalStatus": "select",
    "productType": "text",
    "provider": "text",
    "storageCategory": "select",
    "storageRequirements": "text",
    "batchNumber": "text",
    "expirationDate": "date",
    "maintenanceProgramReference": "text",
    "averageCheckInterval": "number",
    "documentIssueDate": "date",
    "revisionNumber": "number",
    "paperSafetyInfo": "boolean",
    "dimensions": "text",
    "totalCost": "number",
    "technicalDocumentationReference": "text",
    "manufacturingCarbonFootprint": "number",
}

SERVICE_FIELD_CHOICES = {
    "operationalStatus": [
        ("available", "Available"),
        ("assigned", "Assigned"),
        ("in-transit", "In Transit"),
        ("loading", "Loading"),
        ("unloading", "Unloading"),
    ],
    "storageCategory": [
        ("frozen", "Frozen"),
        ("fresh", "Fresh"),
        ("ambient", "Ambient"),
    ],
}

SERVICE_FIELD_UNIT_CODES = {
    "totalCost": "EUR",
    "manufacturingCarbonFootprint": "KGM",
}

# Fixed fields that are displayed to the user (read-only)
FIXED_FIELD_LABELS = {
    "modelName": "Product Model",
    "description": "Description",
    "usePurpose": "Use Purpose",
    "manufacturerName": "Manufacturer",
    "manufacturerAddress": "Manufacturer Address",
    "taricCode": "TARIC Code",
    "durabilityMinYears": "Min. Durability (years)",
    "durabilityMaxYears": "Max. Durability (years)",
    "repairability": "Repairability",
    "manufacturingCarbonFootprint": "Manufacturing Carbon Footprint (kgCO₂)",
    "maintenanceInstructionsURL": "Maintenance Instructions",
    "endOfLifeInstructionsURL": "End-of-life Instructions",
    "technicalDocumentationURL": "Technical Documentation",
    "certificatesURL": "Certificates",
    "userManualURL": "User Manual",
    "documentOwner": "Document Owner",
    "confidentialityLevel": "Confidentiality Level",
    "manufacturerId": "Manufacturer ID",
    "operatorName": "Operator Name",
    "facilityIds": "Facility IDs",
    "facilityType": "Facility Type",
    "material": "Material",
    "conformityStandards": "Conformity Standards",
    "customizationLevel": "Customization Level",
}

# Lifecycle field defaults (auto-initialized on registration)
LIFECYCLE_DEFAULTS = {
    "status": "manufactured",
    "numberOfUses": 0,
    "condition": "new",
    "lastMaintenanceDate": None,
}

LIFECYCLE_FIELD_LABELS = {
    "installationDate": "Installation Date",
    "endOfLifeStatus": "End-of-life Status",
    "confidentialityLevel": "Confidentiality Level",
    "gpsLocation": "GPS Location",
    "averageSpeed": "Average Speed",
    "remainingDistance": "Remaining Distance",
    "currentLoad": "Current Load",
    "warehouseDock": "Warehouse Dock",
    "storageCell": "Storage Cell",
    "operationalStatus": "Operational Status",
}


def getProductModel(modelKey):
    """Return the product model dict for a given key, or None."""
    return PRODUCT_MODELS.get(modelKey)


def getModelChoices():
    """Return a list of (key, label) tuples for the model selector."""
    return [(key, model["modelName"]) for key, model in PRODUCT_MODELS.items()]


def getModelIdField(modelKey):
    """Return the instance identifier field name for a model key."""
    model = getProductModel(modelKey) or {}
    return model.get("idField", "partNumber")


def getModelDynamicFields(modelKey):
    """Return dynamic registration field names for a model key."""
    model = getProductModel(modelKey) or {}

    if "dynamicFields" in model:
        return list(model["dynamicFields"])

    fields = list(DEFAULT_DYNAMIC_FIELDS)
    if model.get("hasReturnRatio"):
        fields.insert(2, "returnRatio")
    return fields


def getModelServiceFields(modelKey):
    """Return service-specific field names for a model key."""
    model = getProductModel(modelKey) or {}
    return list(model.get("serviceFields", []))


def getLifecycleDefaults(modelKey):
    """Return lifecycle defaults for a model by merging global and model-level defaults."""
    defaults = dict(LIFECYCLE_DEFAULTS)
    model = getProductModel(modelKey) or {}
    defaults.update(model.get("lifecycleDefaults", {}))

    for fieldName in model.get("lifecycleExcludedFields", []):
        defaults.pop(fieldName, None)

    manufacturingCF = model.get("manufacturingCarbonFootprint")
    if manufacturingCF is not None and "lifecycleCarbonFootprint" not in defaults:
        defaults["lifecycleCarbonFootprint"] = manufacturingCF

    return defaults
