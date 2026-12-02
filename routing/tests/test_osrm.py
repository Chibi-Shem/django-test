import httpx
import pytest

from routing.services.osrm import OsrmError, fetch_route


def test_fetch_route_parses_distance_and_geometry():
    payload = {
        "code": "Ok",
        "routes": [
            {
                "distance": 1609.344,
                "geometry": {
                    "type": "LineString",
                    "coordinates": [[-104.99, 39.74], [-94.58, 39.10]],
                },
            }
        ],
    }

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=payload)

    client = httpx.Client(transport=httpx.MockTransport(handler))
    result = fetch_route(39.74, -104.99, 39.10, -94.58, client=client)
    assert result.distance_miles == pytest.approx(1.0)
    assert result.geometry["type"] == "LineString"
    assert len(result.geometry["coordinates"]) == 2


def test_fetch_route_raises_on_non_ok():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"code": "NoRoute", "routes": []})

    client = httpx.Client(transport=httpx.MockTransport(handler))
    with pytest.raises(OsrmError):
        fetch_route(1, 2, 3, 4, client=client)
