from django.urls import path

from routing.views import FuelStationImportView, RoutePlanView

urlpatterns = [
    path("fuel-stations/import/", FuelStationImportView.as_view()),
    path("route/", RoutePlanView.as_view()),
]
