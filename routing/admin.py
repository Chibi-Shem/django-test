from django.contrib import admin

from routing.models import FuelStation, GeocodeCache


@admin.register(FuelStation)
class FuelStationAdmin(admin.ModelAdmin):
    list_display = ("name", "opis_id", "city", "state", "price_per_gallon", "lat", "lng")
    list_filter = ("state",)
    search_fields = ("name", "city", "address", "opis_id")


@admin.register(GeocodeCache)
class GeocodeCacheAdmin(admin.ModelAdmin):
    list_display = ("cache_key", "lat", "lng", "updated_at")
    search_fields = ("cache_key", "display_name")
