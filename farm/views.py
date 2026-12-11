
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth import authenticate
from django.contrib.auth import login as auth_login
from django.contrib.auth import logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import render, redirect
from django.views.decorators.http import require_POST

from .forms import RegistrationForm, LoginForm, FarmInputForm
from .models import Crop, Farmer, FarmDetails, CropAnalysis
from .services import calculate_and_save_recommendations


def get_farmer_profile(user):
    farmer, created = Farmer.objects.get_or_create(
        user=user,
        defaults={
            "name": user.get_full_name().strip() or user.username,
            "email": user.email or (
                user.username if "@" in user.username else ""
            ),
        },
    )

    if not farmer.email and user.email:
        farmer.email = user.email
        farmer.save(update_fields=["email"])

    return farmer


def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    form = LoginForm(request.POST or None)
    error = None

    if request.method == "POST" and form.is_valid():

        email = form.cleaned_data["email"].strip().lower()
        password = form.cleaned_data["password"]

        user = authenticate(
            request,
            username=email,
            password=password
        )

        if user is not None and user.is_active:
            auth_login(request, user)
            get_farmer_profile(user)

            return redirect("dashboard")

        error = "Invalid email address or password."

    return render(
        request,
        "farm/login.html",
        {
            "form": form,
            "error": error
        }
    )


