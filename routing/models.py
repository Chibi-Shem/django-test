from django.contrib.gis.db import models as gis_models
from django.contrib.gis.geos import Point
from django.db import models


class FuelStation(models.Model):
    opis_id = models.PositiveIntegerField(db_index=True)
    name = models.CharField(max_length=255)
    address = models.CharField(max_length=255)
    city = models.CharField(max_length=128)
    state = models.CharField(max_length=2)
    price_per_gallon = models.DecimalField(max_digits=6, decimal_places=3)
    lat = models.FloatField()
    lng = models.FloatField()
    location = gis_models.PointField(geography=True, srid=4326, spatial_index=True, null=True)

    def __str__(self) -> str:
        return f"{self.name} ({self.state})"

    def sync_location_from_lat_lng(self) -> None:
        self.location = Point(float(self.lng), float(self.lat), srid=4326)

    def save(self, *args, **kwargs):
        self.sync_location_from_lat_lng()
        super().save(*args, **kwargs)


class GeocodeCache(models.Model):
    """Survives FuelStation full-replace so re-imports can reuse pins."""

    cache_key = models.CharField(max_length=512, unique=True)
    lat = models.FloatField()
    lng = models.FloatField()
    display_name = models.CharField(max_length=512, blank=True, default="")
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return self.cache_key
