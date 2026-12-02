from __future__ import annotations

import math
from dataclasses import dataclass

MILES_PER_DEG_LAT = 69.0


def haversine_miles(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    r = 3958.7613  # Earth radius in miles
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlmb = math.radians(lng2 - lng1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlmb / 2) ** 2
    return 2 * r * math.asin(min(1.0, math.sqrt(a)))


def points_bbox(
    coords_lng_lat: list[list[float]],
    pad_miles: float,
) -> tuple[float, float, float, float]:
    lats = [c[1] for c in coords_lng_lat]
    lngs = [c[0] for c in coords_lng_lat]
    mid_lat = (min(lats) + max(lats)) / 2.0
    pad_lat = pad_miles / MILES_PER_DEG_LAT
    cos_lat = max(0.01, abs(math.cos(math.radians(mid_lat))))
    pad_lng = pad_miles / (MILES_PER_DEG_LAT * cos_lat)
    return (
        min(lats) - pad_lat,
        max(lats) + pad_lat,
        min(lngs) - pad_lng,
        max(lngs) + pad_lng,
    )


@dataclass(frozen=True)
class RouteProjection:
    distance_along_route_miles: float
    distance_from_route_miles: float


def _to_xy_miles(lat: float, lng: float, origin_lat: float, origin_lng: float) -> tuple[float, float]:
    cos_lat = math.cos(math.radians(origin_lat))
    x = (lng - origin_lng) * MILES_PER_DEG_LAT * cos_lat
    y = (lat - origin_lat) * MILES_PER_DEG_LAT
    return x, y


def project_point_to_route(
    lat: float,
    lng: float,
    line_coords_lng_lat: list[list[float]],
) -> RouteProjection:
    if len(line_coords_lng_lat) < 2:
        raise ValueError("route needs at least two coordinates")

    best_dist = float("inf")
    best_along = 0.0
    traveled = 0.0

    for i in range(len(line_coords_lng_lat) - 1):
        lng1, lat1 = line_coords_lng_lat[i]
        lng2, lat2 = line_coords_lng_lat[i + 1]
        seg_len = haversine_miles(lat1, lng1, lat2, lng2)

        ax, ay = 0.0, 0.0  # point A at origin of local frame
        bx, by = _to_xy_miles(lat2, lng2, lat1, lng1)
        px, py = _to_xy_miles(lat, lng, lat1, lng1)

        abx, aby = bx - ax, by - ay
        apx, apy = px - ax, py - ay
        ab_len2 = abx * abx + aby * aby
        if ab_len2 <= 1e-18:
            t = 0.0
            cx, cy = ax, ay
        else:
            t = max(0.0, min(1.0, (apx * abx + apy * aby) / ab_len2))
            cx, cy = ax + t * abx, ay + t * aby

        dist = math.hypot(px - cx, py - cy)
        along = traveled + t * seg_len
        if dist < best_dist:
            best_dist = dist
            best_along = along

        traveled += seg_len

    return RouteProjection(
        distance_along_route_miles=best_along,
        distance_from_route_miles=best_dist,
    )
