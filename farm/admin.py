
from django.contrib import admin

from .models import Farmer, Crop, FarmDetails, CropAnalysis


@admin.register(Farmer)
class FarmerAdmin(admin.ModelAdmin):

    list_display = ("id", "name", "email", "user")

    search_fields = (
        "name",
        "email",
        "user__username",
        "user__email",
    )


@admin.register(Crop)
class CropAdmin(admin.ModelAdmin):

    list_display = (
        "crop_name",
        "suitable_season",
        "soil_type",
        "cultivation_cost_per_acre",
        "expected_yield_per_acre",
        "water_requirement",
        "growing_duration",
        "expected_selling_price_per_quintal",
    )

    search_fields = (
        "crop_name",
        "suitable_season",
        "soil_type",
    )

    list_filter = (
        "suitable_season",
        "ph_status",
    )


@admin.register(FarmDetails)
class FarmDetailsAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "farmer",
        "location",
        "land_area",
        "season",
        "available_budget",
        "water_availability",
    )

    list_filter = (
        "season",
        "soil_type",
        "water_availability",
    )

    search_fields = (
        "farmer__name",
        "farmer__email",
        "location",
    )


@admin.register(CropAnalysis)
class CropAnalysisAdmin(admin.ModelAdmin):

    list_display = (
        "farm",
        "crop",
        "suitability_status",
        "land_allocated",
        "expected_profit",
        "created_at",
    )

    list_filter = (
        "suitability_status",
        "crop__crop_name",
        "created_at",
    )

    search_fields = (
        "farm__farmer__name",
        "farm__farmer__email",
        "crop__crop_name",
    )
