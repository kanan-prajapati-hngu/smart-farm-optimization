import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from farm.models import Crop

def parse_decimal(value):
    cleaned = (value or "").strip()
    if not cleaned:
        return None
    try:
        return Decimal(cleaned)
    except InvalidOperation:
        return None

class Command(BaseCommand):
    help = "Import or update the 5 finalized crops from farm/data/crops.csv"

    def add_arguments(self, parser):
        parser.add_argument(
            "--path",
            default=str(Path(settings.BASE_DIR) / "farm" / "data" / "crops.csv"),
            help="Path to crops CSV file",
        )

    def handle(self, *args, **options):
        csv_path = Path(options["path"])
        if not csv_path.exists():
            raise CommandError(f"CSV file not found: {csv_path}")

        imported_count = 0
        with csv_path.open(mode="r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            for row_num, row in enumerate(reader, start=2):
                crop_name = (row.get("crop_name") or "").strip()
                if not crop_name:
                    self.stderr.write(f"Row {row_num}: skipped (missing crop_name)")
                    continue

                cost = parse_decimal(row.get("cultivation_cost_per_acre"))
                yield_val = parse_decimal(row.get("expected_yield_per_acre"))
                price = parse_decimal(row.get("expected_selling_price_per_quintal"))
                duration_raw = (row.get("growing_duration") or "").strip()

                if None in (cost, yield_val, price) or not duration_raw.isdigit():
                    self.stderr.write(f"Row {row_num} ({crop_name}): invalid numeric field")
                    continue

                Crop.objects.update_or_create(
                    crop_name=crop_name,
                    defaults={
                        "suitable_season": (row.get("suitable_season") or "").strip(),
                        "soil_type": (row.get("soil_type") or "").strip(),
                        "cultivation_cost_per_acre": cost,
                        "expected_yield_per_acre": yield_val,
                        "water_requirement": (row.get("water_requirement") or "").strip(),
                        "growing_duration": int(duration_raw),
                        "expected_selling_price_per_quintal": price,
                        "ph_min": parse_decimal(row.get("ph_min")),
                        "ph_max": parse_decimal(row.get("ph_max")),
                        "ph_status": (row.get("ph_status") or "unavailable").strip(),
                        "ph_source": (row.get("ph_source") or "").strip(),
                    },
                )
                imported_count += 1

        self.stdout.write(
            self.style.SUCCESS(f"Imported/updated {imported_count} crops. Total in DB: {Crop.objects.count()}")
        )
