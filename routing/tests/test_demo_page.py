import pytest
from django.test import Client


@pytest.mark.django_db
def test_demo_page_renders():
    client = Client()
    resp = client.get("/")
    assert resp.status_code == 200
    assert b"Fuel Route Demo" in resp.content
