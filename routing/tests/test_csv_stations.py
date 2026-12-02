from pathlib import Path

from routing.services.csv_stations import parse_and_dedupe_stations

FIXTURE = Path(__file__).parent / "fixtures" / "sample_stations.csv"


def test_parse_and_dedupe_keeps_lowest_price():
    rows = parse_and_dedupe_stations(FIXTURE.read_text(encoding="utf-8"))
    by_id = {r.opis_id: r for r in rows}
    assert set(by_id) == {1, 2}
    assert float(by_id[1].price_per_gallon) == 3.1
