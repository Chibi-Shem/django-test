import pytest
from routing.services.fuel_planner import FuelStopPlan, StationAlongRoute, plan_fuel


def test_reaches_destination_without_buying_when_start_range_covers_trip():
    stations = [
        StationAlongRoute(id=1, name="A", price=3.0, distance_miles=100),
    ]
    result = plan_fuel(
        destination_miles=80,
        starting_miles_to_travel=500,
        stations=stations,
    )
    assert result.stops == []
    assert result.total_gallons_bought == 0
    assert result.total_fuel_cost == 0


def test_buys_only_enough_to_reach_cheaper_station():
    stations = [
        StationAlongRoute(id=1, name="Expensive", price=4.0, distance_miles=0),
        StationAlongRoute(id=2, name="Cheap", price=2.0, distance_miles=100),
    ]
    result = plan_fuel(
        destination_miles=150,
        starting_miles_to_travel=0,
        stations=stations,
        max_range_miles=500,
        mpg=10,
    )
    assert len(result.stops) == 2
    assert result.stops[0].gallons == pytest.approx(10.0)
    assert result.stops[0].cost == pytest.approx(40.0)
    assert result.stops[1].gallons == pytest.approx(5.0)
    assert result.stops[1].cost == pytest.approx(10.0)
    assert result.total_gallons_bought == pytest.approx(15.0)
    assert result.total_fuel_cost == pytest.approx(50.0)


def test_unreachable_gap_raises():
    stations = [
        StationAlongRoute(id=1, name="A", price=3.0, distance_miles=0),
    ]
    with pytest.raises(ValueError, match="unreachable"):
        plan_fuel(
            destination_miles=600,
            starting_miles_to_travel=0,
            stations=stations,
            max_range_miles=500,
            mpg=10,
        )
