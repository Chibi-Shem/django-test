from dataclasses import dataclass, field

from routing.constants import MAX_RANGE_MILES, MPG

_EPS = 1e-9


@dataclass
class StationAlongRoute:
    id: int
    name: str
    price: float
    distance_miles: float
    address: str = ""
    city: str = ""
    state: str = ""
    lat: float = 0.0
    lng: float = 0.0


@dataclass
class FuelStopPlan:
    station: StationAlongRoute
    gallons: float
    cost: float


@dataclass
class FuelPlanResult:
    stops: list = field(default_factory=list)
    total_gallons_bought: float = 0.0
    total_fuel_cost: float = 0.0


def plan_fuel(
    destination_miles,
    starting_miles_to_travel,
    stations,
    max_range_miles=MAX_RANGE_MILES,
    mpg=MPG,
):
    """Cost-smart greedy fuel planner.

    ``starting_miles_to_travel`` is the vehicle's initial fuel expressed in
    miles of range. At each station we buy only enough to reach the next
    strictly cheaper station within range; if none exists we fill up as far as
    needed to finish the trip (capped by max range).
    """
    route = sorted(
        (s for s in stations if 0 <= s.distance_miles <= destination_miles),
        key=lambda s: s.distance_miles,
    )

    fuel = min(float(starting_miles_to_travel), max_range_miles)

    # Pre-check: every consecutive gap must be drivable.
    prev = 0.0
    for idx, d in enumerate([s.distance_miles for s in route] + [destination_miles]):
        gap = d - prev
        limit = fuel if idx == 0 else max_range_miles
        if gap > limit + _EPS:
            raise ValueError(
                f"unreachable: gap of {gap:.1f} miles between mile {prev:.1f} "
                f"and mile {d:.1f} exceeds range of {limit:.1f} miles"
            )
        prev = d

    stops = []
    total_gallons = 0.0
    total_cost = 0.0
    pos = 0.0

    for i, station in enumerate(route):
        fuel -= station.distance_miles - pos
        pos = station.distance_miles

        remaining = destination_miles - pos
        next_cheaper = None
        for later in route[i + 1:]:
            if later.distance_miles - pos > max_range_miles + _EPS:
                break
            if later.price < station.price:
                next_cheaper = later
                break

        if next_cheaper is not None:
            target = next_cheaper.distance_miles - pos
        else:
            target = min(max_range_miles, remaining)

        deficit = target - fuel
        if deficit > _EPS:
            gallons = deficit / mpg
            cost = gallons * station.price
            stops.append(FuelStopPlan(station=station, gallons=gallons, cost=cost))
            total_gallons += gallons
            total_cost += cost
            fuel += deficit

    return FuelPlanResult(
        stops=stops,
        total_gallons_bought=total_gallons,
        total_fuel_cost=total_cost,
    )
