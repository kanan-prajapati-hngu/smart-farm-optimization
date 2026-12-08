from django.contrib import admin
from .models import Farmer, Crop, FarmDetails, CropAnalysis


@admin.register(Farmer)
class FarmerAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'phone_number')
    search_fields = ('name', 'phone_number')


@admin.register(Crop)
class CropAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'crop_name',
        'suitable_season',
        'soil_type',
        'cultivation_cost_per_acre',
        'expected_yield_per_acre',
        'growing_duration',
        'expected_selling_price_per_quintal',
    )
    search_fields = ('crop_name', 'suitable_season', 'soil_type')
    list_filter = ('suitable_season', 'soil_type')


@admin.register(FarmDetails)
class FarmDetailsAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'farmer',
        'land_area',
        'soil_type',
        'season',
        'available_budget',
    )
    list_filter = ('season', 'soil_type')


@admin.register(CropAnalysis)
class CropAnalysisAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'farm',
        'crop',
        'expected_profit',
        'created_at',
    )
    list_filter = ('crop__crop_name', 'created_at')