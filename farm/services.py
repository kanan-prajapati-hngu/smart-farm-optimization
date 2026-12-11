"""Crop suitability, financial estimation and exact small-scale LP allocation."""
from decimal import Decimal, ROUND_HALF_UP, ROUND_DOWN
from itertools import combinations
import re
from django.db import transaction
from .models import Crop, CropAnalysis

WATER_CAPACITY_MM = {
    "Rainfed": Decimal("650"),
    "Limited irrigation": Decimal("1000"),
    "Assured irrigation": Decimal("1500"),
}
CENT = Decimal("0.01")


def money(value):
    return Decimal(value).quantize(CENT, rounding=ROUND_HALF_UP)


def parse_water_requirement(value):
    """Return the conservative upper end of a dataset range, in mm/season."""
    text = str(value or "").lower().replace(",", "")
    numbers = re.findall(r"\d+(?:\.\d+)?", text)
    if not numbers:
        raise ValueError(f"Cannot interpret crop water requirement: {value!r}")
    return Decimal(numbers[-1]).quantize(CENT)


def normalize_soil(value):
    text = re.sub(r"[^a-z0-9 ]", " ", str(value or "").lower())
    text = re.sub(r"\s+", " ", text).strip()
    text = text.replace("well drained ", "")
    return text


def soil_matches(farm_soil, crop_soil):
    farm = normalize_soil(farm_soil)
    crop = normalize_soil(crop_soil)
    if not farm or not crop:
        return False
    alternatives = [normalize_soil(part) for part in re.split(r"\s+to\s+|,|/", crop)]
    return any(part and (farm == part or farm in part or part in farm) for part in alternatives)


def evaluate_crop(farm, crop):
    reasons, warnings = [], []
    season_ok = crop.suitable_season.strip().lower() == farm.season.strip().lower()
    soil_ok = soil_matches(farm.soil_type, crop.soil_type)
    water_per_acre = parse_water_requirement(crop.water_requirement)
    water_ok = water_per_acre <= Decimal(str(farm.available_water))

    if season_ok:
        reasons.append(f"Season matches: {crop.suitable_season}.")
    else:
        warnings.append(f"Season mismatch: crop dataset lists {crop.suitable_season}.")
    if soil_ok:
        reasons.append(f"Soil is compatible with {crop.soil_type}.")
    else:
        warnings.append(f"Soil mismatch: crop dataset lists {crop.soil_type}.")
    if water_ok:
        reasons.append(f"Water requirement ({water_per_acre} mm/acre planning value) is within the selected water allowance.")
    else:
        warnings.append(f"Water requirement ({water_per_acre} mm/acre) exceeds the selected allowance ({farm.available_water} mm).")

    if crop.ph_min is not None or crop.ph_max is not None:
        ph_ok = (crop.ph_min is None or farm.soil_ph >= crop.ph_min) and (crop.ph_max is None or farm.soil_ph <= crop.ph_max)
        if ph_ok:
            reasons.append("Soil pH is within the crop's stored pH range.")
        else:
            warnings.append("Soil pH is outside the crop's stored pH range.")
    else:
        ph_ok = True
        warnings.append("Crop-specific pH range is unavailable in the supplied dataset; pH was not used to reject this crop.")

    warnings.append("NPK values are stored, but crop-specific NPK thresholds are not present in the supplied dataset.")
    checks = [season_ok, soil_ok, water_ok, ph_ok]
    score = int(sum(checks) * 25)
    suitable = all(checks)
    eligible = season_ok and soil_ok and ph_ok
    return {
        "crop": crop,
        "season_ok": season_ok,
        "soil_ok": soil_ok,
        "water_ok": water_ok,
        "ph_ok": ph_ok,
        "water_mm_per_acre": water_per_acre,
        "score": score,
        "suitable": suitable,
        "eligible": eligible,
        "status": "Suitable" if suitable else "Not Suitable",
        "reasons": reasons + warnings,
        "warnings": warnings,
    }


