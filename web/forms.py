from flask_wtf import FlaskForm
from wtforms import StringField, IntegerField, FloatField, SelectField, SubmitField, DateField, BooleanField
from wtforms.validators import DataRequired, NumberRange, Optional, Length, Regexp
from product_models import getModelChoices


class SelectModelForm(FlaskForm):
    """First step: select a Product Model."""
    modelKey = SelectField(
        "Select Product Model",
        choices=[],
        validators=[DataRequired(message="You must select a product model")]
    )
    submit = SubmitField('Continue')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.modelKey.choices = [("", "-- Select a model --")] + getModelChoices()


class RegisterProductForm(FlaskForm):
    """Second step: fill in the dynamic fields for a specific product instance."""

    # Classic Adient / Aegean / ANV identifiers
    partNumber = StringField(
        "Part Number",
        validators=[
            Optional(),
            Length(max=64, message="Must be 64 characters or fewer"),
            Regexp(r"^[A-Za-z0-9_-]+$", message="Use letters, numbers, hyphens or underscores")
        ]
    )
    manufacturingDate = DateField(
        "Manufacturing Date",
        format='%Y-%m-%d',
        validators=[Optional()]
    )
    returnRatio = IntegerField(
        "Return Ratio",
        validators=[
            Optional(),
            NumberRange(min=1, max=10, message="Must be between 1 and 10")
        ]
    )
    currentLocation = StringField(
        "Current Location",
        validators=[Optional(), Length(max=120, message="Must be 120 characters or fewer")]
    )

    # CATONE Truck
    plateNumber = StringField(
        "Plate Number",
        validators=[
            Optional(),
            Length(max=32, message="Must be 32 characters or fewer"),
            Regexp(r"^[A-Za-z0-9_-]+$", message="Use letters, numbers, hyphens or underscores")
        ]
    )
    maximumPalletCapacity = IntegerField(
        "Maximum Pallet Capacity",
        validators=[Optional(), NumberRange(min=0, message="Must be 0 or greater")]
    )
    refrigeratedVehicle = BooleanField(
        "Refrigerated Vehicle",
        default=False
    )
    driverId = StringField(
        "Driver ID",
        validators=[Optional(), Length(max=120, message="Must be 120 characters or fewer")]
    )
    orderId = StringField(
        "Order ID",
        validators=[Optional(), Length(max=120, message="Must be 120 characters or fewer")]
    )
    destination = StringField(
        "Destination",
        validators=[Optional(), Length(max=200, message="Must be 200 characters or fewer")]
    )
    operationalStatus = SelectField(
        "Operational Status",
        choices=[
            ("", "-- Select status --"),
            ("available", "Available"),
            ("assigned", "Assigned"),
            ("in-transit", "In Transit"),
            ("loading", "Loading"),
            ("unloading", "Unloading"),
        ],
        validators=[Optional()]
    )

    # CATONE Frozen Goods
    batchNumber = StringField(
        "Batch Number",
        validators=[
            Optional(),
            Length(max=64, message="Must be 64 characters or fewer"),
            Regexp(r"^[A-Za-z0-9_-]+$", message="Use letters, numbers, hyphens or underscores")
        ]
    )
    expirationDate = DateField(
        "Expiration Date",
        format='%Y-%m-%d',
        validators=[Optional()]
    )
    productType = StringField(
        "Product Type",
        validators=[Optional(), Length(max=120, message="Must be 120 characters or fewer")]
    )
    provider = StringField(
        "Provider",
        validators=[Optional(), Length(max=120, message="Must be 120 characters or fewer")]
    )
    storageCategory = SelectField(
        "Storage Category",
        choices=[
            ("", "-- Select category --"),
            ("frozen", "Frozen"),
            ("fresh", "Fresh"),
            ("ambient", "Ambient"),
        ],
        validators=[Optional()]
    )
    storageRequirements = StringField(
        "Storage Requirements",
        validators=[Optional(), Length(max=300, message="Must be 300 characters or fewer")]
    )

    # AEGEAN
    maintenanceProgramReference = StringField(
        "Maintenance Program Reference",
        validators=[Optional(), Length(max=120, message="Must be 120 characters or fewer")]
    )
    averageCheckInterval = FloatField(
        "Average Check Interval",
        validators=[Optional(), NumberRange(min=0, message="Must be 0 or greater")]
    )
    documentIssueDate = DateField(
        "Document Issue Date",
        format='%Y-%m-%d',
        validators=[Optional()]
    )
    revisionNumber = IntegerField(
        "Revision Number",
        validators=[Optional(), NumberRange(min=1, message="Must be 1 or greater")]
    )
    paperSafetyInfo = BooleanField(
        "Paper Safety Information",
        default=True
    )

    # ANV
    dimensions = StringField(
        "Dimensions",
        validators=[Optional(), Length(max=120, message="Must be 120 characters or fewer")]
    )
    totalCost = FloatField(
        "Total Cost",
        validators=[Optional(), NumberRange(min=0, message="Must be 0 or greater")]
    )
    manufacturingCarbonFootprint = FloatField(
        "Manufacturing Carbon Footprint",
        validators=[Optional(), NumberRange(min=0, message="Must be 0 or greater")]
    )
    technicalDocumentationReference = StringField(
        "Technical Documentation Reference",
        validators=[Optional(), Length(max=300, message="Must be 300 characters or fewer")]
    )

    submit = SubmitField('Register Product')


