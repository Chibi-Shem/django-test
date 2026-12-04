from django.contrib.gis.geos import Point
from django.core.management.base import BaseCommand

from routing.models import FuelStation


class Command(BaseCommand):
    help = "Set FuelStation.location from lat/lng for rows missing a point."

    def handle(self, *args, **options):
        qs = FuelStation.objects.filter(location__isnull=True)
        total = qs.count()
        updated = 0
        batch: list[FuelStation] = []
        for station in qs.iterator(chunk_size=500):
            station.location = Point(float(station.lng), float(station.lat), srid=4326)
            batch.append(station)
            if len(batch) >= 500:
                FuelStation.objects.bulk_update(batch, ["location"])
                updated += len(batch)
                batch.clear()
        if batch:
            FuelStation.objects.bulk_update(batch, ["location"])
            updated += len(batch)
        self.stdout.write(
            self.style.SUCCESS(f"Backfilled location on {updated} of {total} stations.")
        )
