from django.shortcuts import render
from .models import Crop


def dashboard(request):
    return render(request, 'farm/dashboard.html')


def login(request):
    return render(request, 'farm/login.html')


def register(request):
    return render(request, 'farm/register.html')


def farm_input(request):
    return render(request, 'farm/farm-input.html')


def crop_list(request):
    crops = Crop.objects.all()
    return render(request, 'farm/crop_list.html', {'crops': crops})


def crops(request):
    return render(request, 'farm/crops.html')


def recommendation(request):
    return render(request, 'farm/recommendation.html')
