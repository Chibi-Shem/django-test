from pathlib import Path

import pytest

from routing.models import FuelStation
from routing.services.import_stations import import_stations_csv

FIXTURE = Path(__file__).parent / "fixtures" / "sample_stations.csv"


@pytest.mark.django_db
def test_import_replaces_all_stations(monkeypatch):
    FuelStation.objects.create(
        opis_id=99,
        name="Old",
        address="x",
        city="y",
        state="CO",
        price_per_gallon="9.999",
        lat=1.0,
        lng=2.0,
    )

    def fake_geocode(address, city, state, client=None):
        return (39.0 + (hash(address) % 10) / 100.0, -104.0)

    monkeypatch.setattr(
        "routing.services.import_stations.geocode_address",
        fake_geocode,
    )
    csv_text = FIXTURE.read_text(encoding="utf-8")
    summary = import_stations_csv(csv_text)
    assert summary["replaced"] is True
    assert FuelStation.objects.filter(opis_id=99).count() == 0
    assert FuelStation.objects.count() == summary["stations_upserted"] == 2

    summary2 = import_stations_csv(csv_text)
    assert FuelStation.objects.count() == 2
    assert summary2["previous_count_deleted"] == 2
