from __future__ import annotations

from decimal import Decimal

from routing.constants import CORRIDOR_MILES, MAX_RANGE_MILES, MPG
from routing.models import FuelStation
from routing.services.fuel_planner import StationAlongRoute, plan_fuel
from routing.services.geocoding import lookup_place
from routing.services.geometry import points_bbox, project_point_to_route
from routing.services.osrm import fetch_route


class RoutePlanningError(Exception):
    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.status_code = status_code


def _resolve_location(loc: dict) -> tuple[float, float]:
    if "query" in loc and loc["query"]:
        return lookup_place(loc["query"])
    return float(loc["lat"]), float(loc["lng"])


def plan_trip(
    *,
    start: dict,
    finish: dict,
    starting_miles_to_travel: float = MAX_RANGE_MILES,
) -> dict:
    start_lat, start_lng = _resolve_location(start)
    end_lat, end_lng = _resolve_location(finish)

    route = fetch_route(start_lat, start_lng, end_lat, end_lng)
    geometry = route.geometry
    coords = geometry.get("coordinates") or []
    if len(coords) < 2:
        raise RoutePlanningError("route geometry too short", status_code=502)

    min_lat, max_lat, min_lng, max_lng = points_bbox(coords, CORRIDOR_MILES)
    candidates = FuelStation.objects.filter(
        lat__gte=min_lat,
        lat__lte=max_lat,
        lng__gte=min_lng,
        lng__lte=max_lng,
    )

    along_stations: list[StationAlongRoute] = []
    for station in candidates:
        proj = project_point_to_route(station.lat, station.lng, coords)
        if proj.distance_from_route_miles > CORRIDOR_MILES:
            continue
        along_stations.append(
            StationAlongRoute(
                id=station.pk,
                name=station.name,
                price=float(station.price_per_gallon),
                distance_miles=proj.distance_along_route_miles,
                address=station.address,
                city=station.city,
                state=station.state,
                lat=station.lat,
                lng=station.lng,
            )
        )

    fuel_plan = plan_fuel(
        destination_miles=route.distance_miles,
        starting_miles_to_travel=starting_miles_to_travel,
        stations=along_stations,
    )

    fuel_stops = []
    for stop in fuel_plan.stops:
        s = stop.station
        fuel_stops.append(
            {
                "name": s.name,
                "address": s.address,
                "city": s.city,
                "state": s.state,
                "price_per_gallon": float(
                    Decimal(str(s.price)).quantize(Decimal("0.001"))
                ),
                "gallons": round(stop.gallons, 4),
                "cost": round(stop.cost, 2),
                "distance_along_route_miles": round(s.distance_miles, 2),
                "location": {"lat": s.lat, "lng": s.lng},
            }
        )

    total_gallons = route.distance_miles / MPG
    return {
        "total_distance_miles": round(route.distance_miles, 2),
        "total_gallons": round(total_gallons, 4),
        "total_gallons_bought": round(fuel_plan.total_gallons_bought, 4),
        "total_fuel_cost": round(fuel_plan.total_fuel_cost, 2),
        "route": {
            "type": "Feature",
            "geometry": geometry,
            "properties": {},
        },
        "fuel_stops": fuel_stops,
    }
