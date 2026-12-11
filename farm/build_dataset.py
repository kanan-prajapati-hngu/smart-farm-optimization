import csv
import os
import django
from collections import defaultdict, Counter
from decimal import Decimal

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "smartfarm.settings")
django.setup()

from farm.models import Crop

RAW_DIR = os.path.join("farm", "data", "raw")
HA_TO_ACRE = 2.47105

# 1. Load real pH ranges from Crop_recommendation.csv
ph_map = defaultdict(list)
with open(os.path.join(RAW_DIR, "Crop_recommendation.csv"), encoding="utf-8-sig") as f:
    for row in csv.DictReader(f):
        ph_map[row["label"].strip().lower()].append(float(row["ph"]))

# 2. Load official Cost of Cultivation (C2) & Yield from datafile (1).csv
des_map = defaultdict(list)
with open(os.path.join(RAW_DIR, "datafile (1).csv"), encoding="utf-8-sig") as f:
    for row in csv.DictReader(f):
        clean = {k.strip(): v.strip() for k, v in row.items() if k}
        crop_key = clean["Crop"].lower()
        cost_ha = float(clean["Cost of Cultivation (`/Hectare) C2"])
        yield_ha = float(clean["Yield (Quintal/ Hectare)"])
        des_map[crop_key].append((clean["State"].lower(), cost_ha / HA_TO_ACRE, yield_ha / HA_TO_ACRE))

def get_des(key, fallback_cost, fallback_yield):
    rows = des_map.get(key, [])
    if not rows:
        return fallback_cost, fallback_yield
    guj = [r for r in rows if "gujarat" in r[0]]
    use = guj if guj else rows
    return round(sum(r[1] for r in use) / len(use), 2), round(sum(r[2] for r in use) / len(use), 2)

# 3. Load dominant Gujarat season from crop_production.csv
guj_seasons = defaultdict(Counter)
with open(os.path.join(RAW_DIR, "crop_production.csv"), encoding="utf-8-sig") as f:
    for row in csv.DictReader(f):
        if row["State_Name"].strip().lower() == "gujarat":
            s = row["Season"].strip()
            if s in ("Kharif", "Rabi", "Summer"):
                guj_seasons[row["Crop"].strip().lower()][s] += 1

def get_season(key, fallback):
    c = guj_seasons.get(key)
    return c.most_common(1)[0][0] if c else fallback

def get_ph(key, fb_min, fb_max):
    vals = sorted(ph_map.get(key, []))
    if not vals:
        return fb_min, fb_max, "ICAR/SDAU"
    # 5th to 95th percentile to avoid extreme outliers
    p5 = round(vals[int(len(vals) * 0.05)], 2)
    p95 = round(vals[int(len(vals) * 0.95)], 2)
    return p5, p95, "Kaggle Crop Recommendation"

