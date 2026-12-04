from __future__ import annotations

from django.contrib.gis.geos import Point
from django.db import transaction

from routing.models import FuelStation
from routing.services.csv_stations import parse_and_dedupe_stations
from routing.services.geocoding import GeocodeError, geocode_address


def import_stations_csv(csv_text: str) -> dict:
    parsed = parse_and_dedupe_stations(csv_text)
    rows_read = _count_data_rows(csv_text)
    duplicates_collapsed = rows_read - len(parsed)

    staged: list[FuelStation] = []
    geocode_failed = 0
    for row in parsed:
        try:
            lat, lng = geocode_address(row.address, row.city, row.state)
        except GeocodeError:
            geocode_failed += 1
            continue
        staged.append(
            FuelStation(
                opis_id=row.opis_id,
                name=row.name,
                address=row.address,
                city=row.city,
                state=row.state,
                price_per_gallon=row.price_per_gallon,
                lat=lat,
                lng=lng,
                location=Point(float(lng), float(lat), srid=4326),
            )
        )

    with transaction.atomic():
        previous_count = FuelStation.objects.count()
        FuelStation.objects.all().delete()
        FuelStation.objects.bulk_create(staged)

    return {
        "replaced": True,
        "rows_read": rows_read,
        "stations_upserted": len(staged),
        "duplicates_collapsed": duplicates_collapsed,
        "geocode_failed": geocode_failed,
        "previous_count_deleted": previous_count,
    }


def _count_data_rows(csv_text: str) -> int:
    import csv
    import io

    reader = csv.reader(io.StringIO(csv_text))
    rows = list(reader)
    return max(0, len(rows) - 1)
