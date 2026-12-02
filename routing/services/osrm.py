from __future__ import annotations

from dataclasses import dataclass

import httpx
from django.conf import settings

from routing.constants import METERS_PER_MILE


class OsrmError(Exception):
    pass


@dataclass(frozen=True)
class OsrmRoute:
    distance_miles: float
    geometry: dict


def fetch_route(
    start_lat: float,
    start_lng: float,
    end_lat: float,
    end_lng: float,
    *,
    client: httpx.Client | None = None,
) -> OsrmRoute:
    base = settings.OSRM_BASE_URL.rstrip("/")
    url = f"{base}/route/v1/driving/{start_lng},{start_lat};{end_lng},{end_lat}"
    params = {"overview": "full", "geometries": "geojson"}
    owns = client is None
    client = client or httpx.Client(
        timeout=30.0,
        headers={"User-Agent": settings.HTTP_USER_AGENT},
    )
    try:
        resp = client.get(url, params=params)
        resp.raise_for_status()
        data = resp.json()
    except httpx.HTTPError as exc:
        raise OsrmError(str(exc)) from exc
    finally:
        if owns:
            client.close()

    if data.get("code") != "Ok" or not data.get("routes"):
        raise OsrmError(f"OSRM failed: {data.get('code')}")
    route = data["routes"][0]
    return OsrmRoute(
        distance_miles=float(route["distance"]) / METERS_PER_MILE,
        geometry=route["geometry"],
    )
