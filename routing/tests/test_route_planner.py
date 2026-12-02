import pytest

from routing.models import FuelStation
from routing.services.geometry import RouteProjection
from routing.services.osrm import OsrmRoute
from routing.services.route_planner import plan_trip


@pytest.mark.django_db
def test_expands_corridor_when_five_miles_has_no_usable_stops(monkeypatch):
    FuelStation.objects.create(
        opis_id=1,
        name="Slightly Off Route",
        address="x",
        city="y",
        state="KS",
        price_per_gallon="2.500",
        lat=39.5,
        lng=-100.0,
    )

    monkeypatch.setattr(
        "routing.services.route_planner.fetch_route",
        lambda *a, **k: OsrmRoute(
            distance_miles=600.0,
            geometry={
                "type": "LineString",
                "coordinates": [[-104.99, 39.74], [-100.0, 39.5], [-94.58, 39.1]],
            },
        ),
    )
    # 8 miles off the road — skipped at 5mi corridor, included at 10mi
    monkeypatch.setattr(
        "routing.services.route_planner.project_point_to_route",
        lambda lat, lng, coords: RouteProjection(
            distance_along_route_miles=300.0,
            distance_from_route_miles=8.0,
        ),
    )

    result = plan_trip(
        start={"lat": 39.74, "lng": -104.99},
        finish={"lat": 39.1, "lng": -94.58},
        starting_miles_to_travel=500,
    )
    assert result["corridor_miles"] == 10.0
    assert len(result["fuel_stops"]) >= 1
    assert result["total_distance_miles"] == pytest.approx(600.0)


@pytest.mark.django_db
def test_still_unreachable_when_no_stations_exist(monkeypatch):
    monkeypatch.setattr(
        "routing.services.route_planner.fetch_route",
        lambda *a, **k: OsrmRoute(
            distance_miles=600.0,
            geometry={
                "type": "LineString",
                "coordinates": [[-104.99, 39.74], [-94.58, 39.1]],
            },
        ),
    )

    with pytest.raises(ValueError, match="unreachable"):
        plan_trip(
            start={"lat": 39.74, "lng": -104.99},
            finish={"lat": 39.1, "lng": -94.58},
            starting_miles_to_travel=500,
        )
