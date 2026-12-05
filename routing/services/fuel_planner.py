from __future__ import annotations

import heapq
from dataclasses import dataclass, field

from routing.constants import MAX_RANGE_MILES, MILES_PER_GALLON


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


def _fuel_key(miles: float) -> int:
    return max(0, int(round(miles)))


def plan_fuel(
    destination_miles,
    starting_miles_to_travel,
    stations,
    max_range_miles=MAX_RANGE_MILES,
    miles_per_gallon=MILES_PER_GALLON,
):
    """Minimum-cost fuel planner (shortest path over station + fuel state).

    ``starting_miles_to_travel`` is the vehicle's initial fuel expressed in
    miles of range. Buys any amount at stations to minimize total dollars
    while never exceeding ``max_range_miles`` in the tank.
    """
    route = sorted(
        (s for s in stations if 0 <= s.distance_miles <= destination_miles),
        key=lambda s: s.distance_miles,
    )

    start_fuel = min(float(starting_miles_to_travel), max_range_miles)

    # Check the gap from home to the first station, then each station to the
    # next, then the last station to the finish. Home→first station uses only
    # starting gas; every gap after that can use a full tank (refill at the
    # station you just reached). Too-long gap ⇒ trip impossible.
    prev = 0.0
    for idx, d in enumerate([s.distance_miles for s in route] + [destination_miles]):
        gap = d - prev
        limit = start_fuel if idx == 0 else max_range_miles
        if gap > limit:
            raise ValueError(
                f"unreachable: gap of {gap:.1f} miles between mile {prev:.1f} "
                f"and mile {d:.1f} exceeds range of {limit:.1f} miles"
            )
        prev = d

    if start_fuel >= destination_miles:
        return FuelPlanResult()

    return _min_cost_plan(
        route=route,
        destination_miles=float(destination_miles),
        start_fuel=start_fuel,
        max_range_miles=float(max_range_miles),
        miles_per_gallon=float(miles_per_gallon),
    )


def _min_cost_plan(
    *,
    route: list[StationAlongRoute],
    destination_miles: float,
    start_fuel: float,
    max_range_miles: float,
    miles_per_gallon: float,
) -> FuelPlanResult:
    """Dijkstra: state = (station_index, fuel_miles on arrival)."""
    n = len(route)
    max_f = _fuel_key(max_range_miles)
    start_f = min(max_f, _fuel_key(start_fuel))

    # best[(i, f)] = min dollars spent to ARRIVE at station i with fuel f
    best: dict[tuple[int, int], float] = {}
    # parent[(i, f)] = (prev_i|None, prev_f, buy_miles_at_prev)
    # prev_i None means we drove from home (no purchase).
    parent: dict[tuple[int, int], tuple[int | None, int, float]] = {}

    dest_best = float("inf")
    dest_parent: tuple[int, int, float] | None = None  # (i, f_on_arrive, buy_at_i)

    pq: list[tuple[float, int, int]] = []  # (cost, i, fuel_key)

    for i, station in enumerate(route):
        dist = station.distance_miles
        if dist > start_fuel:
            continue
        f = min(max_f, _fuel_key(start_fuel - dist))
        key = (i, f)
        if best.get(key, float("inf")) > 0.0:
            best[key] = 0.0
            parent[key] = (None, start_f, 0.0)
            heapq.heappush(pq, (0.0, i, f))

    while pq:
        cost, i, fuel = heapq.heappop(pq)
        if cost > best.get((i, fuel), float("inf")):
            continue

        station = route[i]
        pos = station.distance_miles
        price = station.price

        # Leave-fuel options: full tank, or exactly enough to reach a later
        # station / the finish (arrive empty there). Enough for optimality.
        leave_options = {max_f}
        rem_to_dest = destination_miles - pos
        if 0 < rem_to_dest <= max_range_miles:
            leave_options.add(min(max_f, _fuel_key(rem_to_dest)))
        for j in range(i + 1, n):
            dist = route[j].distance_miles - pos
            if dist > max_range_miles:
                break
            if dist > 0:
                leave_options.add(min(max_f, _fuel_key(dist)))

        for leave in leave_options:
            if leave < fuel:
                continue
            buy = float(leave - fuel)
            new_cost = cost + (buy / miles_per_gallon) * price

            if rem_to_dest <= leave and new_cost < dest_best:
                dest_best = new_cost
                dest_parent = (i, fuel, buy)

            for j in range(i + 1, n):
                dist = route[j].distance_miles - pos
                if dist > leave:
                    break
                if dist > max_range_miles:
                    break
                arrive_f = min(max_f, _fuel_key(leave - dist))
                key = (j, arrive_f)
                if new_cost < best.get(key, float("inf")):
                    best[key] = new_cost
                    parent[key] = (i, fuel, buy)
                    heapq.heappush(pq, (new_cost, j, arrive_f))

    if dest_parent is None:
        raise ValueError("unreachable: no fuel plan found")

    # Reconstruct purchases from destination back to start.
    purchases: list[FuelStopPlan] = []
    i, fuel, buy = dest_parent
    while True:
        if buy > 0:
            s = route[i]
            gallons = buy / miles_per_gallon
            purchases.append(
                FuelStopPlan(station=s, gallons=gallons, cost=gallons * s.price)
            )
        prev = parent.get((i, fuel))
        if prev is None:
            break
        prev_i, prev_f, buy = prev
        if prev_i is None:
            break
        i, fuel = prev_i, prev_f

    purchases.reverse()
    total_gallons = sum(p.gallons for p in purchases)
    total_cost = sum(p.cost for p in purchases)
    return FuelPlanResult(
        stops=purchases,
        total_gallons_bought=total_gallons,
        total_fuel_cost=total_cost,
    )
