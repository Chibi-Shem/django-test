# Fuel Route API

Django API for USA road trips: given a start and finish, it returns the driving path (GeoJSON), cost-effective fuel stops along the way, and total fuel cost.

**Vehicle assumptions:** 500-mile max range, 10 miles per gallon (50-gallon tank).

**Status:** API + React (Vite + MUI) demo UI in `frontend/` (Leaflet map, lat/lng trip form, CSV import).

## Stack

- Django 6.1 + Django REST Framework
- Driving directions: public [OSRM](https://project-osrm.org/) (`router.project-osrm.org`) — one call per trip
- Address → coordinates: OpenStreetMap free lookup (CSV import; also when a trip uses place names instead of lat/lng)
- SQLite for local/demo use
- Demo UI: Vite + React + MUI + Leaflet (`frontend/`)

## Setup

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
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
