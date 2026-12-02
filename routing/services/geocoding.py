from __future__ import annotations

import time

import httpx
from django.conf import settings

from routing.models import GeocodeCache

_last_request_at = 0.0


class GeocodeError(Exception):
    pass


def make_cache_key(address: str, city: str, state: str) -> str:
    return "|".join(
        part.strip().upper() for part in (address, city, state)
    )


def make_place_cache_key(query: str) -> str:
    return f"PLACE|{query.strip().upper()}"


def _respect_rate_limit() -> None:
    global _last_request_at
    interval = float(settings.GEOCODE_MIN_INTERVAL_SECONDS)
    now = time.monotonic()
    wait = interval - (now - _last_request_at)
    if wait > 0:
        time.sleep(wait)
    _last_request_at = time.monotonic()


def _search(
    query: str,
    *,
    client: httpx.Client | None,
) -> tuple[float, float, str]:
    base = settings.NOMINATIM_BASE_URL.rstrip("/")
    url = f"{base}/search"
    params = {
        "q": query,
        "format": "json",
        "limit": 1,
        "countrycodes": "us",
    }
    owns = client is None
    client = client or httpx.Client(
        timeout=30.0,
        headers={"User-Agent": settings.HTTP_USER_AGENT},
    )
    try:
        _respect_rate_limit()
        resp = client.get(url, params=params)
        resp.raise_for_status()
        data = resp.json()
    except httpx.HTTPError as exc:
        raise GeocodeError(str(exc)) from exc
    finally:
        if owns:
            client.close()

    if not data:
        raise GeocodeError(f"place not found: {query}")
    hit = data[0]
    return float(hit["lat"]), float(hit["lon"]), hit.get("display_name", "")


def geocode_address(
    address: str,
    city: str,
    state: str,
    *,
    client: httpx.Client | None = None,
) -> tuple[float, float]:
    key = make_cache_key(address, city, state)
    cached = GeocodeCache.objects.filter(cache_key=key).first()
    if cached:
        return cached.lat, cached.lng

    query = f"{address}, {city}, {state}, USA"
    lat, lng, display = _search(query, client=client)
    GeocodeCache.objects.update_or_create(
        cache_key=key,
        defaults={"lat": lat, "lng": lng, "display_name": display},
    )
    return lat, lng


def lookup_place(
    query: str,
    *,
    client: httpx.Client | None = None,
) -> tuple[float, float]:
    key = make_place_cache_key(query)
    cached = GeocodeCache.objects.filter(cache_key=key).first()
    if cached:
        return cached.lat, cached.lng

    lat, lng, display = _search(query, client=client)
    GeocodeCache.objects.update_or_create(
        cache_key=key,
        defaults={"lat": lat, "lng": lng, "display_name": display},
    )
    return lat, lng
