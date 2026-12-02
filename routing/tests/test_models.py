import pytest
from django.db import IntegrityError
from routing.models import FuelStation, GeocodeCache


@pytest.mark.django_db
def test_fuel_station_requires_coordinates_fields():
    s = FuelStation.objects.create(
        opis_id=1,
        name="Test Stop",
        address="I-80 EXIT 1",
        city="Cheyenne",
        state="WY",
        price_per_gallon="3.199",
        lat=41.1,
        lng=-104.8,
    )
    assert s.pk is not None
    assert float(s.price_per_gallon) == pytest.approx(3.199)


@pytest.mark.django_db
def test_geocode_cache_unique_key():
    GeocodeCache.objects.create(
        cache_key="I-80 EXIT 1|CHEYENNE|WY",
        lat=41.1,
        lng=-104.8,
        display_name="Cheyenne",
    )
    with pytest.raises(IntegrityError):
        GeocodeCache.objects.create(
            cache_key="I-80 EXIT 1|CHEYENNE|WY",
            lat=0.0,
            lng=0.0,
            display_name="dup",
        )
