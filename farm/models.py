from django.db import models

# 1. Farmer Model
class Farmer(models.Model):
    name = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=15, blank=True)

    def __str__(self):
        return self.name


# 2. Crop Model (aligned with farm/data/crops.csv)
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


# 3. FarmDetails Model
class FarmDetails(models.Model):
    farmer = models.ForeignKey(
        Farmer, on_delete=models.CASCADE, related_name='farms'
    )

    location = models.CharField(max_length=80, default="")
    land_area = models.DecimalField(max_digits=10, decimal_places=2)
    soil_type = models.CharField(max_length=50)
    soil_ph = models.DecimalField(max_digits=4, decimal_places=2, default=7.0)

    nitrogen = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    phosphorus = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    potassium = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    available_budget = models.DecimalField(max_digits=12, decimal_places=2)
    available_water = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    water_availability = models.CharField(max_length=30, default="")

    season = models.CharField(max_length=20)

    def __str__(self):
        return f"{self.farmer.name} - {self.location}"


# 4. CropAnalysis Model
class CropAnalysis(models.Model):
    farm = models.ForeignKey(
        FarmDetails, on_delete=models.CASCADE, related_name='analyses'
    )
    crop = models.ForeignKey(
        Crop, on_delete=models.CASCADE, related_name='analyses'
    )

    land_allocated = models.DecimalField(max_digits=10, decimal_places=2)
    predicted_yield = models.DecimalField(max_digits=12, decimal_places=2)
    estimated_market_price = models.DecimalField(max_digits=10, decimal_places=2)
    total_cost = models.DecimalField(max_digits=12, decimal_places=2)
    expected_revenue = models.DecimalField(max_digits=12, decimal_places=2)
    expected_profit = models.DecimalField(max_digits=12, decimal_places=2)
    water_required = models.DecimalField(max_digits=12, decimal_places=2)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.crop.crop_name} - {self.expected_profit}"