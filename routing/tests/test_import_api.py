from pathlib import Path

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.test import APIClient

from routing.models import FuelStation

FIXTURE = Path(__file__).parent / "fixtures" / "sample_stations.csv"


@pytest.mark.django_db
def test_import_api_replace(monkeypatch):
    monkeypatch.setattr(
        "routing.services.import_stations.geocode_address",
        lambda *a, **k: (39.0, -104.0),
    )
    client = APIClient()
    content = FIXTURE.read_bytes()
    resp = client.post(
        "/api/fuel-stations/import/",
        {"file": SimpleUploadedFile("sample.csv", content, content_type="text/csv")},
        format="multipart",
    )
    assert resp.status_code in (200, 201)
    assert resp.json()["replaced"] is True
    assert FuelStation.objects.count() == 2


@pytest.mark.django_db
def test_import_api_missing_file():
    client = APIClient()
    resp = client.post("/api/fuel-stations/import/", {}, format="multipart")
    assert resp.status_code == 400