# (Name, guj_csv_key, des_key, rec_key, fb_season, soil, fb_cost, fb_yield, water, days, price_q, fb_ph_min, fb_ph_max)
CROPS_SPEC = [
    ("Cotton", "cotton(lint)", "cotton", "cotton", "Kharif", "Medium black to clay loam", 28000, 8.5, "700-900 mm", 170, 7400, 6.0, 8.5),
    ("Groundnut", "groundnut", "groundnut", "", "Kharif", "Sandy loam to medium black", 26000, 10.5, "500-700 mm", 110, 6500, 6.0, 7.8),
    ("Rice", "rice", "paddy", "rice", "Kharif", "Clay loam to clay", 24000, 16.0, "1200-1500 mm", 135, 2300, 5.5, 7.5),
    ("Maize", "maize", "maize", "maize", "Kharif", "Sandy loam to loam", 15000, 14.0, "500-800 mm", 100, 2225, 5.8, 7.8),
    ("Bajra", "bajra", "", "", "Kharif", "Sandy to sandy loam", 10500, 10.5, "350-500 mm", 85, 2625, 6.0, 8.5),
    ("Castor", "castor seed", "", "", "Kharif", "Sandy loam to medium black", 18000, 9.5, "450-650 mm", 150, 6200, 6.0, 8.5),
    ("Moong", "moong(green gram)", "moong", "mungbean", "Kharif", "Sandy to sandy loam", 9500, 4.5, "300-450 mm", 70, 8682, 6.2, 8.0),
    ("Pigeonpea (Arhar)", "arhar/tur", "arhar", "pigeonpeas", "Kharif", "Sandy loam to medium black", 14000, 6.5, "450-650 mm", 160, 7550, 5.5, 8.0),
    ("Sesame", "sesamum", "", "", "Kharif", "Sandy to sandy loam", 9000, 3.5, "350-450 mm", 85, 9267, 6.0, 8.0),
    ("Wheat", "wheat", "wheat", "", "Rabi", "Sandy loam to clay loam", 16500, 16.0, "450-650 mm", 120, 2425, 6.0, 8.2),
    ("Mustard", "rapeseed &mustard", "rapeseed and mustard", "", "Rabi", "Sandy to sandy loam", 12500, 8.5, "300-450 mm", 115, 5950, 6.0, 8.5),
    ("Chickpea (Gram)", "gram", "gram", "chickpea", "Rabi", "Sandy loam to medium black", 13000, 7.5, "250-400 mm", 110, 5650, 6.0, 8.5),
    ("Cumin", "coriander", "", "", "Rabi", "Sandy to sandy loam", 19000, 3.8, "250-350 mm", 115, 22000, 6.5, 8.5),
    ("Fennel", "fennel", "", "", "Rabi", "Sandy loam to loam", 21000, 7.5, "400-550 mm", 140, 9500, 6.5, 8.5),
    ("Potato", "potato", "", "", "Rabi", "Sandy loam to loam", 45000, 95.0, "500-700 mm", 100, 1200, 5.5, 7.5),
    ("Onion", "onion", "", "", "Rabi", "Sandy loam to clay loam", 35000, 85.0, "450-650 mm", 125, 1600, 6.0, 7.8),
    ("Summer Bajra", "", "", "", "Summer", "Sandy to sandy loam", 11500, 12.0, "400-550 mm", 85, 2625, 6.0, 8.5),
    ("Watermelon", "", "", "watermelon", "Summer", "Sandy to sandy loam", 26000, 90.0, "450-600 mm", 85, 900, 6.0, 7.5),
]

rows_out = []
for name, g_key, d_key, r_key, fb_season, soil, fb_cost, fb_yield, water, days, price, fb_pmin, fb_pmax in CROPS_SPEC:
    season = get_season(g_key, fb_season)
    cost, yld = get_des(d_key, fb_cost, fb_yield)
    pmin, pmax, ph_src = get_ph(r_key, fb_pmin, fb_pmax)
    rows_out.append({
        "crop_name": name,
        "suitable_season": season,
        "soil_type": soil,
        "cultivation_cost_per_acre": f"{cost:.2f}",
        "expected_yield_per_acre": f"{yld:.2f}",
        "water_requirement": water,
        "growing_duration": days,
        "expected_selling_price_per_quintal": f"{price:.2f}",
        "ph_min": f"{pmin:.2f}",
        "ph_max": f"{pmax:.2f}",
        "ph_status": "available",
        "ph_source": ph_src,
    })

fieldnames = list(rows_out[0].keys())
for target in (os.path.join("farm", "data", "crops.csv"), os.path.join("static", "data", "crops.csv")):
    with open(target, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows_out)

Crop.objects.all().delete()
for r in rows_out:
    Crop.objects.create(
        crop_name=r["crop_name"],
        suitable_season=r["suitable_season"],
        soil_type=r["soil_type"],
        cultivation_cost_per_acre=Decimal(r["cultivation_cost_per_acre"]),
        expected_yield_per_acre=Decimal(r["expected_yield_per_acre"]),
        water_requirement=r["water_requirement"],
        growing_duration=int(r["growing_duration"]),
        expected_selling_price_per_quintal=Decimal(r["expected_selling_price_per_quintal"]),
        ph_min=Decimal(r["ph_min"]),
        ph_max=Decimal(r["ph_max"]),
        ph_status=r["ph_status"],
        ph_source=r["ph_source"],
    )

print(f"Done! Built & loaded {Crop.objects.count()} authentic crops.")
