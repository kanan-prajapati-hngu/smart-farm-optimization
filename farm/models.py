
from django.conf import settings
from django.db import models


class Farmer(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="farmer_profile",
    )
    name = models.CharField(max_length=100)
    email = models.EmailField(max_length=254, blank=True, db_index=True)

    def __str__(self):
        return self.name


class Crop(models.Model):
    crop_name = models.CharField(max_length=100, unique=True)
    suitable_season = models.CharField(max_length=30)
    soil_type = models.CharField(max_length=100)
    cultivation_cost_per_acre = models.DecimalField(max_digits=12, decimal_places=2)
    expected_yield_per_acre = models.DecimalField(max_digits=10, decimal_places=2)
    water_requirement = models.CharField(max_length=50)
    growing_duration = models.PositiveIntegerField(help_text="Duration in days")
    expected_selling_price_per_quintal = models.DecimalField(max_digits=10, decimal_places=2)
    ph_min = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True)
    ph_max = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True)
    ph_status = models.CharField(max_length=30, default="unavailable", blank=True)
    ph_source = models.CharField(max_length=255, default="", blank=True)

    @property
    def name(self):
        return self.crop_name

    def __str__(self):
        return self.crop_name


class FarmDetails(models.Model):
    farmer = models.ForeignKey(
        Farmer,
        on_delete=models.CASCADE,
        related_name="farms"
    )
    location = models.CharField(max_length=80, default="")
    land_area = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Farm area in acres"
    )
    soil_type = models.CharField(max_length=50)
    soil_ph = models.DecimalField(max_digits=4, decimal_places=2, default=7.0)
    nitrogen = models.DecimalField(max_digits=10, decimal_places=2, default=0, help_text="kg/ha")
    phosphorus = models.DecimalField(max_digits=10, decimal_places=2, default=0, help_text="kg/ha")
    potassium = models.DecimalField(max_digits=10, decimal_places=2, default=0, help_text="kg/ha")
    available_budget = models.DecimalField(max_digits=12, decimal_places=2)
    available_water = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        help_text="Planning allowance in mm"
    )
    water_availability = models.CharField(max_length=30, default="")
    season = models.CharField(max_length=20)

    def __str__(self):
        return f"{self.farmer.name} - {self.location}"


class CropAnalysis(models.Model):
    farm = models.ForeignKey(
        FarmDetails,
        on_delete=models.CASCADE,
        related_name="analyses"
    )
    crop = models.ForeignKey(
        Crop,
        on_delete=models.CASCADE,
        related_name="analyses"
    )
    land_allocated = models.DecimalField(max_digits=10, decimal_places=2, default=0, help_text="Acres")
    predicted_yield = models.DecimalField(max_digits=12, decimal_places=2, default=0, help_text="Quintals")
    estimated_market_price = models.DecimalField(max_digits=10, decimal_places=2, default=0, help_text="INR per quintal")
    total_cost = models.DecimalField(max_digits=12, decimal_places=2, default=0, help_text="INR")
    expected_revenue = models.DecimalField(max_digits=12, decimal_places=2, default=0, help_text="INR")
    expected_profit = models.DecimalField(max_digits=12, decimal_places=2, default=0, help_text="INR")
    water_required = models.DecimalField(max_digits=12, decimal_places=2, default=0, help_text="mm-acre")
    water_mm_per_acre = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    suitability_status = models.CharField(max_length=30, default="Not evaluated")
    suitability_score = models.PositiveSmallIntegerField(default=0)
    suitability_reasons = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=("farm", "crop"),
                name="unique_crop_analysis_per_farm"
            )
        ]
        ordering = ("-expected_profit", "crop__crop_name")

    def __str__(self):
        return f"{self.crop.crop_name} - {self.expected_profit}"