class EditProductForm(FlaskForm):
    """Form to edit lifecycle fields of a registered product."""

    status = SelectField(
        "Status",
        choices=[
            # ADIENT (+ shared)
            ("manufactured", "Manufactured"),
            ("in-use", "In Use"),
            ("maintenance", "Maintenance"),
            ("repaired", "Repaired"),
            ("retired", "Retired"),
            ("recycled", "Recycled"),
            # ANV / AEGEAN / CATONE
            ("designed", "Designed"),
            ("installed", "Installed"),
            ("in_use", "In Use"),
            ("in_repair", "In Repair"),
            ("in_storage", "In Storage"),
            ("lost", "Lost"),
            ("stored", "Stored"),
            ("loading", "Loading"),
            ("in-transit", "In Transit"),
            ("unloading", "Unloading"),
            ("delivered", "Delivered"),
            ("available", "Available"),
            ("assigned", "Assigned"),
        ],
        validators=[Optional()]
    )
    numberOfUses = IntegerField(
        "Number of Uses",
        validators=[
            Optional(),
            NumberRange(min=0, message="Must be 0 or greater")
        ]
    )
    condition = SelectField(
        "Condition",
        choices=[
            # ADIENT (+ shared)
            ("new", "New"),
            ("good", "Good"),
            ("worn", "Worn"),
            ("damaged", "Damaged"),
            ("repaired", "Repaired"),
            # Extra for other pilots
            ("fair", "Fair"),
            ("poor", "Poor"),
        ],
        validators=[Optional()]
    )
    currentLocation = StringField(
        "Current Location",
        validators=[Optional(), Length(max=120)]
    )
    lastMaintenanceDate = DateField(
        "Last Maintenance Date",
        format='%Y-%m-%d',
        validators=[Optional()]
    )
    lifecycleCarbonFootprint = FloatField(
        "Lifecycle Carbon Footprint (kgCO₂)",
        validators=[
            Optional(),
            NumberRange(min=0, message="Must be 0 or greater")
        ]
    )

    # CATONE Truck lifecycle
    gpsLocation = StringField(
        "GPS Location",
        validators=[Optional(), Length(max=120)]
    )
    averageSpeed = FloatField(
        "Average Speed (km/h)",
        validators=[Optional(), NumberRange(min=0)]
    )
    remainingDistance = FloatField(
        "Remaining Distance (km)",
        validators=[Optional(), NumberRange(min=0)]
    )
    currentLoad = IntegerField(
        "Current Load (pallets)",
        validators=[Optional(), NumberRange(min=0)]
    )
    operationalStatus = SelectField(
        "Operational Status",
        choices=[
            ("", "-- Select --"),
            ("available", "Available"),
            ("assigned", "Assigned"),
            ("in-transit", "In Transit"),
            ("loading", "Loading"),
            ("unloading", "Unloading"),
        ],
        validators=[Optional()]
    )

    # CATONE Frozen Goods lifecycle
    warehouseDock = StringField(
        "Warehouse Dock",
        validators=[Optional(), Length(max=120)]
    )
    storageCell = StringField(
        "Storage Cell",
        validators=[Optional(), Length(max=120)]
    )

    # ANV lifecycle
    installationDate = DateField(
        "Installation Date",
        format='%Y-%m-%d',
        validators=[Optional()]
    )
    endOfLifeStatus = SelectField(
        "End-of-life Status",
        choices=[
            ("", "-- Select --"),
            ("reused", "Reused"),
            ("recycled", "Recycled"),
            ("demolished", "Demolished"),
            ("landfill", "Landfill"),
            ("unknown", "Unknown"),
        ],
        validators=[Optional()]
    )
    confidentialityLevel = SelectField(
        "Confidentiality Level",
        choices=[
            ("", "-- Select --"),
            ("public", "Public"),
            ("restricted", "Restricted"),
        ],
        validators=[Optional()]
    )

    submit = SubmitField('Save Changes')
