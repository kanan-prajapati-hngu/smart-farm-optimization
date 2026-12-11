import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("farm", "0003_rename_expected_price_per_quintal_crop_expected_selling_price_per_quintal_and_more"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AddField(
            model_name="farmer",
            name="user",
            field=models.OneToOneField(
                blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL,
                related_name="farmer_profile", to=settings.AUTH_USER_MODEL,
            ),
        ),
        migrations.AlterField(
            model_name="farmer",
            name="phone_number",
            field=models.CharField(blank=True, db_index=True, max_length=15),
        ),
        migrations.AddField(
            model_name="cropanalysis",
            name="water_mm_per_acre",
            field=models.DecimalField(decimal_places=2, default=0, max_digits=8),
        ),
        migrations.AddField(
            model_name="cropanalysis",
            name="suitability_status",
            field=models.CharField(default="Not evaluated", max_length=30),
        ),
        migrations.AddField(
            model_name="cropanalysis",
            name="suitability_score",
            field=models.PositiveSmallIntegerField(default=0),
        ),
        migrations.AddField(
            model_name="cropanalysis",
            name="suitability_reasons",
            field=models.JSONField(blank=True, default=list),
        ),
        migrations.AddConstraint(
            model_name="cropanalysis",
            constraint=models.UniqueConstraint(fields=("farm", "crop"), name="unique_crop_analysis_per_farm"),
        ),
    ]
