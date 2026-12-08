
from farm.models import Crop

crops = [
    {
        "name": "Groundnut",
        "season": "Kharif",
        "soil_type": "Sandy loam",
        "cultivation_cost_per_acre": 22000,
        "expected_yield_per_acre": 12,
        "expected_price_per_quintal": 6000,
        "water_requirement_per_acre": 350,
    },
    {
        "name": "Cotton",
        "season": "Kharif",
        "soil_type": "Black",
        "cultivation_cost_per_acre": 25000,
        "expected_yield_per_acre": 10,
        "expected_price_per_quintal": 7000,
        "water_requirement_per_acre": 600,
    },
    {
        "name": "Chickpea",
        "season": "Rabi",
        "soil_type": "Loam",
        "cultivation_cost_per_acre": 16000,
        "expected_yield_per_acre": 8,
        "expected_price_per_quintal": 5500,
        "water_requirement_per_acre": 250,
    },
    {
        "name": "Sesame",
        "season": "Summer",
        "soil_type": "Sandy loam",
        "cultivation_cost_per_acre": 14000,
        "expected_yield_per_acre": 5,
        "expected_price_per_quintal": 9000,
        "water_requirement_per_acre": 300,
    },
]

for crop_data in crops:
    Crop.objects.update_or_create(
        name=crop_data["name"],
        defaults=crop_data
    )

print("Crop data added successfully!")
print("Total crops:", Crop.objects.count())
