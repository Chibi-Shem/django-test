from django.urls import path

from routing.views import CsrfCookieView, FuelStationImportView, RoutePlanView

urlpatterns = [
    path("csrf/", CsrfCookieView.as_view()),
    path("fuel-stations/import/", FuelStationImportView.as_view()),
    path("route/", RoutePlanView.as_view()),
]
