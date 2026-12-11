
from django.urls import path
from . import views


urlpatterns = [
    path("", views.dashboard, name="dashboard"),

    path("login/", views.login_view, name="login"),

    path("register/", views.register, name="register"),

    path("logout/", views.logout_view, name="logout"),

    path("farm-input/", views.farm_input, name="farm_input"),

    path(
        "farm-input/update/",
        views.update_farm,
        name="update_farm"
    ),

    path("crops/", views.crop_list, name="crop_list"),

    path("crop-catalog/", views.crops, name="crops"),

    path(
        "recommendation/",
        views.recommendation,
        name="recommendation"
    ),
]
