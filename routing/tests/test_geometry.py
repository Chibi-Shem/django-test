import pytest

from routing.services.geometry import (
    haversine_miles,
    points_bbox,
    project_point_to_route,
)


def test_haversine_known_short_distance():
    d = haversine_miles(0.0, 0.0, 0.0, 1.0)
    assert d == pytest.approx(69.1, rel=0.02)


def test_point_on_segment_is_within_corridor():
    # project_point_to_route(lat, lng, ...); GeoJSON line coords are [lng, lat]
    line = [[0.0, 0.0], [1.0, 0.0]]
    proj = project_point_to_route(0.0, 0.5, line)
    assert proj.distance_from_route_miles == pytest.approx(0.0, abs=0.2)
    assert proj.distance_along_route_miles == pytest.approx(
        haversine_miles(0, 0, 0, 0.5), rel=0.05
    )


def test_point_far_from_route():
    line = [[0.0, 0.0], [1.0, 0.0]]
    proj = project_point_to_route(1.0, 0.5, line)  # ~69 miles north of mid-segment
    assert proj.distance_from_route_miles > 5.0


def test_points_bbox_pads_route():
    line = [[-1.0, 0.0], [1.0, 0.0]]
    min_lat, max_lat, min_lng, max_lng = points_bbox(line, pad_miles=5.0)
    assert min_lat < 0.0 < max_lat
    assert min_lng < -1.0
    assert max_lng > 1.0
