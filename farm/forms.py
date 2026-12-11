
from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.db import IntegrityError, transaction

from .models import Farmer, FarmDetails

User = get_user_model()


class RegistrationForm(forms.Form):

    full_name = forms.CharField(
        max_length=100,
        strip=True,
        label="Full name"
    )

    email = forms.EmailField(
    max_length=254,
    label="Email address"
)

    password = forms.CharField(
        widget=forms.PasswordInput,
        label="Password"
    )

    confirm_password = forms.CharField(
        widget=forms.PasswordInput,
        label="Confirm password"
    )

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()

        if User.objects.filter(username__iexact=email).exists():
            raise forms.ValidationError(
                "This email is already registered. Please login."
            )

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "This email is already registered. Please login."
            )

        return email

    def clean(self):
        cleaned = super().clean()

        password = cleaned.get("password")
        confirm = cleaned.get("confirm_password")

        if password and confirm and password != confirm:
            self.add_error(
                "confirm_password",
                "Passwords do not match."
            )

        if password:
            try:
                validate_password(password)
            except forms.ValidationError as error:
                self.add_error("password", error)

        return cleaned

    def save(self):
        full_name = self.cleaned_data["full_name"]
        email = self.cleaned_data["email"].strip().lower()

        parts = full_name.split(maxsplit=1)

        try:
            with transaction.atomic():

                user = User.objects.create_user(
                    username=email,
                    email=email,
                    password=self.cleaned_data["password"],
                    first_name=parts[0],
                    last_name=parts[1] if len(parts) > 1 else ""
                )

                Farmer.objects.create(
                    user=user,
                    name=full_name,
                    email=email
                )

            return user

        except IntegrityError:
            raise forms.ValidationError(
                "This email is already registered. Please login."
            )


class LoginForm(forms.Form):

    email = forms.EmailField(
    max_length=254,
    label="Email address"
)

    password = forms.CharField(
        widget=forms.PasswordInput,
        label="Password"
    )


class FarmInputForm(forms.Form):

    SEASONS = [
        ("Kharif", "Kharif"),
        ("Rabi", "Rabi"),
        ("Summer", "Zaid (Summer)")
    ]

    SOILS = [
        (x, x) for x in (
            "Sandy",
            "Sandy loam",
            "Loam",
            "Clay loam",
            "Clay",
            "Medium black",
            "Black"
        )
    ]

    WATER = [
        (x, x) for x in (
            "Rainfed",
            "Limited irrigation",
            "Assured irrigation"
        )
    ]

    location = forms.CharField(max_length=80)

    farm_area = forms.DecimalField(
        min_value=0.01,
        max_value=5000,
        max_digits=10,
        decimal_places=2
    )

    season = forms.ChoiceField(choices=SEASONS)

    water_availability = forms.ChoiceField(choices=WATER)

    budget = forms.DecimalField(
        min_value=1,
        max_value=100000000,
        max_digits=12,
        decimal_places=2
    )

    soil_type = forms.ChoiceField(choices=SOILS)

    soil_ph = forms.DecimalField(
        min_value=3.5,
        max_value=10,
        max_digits=4,
        decimal_places=2
    )

    nitrogen = forms.DecimalField(
        min_value=0,
        max_value=1000,
        max_digits=10,
        decimal_places=2
    )

    phosphorus = forms.DecimalField(
        min_value=0,
        max_value=500,
        max_digits=10,
        decimal_places=2
    )

    potassium = forms.DecimalField(
        min_value=0,
        max_value=1000,
        max_digits=10,
        decimal_places=2
    )

    def clean_location(self):
        value = self.cleaned_data["location"].strip()

        if len(value) < 2:
            raise forms.ValidationError(
                "Enter at least 2 characters for location."
            )

        return value

    def save(self, farmer, instance=None):

        from .services import WATER_CAPACITY_MM

        data = self.cleaned_data

        farm = instance or FarmDetails(farmer=farmer)

        farm.farmer = farmer
        farm.location = data["location"]
        farm.land_area = data["farm_area"]
        farm.season = data["season"]

        farm.water_availability = data["water_availability"]

        farm.available_water = WATER_CAPACITY_MM[
            data["water_availability"]
        ]

        farm.available_budget = data["budget"]

        farm.soil_type = data["soil_type"]
        farm.soil_ph = data["soil_ph"]

        farm.nitrogen = data["nitrogen"]
        farm.phosphorus = data["phosphorus"]
        farm.potassium = data["potassium"]

        farm.save()

        return farm
