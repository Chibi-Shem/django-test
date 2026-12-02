import pytest
from django.test import Client


@pytest.mark.django_db
def test_csrf_endpoint_sets_cookie():
    client = Client(enforce_csrf_checks=True)
    resp = client.get("/api/csrf/")
    assert resp.status_code == 200
    assert resp.json() == {"detail": "ok"}
    assert "csrftoken" in resp.cookies
