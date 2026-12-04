import pytest

from routing.models import FuelStation
from routing.services.osrm import OsrmRoute
from routing.services.route_planner import plan_trip

# ~8 miles north of route vertex (-100.0, 39.5); 1 deg lat ≈ 69 mi
_OFF_ROUTE_LAT = 39.5 + (8.0 / 69.0)
_ON_ROUTE_LAT = 39.5


@pytest.mark.django_db
def test_expands_corridor_when_five_miles_has_no_usable_stops(monkeypatch):
    FuelStation.objects.create(
        opis_id=1,
        name="Slightly Off Route",
        address="x",
        city="y",
        state="KS",
        price_per_gallon="2.500",
        lat=_OFF_ROUTE_LAT,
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

    result = plan_trip(
        start={"lat": 39.74, "lng": -104.99},
        finish={"lat": 39.1, "lng": -94.58},
        starting_miles_to_travel=500,
    )
    assert result["corridor_miles"] == 10.0
    assert len(result["fuel_stops"]) >= 1
    assert result["total_distance_miles"] == pytest.approx(600.0)


@pytest.mark.django_db
def test_uses_station_inside_five_mile_corridor(monkeypatch):
    FuelStation.objects.create(
        opis_id=2,
        name="On Corridor",
        address="x",
        city="y",
        state="KS",
        price_per_gallon="2.500",
        lat=_ON_ROUTE_LAT,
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

    result = plan_trip(
        start={"lat": 39.74, "lng": -104.99},
        finish={"lat": 39.1, "lng": -94.58},
        starting_miles_to_travel=500,
    )
    assert result["corridor_miles"] == 5.0
    assert len(result["fuel_stops"]) >= 1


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
