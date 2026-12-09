from decimal import Decimal, InvalidOperation
from django.shortcuts import render, redirect
from .models import Crop, Farmer, FarmDetails, CropAnalysis


def normalize_soil(soil):
    soil = (soil or "").strip().lower().replace("-", " ")
    if soil == "loamy":
        return "loam"
    return soil


def parse_decimal(value, field_label, min_val=None, max_val=None, required=True):
    raw = (value or "").strip()
    if not raw:
        if required:
            raise ValueError(f"{field_label} is required.")
        return None
    try:
        num = Decimal(raw)
    except InvalidOperation:
        raise ValueError(f"{field_label} must be a valid number.")
    if min_val is not None and num < min_val:
        raise ValueError(f"{field_label} must be at least {min_val}.")
    if max_val is not None and num > max_val:
        raise ValueError(f"{field_label} must be at most {max_val}.")
    return num


def indian_format(value):
    number = str(int(round(value)))
    if len(number) <= 3:
        return number
    last_three = number[-3:]
    remaining = number[:-3]
    groups = []
    while remaining:
        groups.insert(0, remaining[-2:])
        remaining = remaining[:-2]
    return ",".join(groups + [last_three])


def soil_matches(farm_soil, crop_soil):
    f = normalize_soil(farm_soil)
    c = normalize_soil(crop_soil)
    if not f or not c:
        return False
    return f == c or f in c or c in f


def save_farm_details(request, farm=None):
    location = request.POST.get("location", "").strip()
    season = request.POST.get("season", "").strip()
    soil_type = request.POST.get("soil_type", "").strip()
    water_availability = request.POST.get("water_availability", "").strip()

    if not location:
        raise ValueError("Location is required.")
    if not season:
        raise ValueError("Season is required.")
    if not soil_type:
        raise ValueError("Soil type is required.")

    land_area = parse_decimal(request.POST.get("farm_area"), "Land area", min_val=Decimal("0.01"))
    budget = parse_decimal(request.POST.get("budget"), "Budget", min_val=Decimal("0"))
    soil_ph = parse_decimal(
        request.POST.get("soil_ph"), "Soil pH", min_val=Decimal("0"), max_val=Decimal("14"), required=False
    )
    nitrogen = parse_decimal(request.POST.get("nitrogen"), "Nitrogen", min_val=Decimal("0"), required=False)
    phosphorus = parse_decimal(request.POST.get("phosphorus"), "Phosphorus", min_val=Decimal("0"), required=False)
    potassium = parse_decimal(request.POST.get("potassium"), "Potassium", min_val=Decimal("0"), required=False)

    farmer, _ = Farmer.objects.get_or_create(name="Demo Farmer")

    if farm is None:
        farm = FarmDetails(farmer=farmer)

    farm.farmer = farmer
    farm.location = location
    farm.land_area = land_area
    farm.season = season
    farm.soil_type = soil_type
    farm.soil_ph = soil_ph if soil_ph is not None else Decimal("7.00")
    farm.nitrogen = nitrogen if nitrogen is not None else Decimal("0.00")
    farm.phosphorus = phosphorus if phosphorus is not None else Decimal("0.00")
    farm.potassium = potassium if potassium is not None else Decimal("0.00")
    farm.available_budget = budget
    farm.available_water = Decimal("0.00")
    farm.water_availability = water_availability

    farm.save()
    return farm


def _farm_form_context(request, is_update=False, farm=None, saved=False, error=None):
    post = request.POST if request.method == "POST" and error else None

    def pick(post_key, farm_attr):
        if post is not None:
            return post.get(post_key, "")
        if farm is not None:
            val = getattr(farm, farm_attr, "")
            return "" if val is None else str(val)
        return ""

    return {
        "is_update": is_update,
        "farm": farm,
        "saved": saved,
        "error": error,
        "val_location": pick("location", "location"),
        "val_farm_area": pick("farm_area", "land_area"),
        "val_season": pick("season", "season"),
        "val_water": pick("water_availability", "water_availability"),
        "val_budget": pick("budget", "available_budget"),
        "val_soil_type": pick("soil_type", "soil_type"),
        "val_soil_ph": pick("soil_ph", "soil_ph"),
        "val_nitrogen": pick("nitrogen", "nitrogen"),
        "val_phosphorus": pick("phosphorus", "phosphorus"),
        "val_potassium": pick("potassium", "potassium"),
    }


