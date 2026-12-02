from __future__ import annotations

import csv
import io
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation


REQUIRED_COLUMNS = {
    "OPIS Truckstop ID",
    "Truckstop Name",
    "Address",
    "City",
    "State",
    "Retail Price",
}


class CsvStationsError(Exception):
    pass


@dataclass(frozen=True)
class ParsedStation:
    opis_id: int
    name: str
    address: str
    city: str
    state: str
    price_per_gallon: Decimal


def parse_and_dedupe_stations(csv_text: str) -> list[ParsedStation]:
    if not csv_text or not csv_text.strip():
        raise CsvStationsError("CSV is empty")

    reader = csv.DictReader(io.StringIO(csv_text))
    if reader.fieldnames is None:
        raise CsvStationsError("CSV is missing a header row")

    headers = {h.strip() for h in reader.fieldnames if h}
    missing = REQUIRED_COLUMNS - headers
    if missing:
        raise CsvStationsError(f"CSV missing columns: {sorted(missing)}")

    best: dict[int, ParsedStation] = {}
    rows_read = 0
    for row in reader:
        rows_read += 1
        try:
            opis_id = int(str(row["OPIS Truckstop ID"]).strip())
            price = Decimal(str(row["Retail Price"]).strip())
        except (TypeError, ValueError, InvalidOperation) as exc:
            raise CsvStationsError(f"invalid row {rows_read}: {exc}") from exc

        station = ParsedStation(
            opis_id=opis_id,
            name=str(row["Truckstop Name"]).strip(),
            address=str(row["Address"]).strip(),
            city=str(row["City"]).strip(),
            state=str(row["State"]).strip()[:2].upper(),
            price_per_gallon=price,
        )
        existing = best.get(opis_id)
        if existing is None or station.price_per_gallon < existing.price_per_gallon:
            best[opis_id] = station

    if rows_read == 0:
        raise CsvStationsError("CSV has no data rows")

    return list(best.values())
