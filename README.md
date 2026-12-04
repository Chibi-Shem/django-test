# Fuel Route API

Django API for USA road trips: given a start and finish, it returns the driving path (GeoJSON), cost-effective fuel stops along the way, and total fuel cost.

**Vehicle assumptions:** 500-mile max range, 10 miles per gallon (50-gallon tank).

**Status:** API + React (Vite + MUI) demo UI in `frontend/` (Leaflet map, lat/lng trip form, CSV import).

## Stack

- Django 6.1 + Django REST Framework
- Driving directions: public [OSRM](https://project-osrm.org/) (`router.project-osrm.org`) — one call per trip
- Address → coordinates: OpenStreetMap free lookup (CSV import; also when a trip uses place names instead of lat/lng)
- PostgreSQL + PostGIS for station corridor queries (`ST_DWithin`)
- Demo UI: Vite + React + MUI + Leaflet (`frontend/`)

## Setup

### Database (PostgreSQL + PostGIS)

1. Install PostgreSQL 17 (e.g. `winget install PostgreSQL.PostgreSQL.17`).
2. Install the PostGIS bundle for PG17 from [OSGeo downloads](https://download.osgeo.org/postgis/windows/pg17/archive/) (setup `.exe`, or copy the zip into `C:\Program Files\PostgreSQL\17\`).
3. Ensure `C:\Program Files\PostgreSQL\17\bin` is on PATH (Django GIS needs `libgdal-*.dll` / `libgeos_c.dll` there). If `CREATE EXTENSION postgis` fails with “module could not be found”, copy `bin\postgisgui\libwinpthread-1.dll` into `bin\` and `lib\`, then restart the Postgres service.
4. Create the app DB (superuser password is whatever you set at install; winget default is often `postgres`):

```sql
CREATE USER fuel_route WITH PASSWORD 'fuel_route' CREATEDB SUPERUSER;  -- SUPERUSER: local demo / pytest can CREATE EXTENSION postgis
CREATE DATABASE fuel_route OWNER fuel_route;
\c fuel_route
CREATE EXTENSION postgis;
```

Override connection settings with `POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` if needed (defaults match above).

### App

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Optional: copy stations from a legacy SQLite file:

```powershell
python manage.py import_sqlite_stations --replace
# or after loaddata: python manage.py backfill_station_locations
```

In a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open **http://127.0.0.1:5173/** for the demo (Django API on **http://127.0.0.1:8000/**; Vite proxies `/api`).

## APIs

### Import fuel prices

`POST /api/fuel-stations/import/`

Upload a CSV (`file` form field). **Every successful upload replaces all station rows** (no merge).

Expected columns (assessment file):  
`OPIS Truckstop ID`, `Truckstop Name`, `Address`, `City`, `State`, `Rack ID`, `Retail Price`

```powershell
curl.exe -X POST http://127.0.0.1:8000/api/fuel-stations/import/ `
  -F "file=@data/fuel-prices-for-be-assessment.csv"
```

Example success body:

```json
{
  "replaced": true,
  "rows_read": 8153,
  "stations_upserted": 4200,
  "duplicates_collapsed": 800,
  "geocode_failed": 120,
  "previous_count_deleted": 4100
}
```

**Note:** First import looks up map pins for addresses and can take a long time (rate-limited free lookup). Later imports reuse saved pins when possible. Trip requests do **not** look up truck-stop addresses again.

### Plan a trip

`POST /api/route/`

Prefer lat/lng for demos (faster; no address lookup).

```powershell
curl.exe -X POST http://127.0.0.1:8000/api/route/ `
  -H "Content-Type: application/json" `
  -d "{
    \"start\": {\"lat\": 39.7392, \"lng\": -104.9903},
    \"finish\": {\"lat\": 39.0997, \"lng\": -94.5786},
    \"starting_miles_to_travel\": 500
  }"
```

| Field | Meaning |
|-------|---------|
| `start` / `finish` | `{ "lat", "lng" }` **or** `{ "query": "Denver, CO" }` |
| `starting_miles_to_travel` | Optional. Miles the car can go at the start before buying gas. Default `500` (full tank). Range `0`–`500`. |

Response includes:

- `total_distance_miles`
- `total_gallons` — fuel the whole trip uses (distance ÷ 10 mpg)
- `total_gallons_bought` — gallons purchased at stops
- `total_fuel_cost` — cost of purchased fuel
- `route` — GeoJSON Feature (LineString)
- `fuel_stops` — ordered stops with price, gallons, cost, and location

Fuel stops start within **5 miles** of the route. If that isn’t enough to reach the destination under the 500-mile tank rule, the search widens by 5 miles at a time (up to 100). Buy amounts follow a cost-smart rule: if cheaper gas is ahead within range, buy only enough to reach it.

## Tests

```powershell
pytest -v
```

## Demo UI

React app in `frontend/`: lat/lng trip form, Leaflet map (route + fuel stops), totals, and CSV import. Uses MUI and calls the APIs above through the Vite `/api` proxy.