def build_crop_evaluations(farm):
    crops = Crop.objects.all()
    area = farm.land_area
    farm_season = (farm.season or "").strip().lower()
    results = []

    for crop in crops:
        season_ok = crop.suitable_season.strip().lower() == farm_season
        soil_ok = soil_matches(farm.soil_type, crop.soil_type)

        reasons = []
        warnings = []

        if season_ok:
            reasons.append(f"Matches {crop.suitable_season} season")
        else:
            warnings.append(f"Best for {crop.suitable_season} (selected: {farm.season})")

        if soil_ok:
            reasons.append(f"Compatible with soil ({crop.soil_type})")
        else:
            warnings.append(f"Soil mismatch: requires {crop.soil_type}")

        if (crop.ph_status or "").strip().lower() == "unavailable" or (
            crop.ph_min is None and crop.ph_max is None
        ):
            warnings.append("Soil pH suitability: Unknown (dataset pH data unavailable)")

        if season_ok and soil_ok:
            status = "Suitable"
            score = 100
        elif season_ok or soil_ok:
            status = "Partially Suitable"
            score = 50
        else:
            status = "Not Suitable"
            score = 0

        total_cost = crop.cultivation_cost_per_acre * area
        total_yield = crop.expected_yield_per_acre * area
        expected_revenue = total_yield * crop.expected_selling_price_per_quintal
        expected_profit = expected_revenue - total_cost
        profit_per_acre = expected_profit / area if area > 0 else Decimal("0.00")

        results.append({
            "crop": crop,
            "status": status,
            "score": score,
            "is_suitable": status == "Suitable",
            "reasons": reasons,
            "warnings": warnings,
            "profit_per_acre": profit_per_acre,
            "profit_per_acre_display": indian_format(profit_per_acre),
            "total_cost": total_cost,
            "total_yield": total_yield,
            "total_yield_display": indian_format(total_yield),
            "expected_revenue": expected_revenue,
            "expected_profit": expected_profit,
            "total_cost_display": indian_format(total_cost),
            "expected_revenue_display": indian_format(expected_revenue),
            "expected_profit_display": indian_format(expected_profit),
        })

    results.sort(key=lambda item: (item["score"], item["expected_profit"]), reverse=True)
    return results


def dashboard(request):
    latest_farm = FarmDetails.objects.select_related("farmer").order_by("-id").first()
    crops_qs = Crop.objects.all().order_by("crop_name")
    crop_count = crops_qs.count()

    seasons = []
    for c in crops_qs:
        s = (c.suitable_season or "").strip()
        if s and s not in seasons:
            seasons.append(s)

    lowest_cost_crop = crops_qs.order_by("cultivation_cost_per_acre").first()
    highest_price_crop = crops_qs.order_by("-expected_selling_price_per_quintal").first()

    evaluations = build_crop_evaluations(latest_farm) if latest_farm else []
    top_crop = evaluations[0] if evaluations else None

    return render(
        request,
        "farm/dashboard.html",
        {
            "latest_farm": latest_farm,
            "crops": crops_qs,
            "crop_count": crop_count,
            "seasons_count": len(seasons),
            "seasons_display": ", ".join(seasons) if seasons else "None",
            "lowest_cost_crop": lowest_cost_crop,
            "highest_price_crop": highest_price_crop,
            "evaluations": evaluations,
            "top_crop": top_crop,
        },
    )


def login(request):
    return render(request, "farm/login.html")


def register(request):
    return render(request, "farm/register.html")


def farm_input(request):
    if request.method == "POST":
        try:
            save_farm_details(request)
            return render(
                request,
                "farm/farm-input.html",
                _farm_form_context(request, is_update=False, farm=None, saved=True),
            )
        except ValueError as exc:
            return render(
                request,
                "farm/farm-input.html",
                _farm_form_context(request, is_update=False, farm=None, error=str(exc)),
            )

    return render(
        request,
        "farm/farm-input.html",
        _farm_form_context(request, is_update=False, farm=None),
    )


def update_farm(request):
    farm = FarmDetails.objects.order_by("-id").first()
    if farm is None:
        return redirect("farm_input")

    if request.method == "POST":
        try:
            save_farm_details(request, farm)
            return render(
                request,
                "farm/farm-input.html",
                _farm_form_context(request, is_update=True, farm=farm, saved=True),
            )
        except ValueError as exc:
            return render(
                request,
                "farm/farm-input.html",
                _farm_form_context(request, is_update=True, farm=farm, error=str(exc)),
            )

    return render(
        request,
        "farm/farm-input.html",
        _farm_form_context(request, is_update=True, farm=farm),
    )


def crop_list(request):
    crops = Crop.objects.all().order_by("crop_name")
    return render(request, "farm/crop_list.html", {"crops": crops})


def crops(request):
    crops_qs = Crop.objects.all().order_by("crop_name")
    return render(request, "farm/crops.html", {"crops": crops_qs})


def recommendation(request):
    latest_farm = FarmDetails.objects.order_by("-id").first()
    evaluations = []
    suitable_crops = []

    if latest_farm:
        evaluations = build_crop_evaluations(latest_farm)
        suitable_crops = [item["crop"] for item in evaluations if item["is_suitable"]]

        CropAnalysis.objects.filter(farm=latest_farm).delete()
        for item in evaluations:
            crop = item["crop"]
            CropAnalysis.objects.create(
                farm=latest_farm,
                crop=crop,
                land_allocated=latest_farm.land_area,
                predicted_yield=item["total_yield"],
                estimated_market_price=crop.expected_selling_price_per_quintal,
                total_cost=item["total_cost"],
                expected_revenue=item["expected_revenue"],
                expected_profit=item["expected_profit"],
                water_required=Decimal("0.00"),
            )

    return render(
        request,
        "farm/recommendation.html",
        {
            "latest_farm": latest_farm,
            "suitable_crops": suitable_crops,
            "calculated_crops": evaluations,
        },
    )