def register(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    form = RegistrationForm(request.POST or None)

    if request.method == "POST" and form.is_valid():

        with transaction.atomic():
            user = form.save()

        auth_login(request, user)

        messages.success(
            request,
            "Your account has been created successfully."
        )

        return redirect("dashboard")

    return render(
        request,
        "farm/register.html",
        {"form": form}
    )


@require_POST
def logout_view(request):
    auth_logout(request)

    messages.info(
        request,
        "You have been logged out."
    )

    return redirect("login")


def ensure_latest_analysis(farm):
    expected = Crop.objects.count()
    current = farm.analyses.count()

    stale = farm.analyses.filter(
        suitability_status="Not evaluated"
    ).exists()

    allocated_land = sum(
        (a.land_allocated for a in farm.analyses.all()),
        Decimal("0.00"),
    )
    allocated_cost = sum(
        (a.total_cost for a in farm.analyses.all()),
        Decimal("0.00"),
    )
    allocated_water = sum(
        (a.water_required for a in farm.analyses.all()),
        Decimal("0.00"),
    )

    limits_exceeded = (
        allocated_land > farm.land_area
        or allocated_cost > farm.available_budget
        or allocated_water > (farm.land_area * farm.available_water)
    )

    if current != expected or stale or limits_exceeded:
        calculate_and_save_recommendations(farm)


def _farm_initial(farm=None):
    if not farm:
        return {}

    return {
        "location": farm.location,
        "farm_area": farm.land_area,
        "season": farm.season,
        "water_availability": farm.water_availability,
        "budget": farm.available_budget,
        "soil_type": farm.soil_type,
        "soil_ph": farm.soil_ph,
        "nitrogen": farm.nitrogen,
        "phosphorus": farm.phosphorus,
        "potassium": farm.potassium,
    }


@login_required
def dashboard(request):

    farmer = get_farmer_profile(request.user)

    crops_qs = Crop.objects.all().order_by("crop_name")

    latest_farm = (
        FarmDetails.objects
        .filter(farmer=farmer)
        .order_by("-id")
        .first()
    )

    analyses = CropAnalysis.objects.none()

    if latest_farm:
        ensure_latest_analysis(latest_farm)

        analyses = (
            latest_farm.analyses
            .select_related("crop")
            .order_by("-expected_profit", "crop__crop_name")
        )

    allocated = [
        a for a in analyses
        if a.land_allocated > 0
    ]

    total_profit = sum(
        (a.expected_profit for a in allocated),
        Decimal("0.00")
    )

    total_cost = sum(
        (a.total_cost for a in allocated),
        Decimal("0.00")
    )

    land_used = sum(
        (a.land_allocated for a in allocated),
        Decimal("0.00")
    )

    seasons = sorted(
        set(c.suitable_season for c in crops_qs)
    )

    lowest_cost_crop = (
        crops_qs
        .order_by("cultivation_cost_per_acre")
        .first()
    )

    highest_price_crop = (
        crops_qs
        .order_by("-expected_selling_price_per_quintal")
        .first()
    )

    chart_data = [
        {
            "crop": a.crop.crop_name,
            "profit": float(a.expected_profit),
            "area": float(a.land_allocated)
        }
        for a in allocated
    ]

    return render(
        request,
        "farm/dashboard.html",
        {
            "latest_farm": latest_farm,
            "crops": crops_qs,
            "crop_count": crops_qs.count(),
            "seasons_count": len(seasons),
            "seasons_display": ", ".join(seasons) if seasons else "None",
            "lowest_cost_crop": lowest_cost_crop,
            "highest_price_crop": highest_price_crop,
            "analyses": analyses,
            "allocated_analyses": allocated,
            "total_profit": total_profit,
            "total_cost": total_cost,
            "land_used": land_used,
            "chart_data": chart_data,
        }
    )



@login_required
def farm_input(request):

    farmer = get_farmer_profile(request.user)

    if request.method == "POST":

        form = FarmInputForm(request.POST)

        if form.is_valid():

            with transaction.atomic():

                farm = form.save(farmer=farmer)

                calculate_and_save_recommendations(farm)

            messages.success(
                request,
                "Farm profile saved and crop analysis completed."
            )

            return redirect("recommendation")

    else:

        # Load the farmer's latest saved farm details.
        latest = (
            FarmDetails.objects
            .filter(farmer=farmer)
            .order_by("-id")
            .first()
        )

        form = FarmInputForm(
            initial=_farm_initial(latest)
        )

    return render(
        request,
        "farm/farm-input.html",
        {
            "form": form,
            "is_update": False,
            "farm": None,
            "saved": False,
            "error": None,
            **_farm_template_values(form),
        }
    )

def _farm_template_values(form):

    values = {}

    mapping = {
        "location": "val_location",
        "farm_area": "val_farm_area",
        "season": "val_season",
        "water_availability": "val_water",
        "budget": "val_budget",
        "soil_type": "val_soil_type",
        "soil_ph": "val_soil_ph",
        "nitrogen": "val_nitrogen",
        "phosphorus": "val_phosphorus",
        "potassium": "val_potassium",
    }

    for field, context_key in mapping.items():

        if form.is_bound:
            values[context_key] = form.data.get(field, "")
        else:
            values[context_key] = form.initial.get(field, "")

    return values


@login_required
def update_farm(request):

    farmer = get_farmer_profile(request.user)

    farm = (
        FarmDetails.objects
        .filter(farmer=farmer)
        .order_by("-id")
        .first()
    )

    if farm is None:
        return redirect("farm_input")

    error = None

    if request.method == "POST":

        form = FarmInputForm(request.POST)

        if form.is_valid():

            with transaction.atomic():

                farm = form.save(
                    farmer=farmer,
                    instance=farm
                )

                calculate_and_save_recommendations(farm)

            messages.success(
                request,
                "Farm profile updated and crop analysis recalculated."
            )

            return redirect("recommendation")

        error = "Please correct the highlighted farm input fields."

    else:

        form = FarmInputForm(
            initial=_farm_initial(farm)
        )

    return render(
        request,
        "farm/farm-input.html",
        {
            "form": form,
            "is_update": True,
            "farm": farm,
            "saved": False,
            "error": error,
            **_farm_template_values(form),
        }
    )


@login_required
def crop_list(request):

    crops = Crop.objects.all().order_by("crop_name")

    return render(
        request,
        "farm/crops.html",
        {"crops": crops}
    )


@login_required
def crops(request):

    crops_qs = Crop.objects.all().order_by("crop_name")

    return render(
        request,
        "farm/crops.html",
        {"crops": crops_qs}
    )


@login_required
def recommendation(request):

    farmer = get_farmer_profile(request.user)

    latest_farm = (
        FarmDetails.objects
        .filter(farmer=farmer)
        .order_by("-id")
        .first()
    )

    calculated_crops = []
    suitable_crops = []
    allocated_crops = []

    totals = {
        "cost": Decimal("0"),
        "revenue": Decimal("0"),
        "profit": Decimal("0"),
        "area": Decimal("0"),
    }

    if latest_farm:

        ensure_latest_analysis(latest_farm)

        records = (
            latest_farm.analyses
            .select_related("crop")
            .all()
        )

        for record in records:

            item = {
                "crop": record.crop,
                "status": record.suitability_status,
                "score": record.suitability_score,
                "reasons": record.suitability_reasons,
                "is_suitable": record.suitability_status != "Not Suitable",
                "land_allocated": record.land_allocated,
                "total_cost": record.total_cost,
                "total_yield": record.predicted_yield,
                "expected_revenue": record.expected_revenue,
                "expected_profit": record.expected_profit,
                "water_required": record.water_required,
                "water_mm_per_acre": record.water_mm_per_acre,
                "allocated": record.land_allocated > 0,
            }

            calculated_crops.append(item)

            if item["is_suitable"]:
                suitable_crops.append(record.crop)

            if item["allocated"]:

                allocated_crops.append(item)

                totals["cost"] += record.total_cost
                totals["revenue"] += record.expected_revenue
                totals["profit"] += record.expected_profit
                totals["area"] += record.land_allocated

    return render(
        request,
        "farm/recommendation.html",
        {
            "latest_farm": latest_farm,
            "suitable_crops": suitable_crops,
            "calculated_crops": calculated_crops,
            "allocated_crops": allocated_crops,
            "totals": totals,
        }
    )
