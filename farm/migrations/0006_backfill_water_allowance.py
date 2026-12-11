from decimal import Decimal
from django.db import migrations


def backfill_water_allowance(apps, schema_editor):
    FarmDetails = apps.get_model("farm", "FarmDetails")
    mapping = {
        "Rainfed": Decimal("650"),
        "Limited irrigation": Decimal("1000"),
        "Assured irrigation": Decimal("1500"),
    }
    for label, value in mapping.items():
        FarmDetails.objects.filter(water_availability=label, available_water=0).update(available_water=value)


class Migration(migrations.Migration):
    dependencies = [("farm", "0005_alter_cropanalysis_options_and_more")]
    operations = [migrations.RunPython(backfill_water_allowance, migrations.RunPython.noop)]
