from django.db import models

# 1. Farmer Model
class Farmer(models.Model):
    name = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=15, blank=True)

    def __str__(self):
        return self.name

#2. Crop Model
class Crop(models.Model):
    name = models.CharField(max_length=100)
    season = models.CharField(max_length=20)
    soil_type = models.CharField(max_length=50)

    cultivation_cost_per_acre = models.DecimalField(max_digits=12, decimal_places=2)
    expected_yield_per_acre = models.DecimalField(max_digits=10, decimal_places=2)
    expected_price_per_quintal = models.DecimalField(max_digits=10, decimal_places=2)
    water_requirement_per_acre = models.DecimalField(max_digits=12, decimal_places=2)

    def __str__(self):
        return self.name

#3. FarmDetails Model
class FarmDetails(models.Model):
    farmer = models.ForeignKey(
        Farmer, on_delete=models.CASCADE, related_name='farms'
        )

    land_area = models.DecimalField(max_digits=10, decimal_places=2)
    soil_type = models.CharField(max_length=50)
    soil_ph = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True)
    available_budget = models.DecimalField(max_digits=12, decimal_places=2)
    available_water = models.DecimalField(max_digits=12, decimal_places=2)
    season = models.CharField(max_length=20)

#4. CropAnalysis Model
class CropAnalysis(models.Model):
    farm = models.ForeignKey(FarmDetails, on_delete=models.CASCADE, related_name='analyses')
    crop = models.ForeignKey(Crop, on_delete=models.CASCADE, related_name='analyses')
    land_allocated = models.DecimalField(max_digits=10, decimal_places=2)
    predicted_yield = models.DecimalField(max_digits=12, decimal_places=2)
    estimated_market_price = models.DecimalField(max_digits=10, decimal_places=2)
    total_cost = models.DecimalField(max_digits=12, decimal_places=2)
    expected_revenue = models.DecimalField(max_digits=12, decimal_places=2)
    expected_profit = models.DecimalField(max_digits=12, decimal_places=2)
    water_required = models.DecimalField(max_digits=12, decimal_places=2)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.crop.name} - {self.expected_profit}"
