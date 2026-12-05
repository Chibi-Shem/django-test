from __future__ import annotations

from decimal import Decimal

from django.contrib.gis.geos import LineString
from django.contrib.gis.measure import Distance

from routing.constants import (
    CORRIDOR_MILES,
    CORRIDOR_STEP_MILES,
    MAX_CORRIDOR_MILES,
    MAX_RANGE_MILES,
    MILES_PER_GALLON,
)
from routing.models import FuelStation
from routing.services.fuel_planner import StationAlongRoute, plan_fuel
from routing.services.geocoding import lookup_place
from routing.services.geometry import project_point_to_route
from routing.services.osrm import fetch_route


class RoutePlanningError(Exception):
    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.status_code = status_code


def _resolve_location(loc: dict) -> tuple[float, float]:
    if "query" in loc and loc["query"]:
        return lookup_place(loc["query"])
    return float(loc["lat"]), float(loc["lng"])


def _stations_along_route(coords: list, corridor_miles: float) -> list[StationAlongRoute]:
    # OSRM GeoJSON coordinates are [lng, lat]; LineString expects the same order.
    route_line = LineString(coords, srid=4326)
    candidates = FuelStation.objects.filter(
        location__dwithin=(route_line, Distance(mi=corridor_miles)),
    )

    along: list[StationAlongRoute] = []
    for station in candidates:
        proj = project_point_to_route(station.lat, station.lng, coords)
        along.append(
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
    return along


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

    corridor = CORRIDOR_MILES
    fuel_plan = None
    candidate_stations: list[StationAlongRoute] = []
    last_error: Exception | None = None

    while corridor <= MAX_CORRIDOR_MILES + 1e-9:
        candidate_stations = _stations_along_route(coords, corridor)
        try:
            fuel_plan = plan_fuel(
                destination_miles=route.distance_miles,
                starting_miles_to_travel=starting_miles_to_travel,
                stations=candidate_stations,
            )
            break
        except ValueError as exc:
            if "unreachable" not in str(exc).lower():
                raise
            last_error = exc
            corridor += CORRIDOR_STEP_MILES

    if fuel_plan is None:
        raise last_error or ValueError(
            "unreachable: no fuel plan found within expanded corridor"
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

    total_gallons = route.distance_miles / MILES_PER_GALLON
    return {
        "total_distance_miles": round(route.distance_miles, 2),
        "total_gallons": round(total_gallons, 4),
        "total_gallons_bought": round(fuel_plan.total_gallons_bought, 4),
        "total_fuel_cost": round(fuel_plan.total_fuel_cost, 2),
        "corridor_miles": corridor,
        "route": {
            "type": "Feature",
            "geometry": geometry,
            "properties": {},
        },
        "fuel_stops": fuel_stops,
    }
