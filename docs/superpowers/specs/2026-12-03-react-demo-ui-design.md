# React Demo UI — Design Spec

**Date:** 2026-12-03  
**Status:** Replaces the Django-template demo UI described in `2026-12-02-demo-ui-design.md`.  
**Scope:** Separate React client for the existing Fuel Route API. Same demo capabilities; new stack.

## Goal

One React page where a reviewer can:

1. Import the fuel-price CSV (full replace)
2. Enter start/finish as lat/lng and plan a trip
3. See the route and fuel stops on a map, plus cost totals

## Decisions

| Topic | Choice |
|--------|--------|
| Stack | Vite + React app in `frontend/`, Material UI (MUI), Leaflet for the map |
| Django role | API only — remove template demo at `GET /` |
| Dev wiring | Vite proxies `/api` → Django `localhost:8000` |
| Layout | Stacked: header → plan form → map → totals/stops → CSV import |
| Location input | Lat/lng only (unchanged) |
| Features | Same as current demo (no new product behavior) |

## Architecture

- **`frontend/`** — Vite React SPA on port `5173` in development.
- **Django** — serves `/api/route/` and `/api/fuel-stations/import/` only (plus admin). No demo template view.
- **Proxy** — `vite.config` proxies `/api` to `http://127.0.0.1:8000` so the browser treats API calls as same-origin; CSRF cookie + `X-CSRFToken` header continue to work.
- **CSRF** — Add `GET /api/csrf/` that calls Django’s `ensure_csrf_cookie` and returns `{ "detail": "ok" }`. The React app calls it once on load, then sends `X-CSRFToken` on every POST.
- **Run locally** — two processes: `python manage.py runserver` and `npm run dev` inside `frontend/`.

## Page / components

MUI-based single page:

1. **App shell** — title “Fuel Route Demo”, subtitle noting 500 mi max range / 10 mpg
2. **PlanTripForm** — start/finish lat/lng, optional `starting_miles_to_travel` (default 500), Plan route, Fill example (Denver → Kansas City)
3. **RouteMap** — `react-leaflet` map; route GeoJSON polyline; fuel-stop markers with popup (name, price, gallons, cost). Use Esri street tiles (no API key), same as the current demo
4. **TripTotals** — distance, total gallons (trip), gallons bought, fuel cost; ordered stops list
5. **ImportStations** — file input + upload; show import summary; note first import can be slow
6. **Status feedback** — snackbar or equivalent for success/error/loading

Shared API helper for:

- `POST /api/route/` (JSON)
- `POST /api/fuel-stations/import/` (multipart `file`)

No new business-logic endpoints.

## Data flow & errors

- Plan trip: form state → API → update map + totals + stops; failures surface API `detail` / validation errors in status UI.
- Import: chosen CSV → API → show summary fields (`stations_upserted`, `geocode_failed`, etc.).
- While a request is in flight: disable the relevant submit control and show loading state.

## Django cleanup

Remove:

- `DemoPageView` and root URL registration
- `routing/templates/routing/demo.html`
- `routing/static/routing/demo.js` and unused demo CSS
- `routing/tests/test_demo_page.py`

Keep existing API tests. Add a small test for `GET /api/csrf/`. Update README for the two-process frontend + API workflow.

## Out of scope

- Auth
- Place-name search in the UI
- Serving the production SPA build from Django
- Persisting trips
- Automated React test suite (manual smoke-check is enough)
- Visual redesign beyond MUI defaults + stacked layout

## Success

With Django and the Vite app running, open the React URL, upload a CSV (or skip if DB already loaded), plan a lat/lng trip, and see map + stops + totals via the existing APIs.