def _solve_linear(matrix, vector, eps=1e-9):
    """Small pure-Python Gaussian elimination (at most 3x3)."""
    n = len(vector)
    a = [list(map(float, row)) + [float(vector[i])] for i, row in enumerate(matrix)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(a[r][col]))
        if abs(a[pivot][col]) < eps:
            return None
        a[col], a[pivot] = a[pivot], a[col]
        divisor = a[col][col]
        for j in range(col, n + 1):
            a[col][j] /= divisor
        for row in range(n):
            if row == col:
                continue
            factor = a[row][col]
            for j in range(col, n + 1):
                a[row][j] -= factor * a[col][j]
    return [a[i][n] for i in range(n)]


def get_max_crop_share(land_area, eligible_count):
    """Diversification cap by farm size to prevent monocropping risk."""
    if eligible_count <= 1 or land_area < 3.0:
        return 1.0
    if land_area >= 8.0 and eligible_count >= 3:
        return 0.45
    return 0.60


def optimize_allocations(farm, evaluations):
    """Maximize total expected profit with land, budget, water, and diversification caps."""
    candidates = [e for e in evaluations if e["eligible"] and e["crop"].cultivation_cost_per_acre > 0]
    n = len(candidates)
    if not n:
        return {}

    profits, costs, waters = [], [], []
    for item in candidates:
        crop = item["crop"]
        revenue = crop.expected_yield_per_acre * crop.expected_selling_price_per_quintal
        profits.append(float(revenue - crop.cultivation_cost_per_acre))
        costs.append(float(crop.cultivation_cost_per_acre))
        waters.append(float(item["water_mm_per_acre"]))

    L = float(farm.land_area)
    B = float(farm.available_budget)
    W = float(farm.land_area) * float(farm.available_water)
    max_share = get_max_crop_share(L, n)
    U = L * max_share

    constraints = [
        ([1.0] * n, L),
        (costs, B),
        (waters, W),
    ]

    best = [0.0] * n
    best_profit = 0.0

    def try_solution(indices, vals):
        nonlocal best, best_profit
        if any(v < -1e-7 or v > U + 1e-6 for v in vals):
            return
        sol = [0.0] * n
        for idx, v in zip(indices, vals):
            sol[idx] = min(U, max(0.0, v))
        if sum(sol) > L + 1e-6:
            return
        if sum(sol[i] * costs[i] for i in range(n)) > B + 1e-4:
            return
        if sum(sol[i] * waters[i] for i in range(n)) > W + 1e-4:
            return
        obj = sum(sol[i] * profits[i] for i in range(n))
        if obj > best_profit + 1e-6:
            best_profit, best = obj, sol

    def max_feasible_single(idx, rem_L, rem_B, rem_W):
        if rem_L <= 0 or rem_B <= 0 or rem_W <= 0:
            return 0.0
        return min(U, rem_L, rem_B / costs[idx], rem_W / waters[idx] if waters[idx] > 0 else rem_L)

    # 1-crop vertices
    for i in range(n):
        try_solution([i], [max_feasible_single(i, L, B, W)])

    # 2-crop vertices (both free, 1 capped at U, or both capped at U)
    if n >= 2:
        for i, j in combinations(range(n), 2):
            for c1, c2 in combinations(range(3), 2):
                mat = [[constraints[c1][0][i], constraints[c1][0][j]],
                       [constraints[c2][0][i], constraints[c2][0][j]]]
                vec = [constraints[c1][1], constraints[c2][1]]
                sol = _solve_linear(mat, vec)
                if sol is not None:
                    try_solution([i, j], sol)
            for fixed, free in ((i, j), (j, i)):
                rem_L = L - U
                rem_B = B - costs[fixed] * U
                rem_W = W - waters[fixed] * U
                try_solution([fixed, free], [U, max_feasible_single(free, rem_L, rem_B, rem_W)])
            try_solution([i, j], [U, U])

    # 3-crop vertices (all free, 1 capped, 2 capped, or all 3 capped)
    if n >= 3:
        for i, j, k in combinations(range(n), 3):
            mat = [[constraints[c][0][i], constraints[c][0][j], constraints[c][0][k]] for c in range(3)]
            vec = [constraints[c][1] for c in range(3)]
            sol = _solve_linear(mat, vec)
            if sol is not None:
                try_solution([i, j, k], sol)

            trip = (i, j, k)
            for fixed in trip:
                f1, f2 = [x for x in trip if x != fixed]
                rem_vec = [L - U, B - costs[fixed] * U, W - waters[fixed] * U]
                for c1, c2 in combinations(range(3), 2):
                    m2 = [[constraints[c1][0][f1], constraints[c1][0][f2]],
                          [constraints[c2][0][f1], constraints[c2][0][f2]]]
                    s2 = _solve_linear(m2, [rem_vec[c1], rem_vec[c2]])
                    if s2 is not None:
                        try_solution([fixed, f1, f2], [U, s2[0], s2[1]])

            for free in trip:
                f1, f2 = [x for x in trip if x != free]
                rem_L = L - 2.0 * U
                rem_B = B - (costs[f1] + costs[f2]) * U
                rem_W = W - (waters[f1] + waters[f2]) * U
                try_solution([f1, f2, free], [U, U, max_feasible_single(free, rem_L, rem_B, rem_W)])

            try_solution([i, j, k], [U, U, U])

    return {
        item["crop"].pk: Decimal(str(best[i])).quantize(CENT, rounding=ROUND_DOWN)
        for i, item in enumerate(candidates)
    }


