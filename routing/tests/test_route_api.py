import pytest
from rest_framework.test import APIClient

from routing.models import FuelStation
from routing.services.geometry import RouteProjection
from routing.services.osrm import OsrmError, OsrmRoute


@pytest.mark.django_db
def test_route_api_happy_path(monkeypatch):
    FuelStation.objects.create(
        opis_id=1,
        name="Mid",
        address="x",
        city="y",
        state="KS",
        price_per_gallon="2.500",
        lat=39.5,
        lng=-100.0,
    )

    def fake_osrm(*args, **kwargs):
        return OsrmRoute(
            distance_miles=600.0,
            geometry={
                "type": "LineString",
                "coordinates": [[-104.99, 39.74], [-100.0, 39.5], [-94.58, 39.1]],
            },
        )

    monkeypatch.setattr("routing.services.route_planner.fetch_route", fake_osrm)
    monkeypatch.setattr(
        "routing.services.route_planner.project_point_to_route",
        lambda lat, lng, coords: RouteProjection(
            distance_along_route_miles=300.0,
            distance_from_route_miles=1.0,
        ),
    )

    client = APIClient()
    resp = client.post(
        "/api/route/",
        {
            "start": {"lat": 39.74, "lng": -104.99},
            "finish": {"lat": 39.1, "lng": -94.58},
            "starting_miles_to_travel": 500,
        },
        format="json",
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["route"]["geometry"]["type"] == "LineString"
    assert body["total_distance_miles"] == pytest.approx(600.0)
    assert body["total_gallons"] == pytest.approx(60.0)
    assert "total_gallons_bought" in body
    assert "total_fuel_cost" in body
    assert "fuel_stops" in body


@pytest.mark.django_db
def test_route_api_validation_error():
    client = APIClient()
    resp = client.post("/api/route/", {"start": {"lat": 1}}, format="json")
    assert resp.status_code == 400


@pytest.mark.django_db
def test_route_api_osrm_failure(monkeypatch):
    def boom(*args, **kwargs):
        raise OsrmError("down")

    monkeypatch.setattr("routing.services.route_planner.fetch_route", boom)
    client = APIClient()
    resp = client.post(
        "/api/route/",
        {
            "start": {"lat": 39.74, "lng": -104.99},
            "finish": {"lat": 39.1, "lng": -94.58},
        },
        format="json",
    )
    assert resp.status_code == 502
