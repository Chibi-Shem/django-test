import httpx
import pytest

from routing.models import GeocodeCache
from routing.services import geocoding
from routing.services.geocoding import geocode_address, make_cache_key


@pytest.mark.django_db
def test_geocode_address_uses_cache_without_http():
    key = make_cache_key("I-80", "Cheyenne", "WY")
    GeocodeCache.objects.create(
        cache_key=key, lat=41.1, lng=-104.8, display_name="cached"
    )
    lat, lng = geocode_address("I-80", "Cheyenne", "WY", client=None)
    assert (lat, lng) == (41.1, -104.8)


@pytest.mark.django_db
def test_geocode_address_http_and_caches(monkeypatch):
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json=[{"lat": "40.0", "lon": "-105.0", "display_name": "Boulder"}],
        )

    client = httpx.Client(transport=httpx.MockTransport(handler))
    monkeypatch.setattr(geocoding, "_respect_rate_limit", lambda: None)
    lat, lng = geocode_address("Main", "Boulder", "CO", client=client)
    assert (lat, lng) == (40.0, -105.0)
    assert GeocodeCache.objects.filter(
        cache_key=make_cache_key("Main", "Boulder", "CO")
    ).exists()