@transaction.atomic
def calculate_and_save_recommendations(farm):
    crops = list(Crop.objects.all().order_by("crop_name"))
    evaluations = [evaluate_crop(farm, crop) for crop in crops]
    allocations = optimize_allocations(farm, evaluations)

    eligible_count = sum(1 for e in evaluations if e["eligible"] and e["crop"].cultivation_cost_per_acre > 0)
    max_share_pct = int(get_max_crop_share(float(farm.land_area), eligible_count) * 100)

    CropAnalysis.objects.filter(farm=farm).delete()
    saved = []
    for item in evaluations:
        crop = item["crop"]
        area = allocations.get(crop.pk, Decimal("0.00"))
        cost = money(crop.cultivation_cost_per_acre * area)
        yield_raw = crop.expected_yield_per_acre * area
        yield_total = money(yield_raw)
        revenue = money(yield_raw * crop.expected_selling_price_per_quintal)
        profit = money(revenue - cost)
        water = money(item["water_mm_per_acre"] * area)
        if not item["eligible"]:
            status = "Not Suitable"
        elif area > 0:
            status = "Recommended"
        elif item["suitable"]:
            status = "Suitable - Not Allocated"
        else:
            status = "Eligible - Resource Constrained"
        reasons = item["reasons"][:]
        if area > 0:
            reasons.append(f"Optimizer allocated {area} acres to this crop.")
            if max_share_pct < 100:
                reasons.append(f"Diversification cap applied: max {max_share_pct}% of land per crop to reduce monocropping risk.")
        elif item["eligible"]:
            reasons.append("No area allocated because the profit/resource optimum favored other crop allocations or available resources were insufficient.")
        analysis = CropAnalysis.objects.create(
            farm=farm,
            crop=crop,
            land_allocated=area,
            predicted_yield=yield_total,
            estimated_market_price=crop.expected_selling_price_per_quintal,
            total_cost=cost,
            expected_revenue=revenue,
            expected_profit=profit,
            water_required=water,
            water_mm_per_acre=item["water_mm_per_acre"],
            suitability_status=status,
            suitability_score=item["score"],
            suitability_reasons=reasons,
        )
        saved.append({
            **item,
            "analysis": analysis,
            "crop": crop,
            "land_allocated": area,
            "total_cost": cost,
            "total_yield": yield_total,
            "expected_revenue": revenue,
            "expected_profit": profit,
            "water_required": water,
            "allocated": area > 0,
        })

    saved.sort(key=lambda x: (x["allocated"], x["expected_profit"]), reverse=True)
    return saved
