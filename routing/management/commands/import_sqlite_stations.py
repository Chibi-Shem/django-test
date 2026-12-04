"""One-shot: copy FuelStation + GeocodeCache rows from a SQLite file into PostGIS."""

from __future__ import annotations

import sqlite3
from decimal import Decimal
from pathlib import Path

from django.conf import settings
from django.contrib.gis.geos import Point
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from routing.models import FuelStation, GeocodeCache


class Command(BaseCommand):
    help = "Import FuelStation and GeocodeCache rows from a legacy SQLite database file."

    def add_arguments(self, parser):
        parser.add_argument(
            "--sqlite",
            default=str(Path(settings.BASE_DIR) / "db.sqlite3"),
            help="Path to the legacy SQLite database (default: BASE_DIR/db.sqlite3)",
        )
        parser.add_argument(
            "--replace",
            action="store_true",
            help="Delete existing FuelStation/GeocodeCache rows before import",
        )

    def handle(self, *args, **options):
        sqlite_path = Path(options["sqlite"])
        if not sqlite_path.is_file():
            raise CommandError(f"SQLite file not found: {sqlite_path}")

        conn = sqlite3.connect(str(sqlite_path))
        conn.row_factory = sqlite3.Row
        try:
            stations = list(
                conn.execute(
                    "SELECT opis_id, name, address, city, state, price_per_gallon, lat, lng "
                    "FROM routing_fuelstation"
                )
            )
            caches = list(
                conn.execute(
                    "SELECT cache_key, lat, lng, display_name, updated_at "
                    "FROM routing_geocodecache"
                )
            )
        finally:
            conn.close()

        with transaction.atomic():
            if options["replace"]:
                deleted_stations = FuelStation.objects.all().delete()[0]
                deleted_caches = GeocodeCache.objects.all().delete()[0]
                self.stdout.write(
                    f"Deleted {deleted_stations} stations, {deleted_caches} cache rows."
                )

            station_objs = [
                FuelStation(
                    opis_id=row["opis_id"],
                    name=row["name"] or "",
                    address=row["address"] or "",
                    city=row["city"] or "",
                    state=row["state"] or "",
                    price_per_gallon=Decimal(str(row["price_per_gallon"])),
                    lat=float(row["lat"]),
                    lng=float(row["lng"]),
                    location=Point(float(row["lng"]), float(row["lat"]), srid=4326),
                )
                for row in stations
            ]
            FuelStation.objects.bulk_create(station_objs, batch_size=500)

            cache_objs = [
                GeocodeCache(
                    cache_key=row["cache_key"],
                    lat=float(row["lat"]),
                    lng=float(row["lng"]),
                    display_name=row["display_name"] or "",
                    updated_at=row["updated_at"],
                )
                for row in caches
            ]
            GeocodeCache.objects.bulk_create(cache_objs, batch_size=500)

        self.stdout.write(
            self.style.SUCCESS(
                f"Imported {len(station_objs)} stations and {len(cache_objs)} geocode cache rows."
            )
        )
