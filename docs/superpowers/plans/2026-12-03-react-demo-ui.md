# React Demo UI Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the Django-template demo with a Vite + React + MUI frontend that calls the existing Fuel Route APIs.

**Architecture:** New `frontend/` SPA (Vite) on port 5173 proxies `/api` to Django. Django becomes API-only: remove the template demo, add `GET /api/csrf/` for the CSRF cookie. React components cover plan form, Leaflet map, totals, and CSV import.

**Tech Stack:** Django + DRF (existing), Vite, React, MUI, Leaflet + react-leaflet

**Spec:** `docs/superpowers/specs/2026-12-03-react-demo-ui-design.md`

---

## File map

| Path | Responsibility |
|------|----------------|
| `routing/views.py` | Add `CsrfCookieView`; remove `DemoPageView` |
| `routing/urls.py` | Register `csrf/` |
| `config/urls.py` | Drop demo root route |
| `routing/tests/test_csrf.py` | CSRF endpoint test |
| `routing/tests/test_demo_page.py` | Delete |
| `routing/templates/routing/demo.html` | Delete |
| `routing/static/routing/demo.js` | Delete |
| `routing/static/routing/demo.css` | Delete |
| `frontend/` | New Vite React app |
| `frontend/vite.config.js` | Dev server + `/api` proxy |
| `frontend/src/api.js` | CSRF + route/import fetch helpers |
| `frontend/src/App.jsx` | Page layout + shared state/status |
| `frontend/src/components/PlanTripForm.jsx` | Lat/lng form |
| `frontend/src/components/RouteMap.jsx` | Map + polyline + markers |
| `frontend/src/components/TripTotals.jsx` | Totals + stops list |
| `frontend/src/components/ImportStations.jsx` | CSV upload |
| `README.md` | Two-process run instructions |
| `.gitignore` | `node_modules/`, `frontend/dist/` |

---

### Task 1: CSRF cookie endpoint (TDD)

**Files:**
- Create: `routing/tests/test_csrf.py`
- Modify: `routing/views.py`
- Modify: `routing/urls.py`

- [ ] **Step 1: Write the failing test**

Create `routing/tests/test_csrf.py`:

```python
import pytest
from django.test import Client


@pytest.mark.django_db
def test_csrf_endpoint_sets_cookie():
    client = Client(enforce_csrf_checks=True)
    resp = client.get("/api/csrf/")
    assert resp.status_code == 200
    assert resp.json() == {"detail": "ok"}
    assert "csrftoken" in resp.cookies
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest routing/tests/test_csrf.py -v`

Expected: FAIL (404 or import/URL missing)

- [ ] **Step 3: Implement the view and URL**

In `routing/views.py`, add imports and view (keep existing import/route views):

```python
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import ensure_csrf_cookie
```

Remove `DemoPageView` only in Task 2 — for this task, **add**:

```python
@method_decorator(ensure_csrf_cookie, name="dispatch")
class CsrfCookieView(APIView):
    def get(self, request):
        return Response({"detail": "ok"})
```

In `routing/urls.py`:

```python
from django.urls import path

from routing.views import CsrfCookieView, FuelStationImportView, RoutePlanView

urlpatterns = [
    path("csrf/", CsrfCookieView.as_view()),
    path("fuel-stations/import/", FuelStationImportView.as_view()),
    path("route/", RoutePlanView.as_view()),
]
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest routing/tests/test_csrf.py -v`

Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add routing/tests/test_csrf.py routing/views.py routing/urls.py
git commit -m "Add CSRF cookie endpoint for the React client."
```

---

### Task 2: Remove Django template demo

**Files:**
- Modify: `routing/views.py` (remove `DemoPageView` and unused `TemplateView` import)
- Modify: `config/urls.py`
- Delete: `routing/tests/test_demo_page.py`
- Delete: `routing/templates/routing/demo.html`
- Delete: `routing/static/routing/demo.js`
- Delete: `routing/static/routing/demo.css`

- [ ] **Step 1: Delete demo page test and static/template files**

Delete these files entirely:

- `routing/tests/test_demo_page.py`
- `routing/templates/routing/demo.html`
- `routing/static/routing/demo.js`
- `routing/static/routing/demo.css`

- [ ] **Step 2: Remove demo route and view**

`config/urls.py` should become:

```python
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("routing.urls")),
]
```

In `routing/views.py`, remove:

```python
from django.views.generic import TemplateView
```

and:

```python
class DemoPageView(TemplateView):
    template_name = "routing/demo.html"
```

- [ ] **Step 3: Verify API tests still pass and `/` is no longer the demo**

Run: `pytest -v`

Expected: all remaining tests PASS (no `test_demo_page`)

Optional sanity: `python -c "from django.test import Client; import django; import os; os.environ.setdefault('DJANGO_SETTINGS_MODULE','config.settings'); django.setup(); c=Client(); r=c.get('/'); print(r.status_code)"`  
Expected: `404`

- [ ] **Step 4: Commit**

```bash
git add -A config/urls.py routing/views.py routing/tests routing/templates routing/static
git commit -m "Remove Django template demo UI; API-only root."
```

---

### Task 3: Scaffold Vite React app + dependencies

**Files:**
- Create: `frontend/` (Vite scaffold)
- Modify: `.gitignore`

- [ ] **Step 1: Create the Vite app**

From repo root:

```bash
npm create vite@latest frontend -- --template react
```

If the tool prompts, accept defaults. Then:

```bash
cd frontend
npm install
npm install @mui/material @emotion/react @emotion/styled leaflet react-leaflet
```

- [ ] **Step 2: Configure Vite proxy**

Replace `frontend/vite.config.js` with:

```javascript
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      "/api": {
        target: "http://127.0.0.1:8000",
        changeOrigin: true,
      },
    },
  },
});
```

- [ ] **Step 3: Update `.gitignore`**

Append:

```
# Frontend
node_modules/
frontend/dist/
```

- [ ] **Step 4: Smoke the empty Vite app**

Run: `npm run dev` (from `frontend/`)

Expected: Vite starts on `http://127.0.0.1:5173/` without errors. Stop the process after confirming.

- [ ] **Step 5: Commit**

```bash
git add frontend .gitignore
git commit -m "Scaffold Vite React frontend with MUI and Leaflet."
```

Do **not** commit `node_modules/`.

---

### Task 4: API helper

**Files:**
- Create: `frontend/src/api.js`
- Modify: `frontend/src/main.jsx` (Leaflet CSS import only if not already planned in App task — prefer importing CSS in `main.jsx` here)

- [ ] **Step 1: Add `frontend/src/api.js`**

```javascript
function getCookie(name) {
  const match = document.cookie.match(new RegExp("(^| )" + name + "=([^;]+)"));
  return match ? decodeURIComponent(match[2]) : "";
}

export async function ensureCsrfCookie() {
  const resp = await fetch("/api/csrf/", { credentials: "same-origin" });
  if (!resp.ok) {
    throw new Error("Failed to obtain CSRF cookie");
  }
}

function csrfHeaders(extra = {}) {
  return {
    "X-CSRFToken": getCookie("csrftoken"),
    ...extra,
  };
}

export async function planRoute(body) {
  const resp = await fetch("/api/route/", {
    method: "POST",
    credentials: "same-origin",
    headers: csrfHeaders({ "Content-Type": "application/json" }),
    body: JSON.stringify(body),
  });
  const data = await resp.json().catch(() => ({}));
  if (!resp.ok) {
    const detail =
      data.detail ||
      (typeof data === "object" ? JSON.stringify(data) : "Request failed");
    throw new Error(detail);
  }
  return data;
}

export async function importStations(file) {
  const formData = new FormData();
  formData.append("file", file);
  const resp = await fetch("/api/fuel-stations/import/", {
    method: "POST",
    credentials: "same-origin",
    headers: csrfHeaders(),
    body: formData,
  });
  const data = await resp.json().catch(() => ({}));
  if (!resp.ok) {
    const detail = data.detail || JSON.stringify(data);
    throw new Error(detail);
  }
  return data;
}
```

- [ ] **Step 2: Ensure Leaflet CSS is loaded**

In `frontend/src/main.jsx`, add:

```javascript
import "leaflet/dist/leaflet.css";
```

Keep the existing `React` / `App` imports and `createRoot` mount.

- [ ] **Step 3: Commit**

```bash
git add frontend/src/api.js frontend/src/main.jsx
git commit -m "Add frontend API helpers and Leaflet CSS."
```

---

### Task 5: Plan form, totals, and import components

**Files:**
- Create: `frontend/src/components/PlanTripForm.jsx`
- Create: `frontend/src/components/TripTotals.jsx`
- Create: `frontend/src/components/ImportStations.jsx`

- [ ] **Step 1: Create `PlanTripForm.jsx`**

```jsx
import Button from "@mui/material/Button";
import Stack from "@mui/material/Stack";
import TextField from "@mui/material/TextField";

const EXAMPLE = {
  startLat: "39.7392",
  startLng: "-104.9903",
  finishLat: "39.0997",
  finishLng: "-94.5786",
  startingMiles: "500",
};

export default function PlanTripForm({
  values,
  onChange,
  onSubmit,
  loading,
  onFillExample,
}) {
  return (
    <form
      onSubmit={(e) => {
        e.preventDefault();
        onSubmit();
      }}
    >
      <Stack spacing={2}>
        <Stack direction={{ xs: "column", sm: "row" }} spacing={2}>
          <TextField
            label="Start lat"
            type="number"
            value={values.startLat}
            onChange={(e) => onChange({ startLat: e.target.value })}
            required
            fullWidth
            inputProps={{ step: "any" }}
          />
          <TextField
            label="Start lng"
            type="number"
            value={values.startLng}
            onChange={(e) => onChange({ startLng: e.target.value })}
            required
            fullWidth
            inputProps={{ step: "any" }}
          />
        </Stack>
        <Stack direction={{ xs: "column", sm: "row" }} spacing={2}>
          <TextField
            label="Finish lat"
            type="number"
            value={values.finishLat}
            onChange={(e) => onChange({ finishLat: e.target.value })}
            required
            fullWidth
            inputProps={{ step: "any" }}
          />
          <TextField
            label="Finish lng"
            type="number"
            value={values.finishLng}
            onChange={(e) => onChange({ finishLng: e.target.value })}
            required
            fullWidth
            inputProps={{ step: "any" }}
          />
        </Stack>
        <TextField
          label="Starting miles to travel"
          type="number"
          value={values.startingMiles}
          onChange={(e) => onChange({ startingMiles: e.target.value })}
          fullWidth
          inputProps={{ min: 0, max: 500, step: "any" }}
        />
        <Stack direction="row" spacing={1}>
          <Button type="submit" variant="contained" disabled={loading}>
            {loading ? "Planning…" : "Plan route"}
          </Button>
          <Button type="button" variant="outlined" onClick={onFillExample}>
            Fill example
          </Button>
        </Stack>
      </Stack>
    </form>
  );
}

export { EXAMPLE };
```

- [ ] **Step 2: Create `TripTotals.jsx`**

```jsx
import List from "@mui/material/List";
import ListItem from "@mui/material/ListItem";
import ListItemText from "@mui/material/ListItemText";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";

export default function TripTotals({ result }) {
  if (!result) {
    return <Typography color="text.secondary">No trip planned yet.</Typography>;
  }

  const stops = result.fuel_stops || [];

  return (
    <Stack spacing={2}>
      <Stack direction="row" flexWrap="wrap" useFlexGap spacing={3}>
        <div>
          <Typography variant="caption" color="text.secondary">
            Distance
          </Typography>
          <Typography>{result.total_distance_miles} mi</Typography>
        </div>
        <div>
          <Typography variant="caption" color="text.secondary">
            Gallons (trip)
          </Typography>
          <Typography>{result.total_gallons} gal</Typography>
        </div>
        <div>
          <Typography variant="caption" color="text.secondary">
            Gallons bought
          </Typography>
          <Typography>{result.total_gallons_bought} gal</Typography>
        </div>
        <div>
          <Typography variant="caption" color="text.secondary">
            Fuel cost
          </Typography>
          <Typography>${Number(result.total_fuel_cost).toFixed(2)}</Typography>
        </div>
      </Stack>
      <List dense>
        {stops.map((stop, i) => (
          <ListItem key={`${stop.name}-${i}`} disableGutters>
            <ListItemText
              primary={`${i + 1}. ${stop.name} (${stop.city}, ${stop.state})`}
              secondary={`$${stop.price_per_gallon}/gal · ${stop.gallons} gal · $${stop.cost}`}
            />
          </ListItem>
        ))}
      </List>
    </Stack>
  );
}
```

- [ ] **Step 3: Create `ImportStations.jsx`**

```jsx
import Button from "@mui/material/Button";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";

export default function ImportStations({
  file,
  onFileChange,
  onSubmit,
  loading,
  summary,
}) {
  return (
    <Stack spacing={2} component="form" onSubmit={(e) => { e.preventDefault(); onSubmit(); }}>
      <Typography variant="body2" color="text.secondary">
        Every upload replaces all stations. First import can be slow (address lookups).
      </Typography>
      <Button variant="outlined" component="label">
        Choose CSV
        <input
          type="file"
          accept=".csv,text/csv"
          hidden
          onChange={(e) => onFileChange(e.target.files?.[0] || null)}
        />
      </Button>
      <Typography variant="body2">{file ? file.name : "No file selected"}</Typography>
      <Button type="submit" variant="contained" disabled={loading || !file}>
        {loading ? "Uploading…" : "Upload (replaces all)"}
      </Button>
      {summary && (
        <Typography
          component="pre"
          sx={{
            p: 1.5,
            bgcolor: "grey.100",
            borderRadius: 1,
            overflow: "auto",
            fontSize: 13,
          }}
        >
          {JSON.stringify(summary, null, 2)}
        </Typography>
      )}
    </Stack>
  );
}
```

- [ ] **Step 4: Commit**

```bash
git add frontend/src/components
git commit -m "Add plan, totals, and import React components."
```

---

### Task 6: Route map component

**Files:**
- Create: `frontend/src/components/RouteMap.jsx`

- [ ] **Step 1: Create `RouteMap.jsx`**

```jsx
import { useEffect } from "react";
import {
  MapContainer,
  TileLayer,
  GeoJSON,
  Marker,
  Popup,
  useMap,
} from "react-leaflet";
import L from "leaflet";
import markerIcon2x from "leaflet/dist/images/marker-icon-2x.png";
import markerIcon from "leaflet/dist/images/marker-icon.png";
import markerShadow from "leaflet/dist/images/marker-shadow.png";

// Vite breaks Leaflet's default icon URLs; fix them explicitly.
delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: markerIcon2x,
  iconUrl: markerIcon,
  shadowUrl: markerShadow,
});

function FitRoute({ geometry }) {
  const map = useMap();
  useEffect(() => {
    if (!geometry) return;
    const layer = L.geoJSON(geometry);
    const bounds = layer.getBounds();
    if (bounds.isValid()) {
      map.fitBounds(bounds, { padding: [28, 28] });
    }
  }, [geometry, map]);
  return null;
}

export default function RouteMap({ result }) {
  const geometry = result?.route?.geometry;
  const stops = result?.fuel_stops || [];

  return (
    <MapContainer
      center={[39.5, -98.35]}
      zoom={4}
      style={{ height: 420, width: "100%" }}
      scrollWheelZoom
    >
      <TileLayer
        attribution='Tiles &copy; Esri &mdash; Source: Esri, DeLorme, NAVTEQ, USGS, Intermap, iPC, NRCAN, Esri Japan, METI, Esri China (Hong Kong), Esri (Thailand), TomTom'
        url="https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}"
        maxZoom={19}
      />
      {geometry && (
        <GeoJSON
          key={JSON.stringify(geometry)}
          data={geometry}
          style={{ color: "#1f5c4a", weight: 4, opacity: 0.9 }}
        />
      )}
      <FitRoute geometry={geometry} />
      {stops.map((stop, i) => (
        <Marker
          key={`${stop.name}-${i}`}
          position={[stop.location.lat, stop.location.lng]}
        >
          <Popup>
            <strong>{stop.name}</strong>
            <br />
            {stop.city}, {stop.state}
            <br />
            ${stop.price_per_gallon}/gal
            <br />
            {stop.gallons} gal · ${stop.cost}
          </Popup>
        </Marker>
      ))}
    </MapContainer>
  );
}
```

- [ ] **Step 2: Commit**

```bash
git add frontend/src/components/RouteMap.jsx
git commit -m "Add react-leaflet route map component."
```

---

### Task 7: Wire `App.jsx` with MUI layout + status

**Files:**
- Replace: `frontend/src/App.jsx`
- Replace: `frontend/src/App.css` (minimal / empty overrides)
- Modify: `frontend/src/index.css` (reset only)
- Modify: `frontend/index.html` (title)

- [ ] **Step 1: Set document title**

In `frontend/index.html`, set:

```html
<title>Fuel Route Demo</title>
```

- [ ] **Step 2: Replace `frontend/src/App.jsx`**

```jsx
import { useEffect, useState } from "react";
import AppBar from "@mui/material/AppBar";
import Box from "@mui/material/Box";
import Container from "@mui/material/Container";
import CssBaseline from "@mui/material/CssBaseline";
import Paper from "@mui/material/Paper";
import Snackbar from "@mui/material/Snackbar";
import Alert from "@mui/material/Alert";
import Toolbar from "@mui/material/Toolbar";
import Typography from "@mui/material/Typography";
import { ensureCsrfCookie, importStations, planRoute } from "./api";
import PlanTripForm, { EXAMPLE } from "./components/PlanTripForm";
import RouteMap from "./components/RouteMap";
import TripTotals from "./components/TripTotals";
import ImportStations from "./components/ImportStations";

const initialForm = {
  startLat: "",
  startLng: "",
  finishLat: "",
  finishLng: "",
  startingMiles: "500",
};

export default function App() {
  const [form, setForm] = useState(initialForm);
  const [result, setResult] = useState(null);
  const [file, setFile] = useState(null);
  const [importSummary, setImportSummary] = useState(null);
  const [planning, setPlanning] = useState(false);
  const [importing, setImporting] = useState(false);
  const [status, setStatus] = useState({ open: false, message: "", severity: "info" });

  useEffect(() => {
    ensureCsrfCookie().catch((err) => {
      setStatus({
        open: true,
        message: String(err.message || err),
        severity: "error",
      });
    });
  }, []);

  function showStatus(message, severity = "info") {
    setStatus({ open: true, message, severity });
  }

  function patchForm(partial) {
    setForm((prev) => ({ ...prev, ...partial }));
  }

  async function handlePlan() {
    setPlanning(true);
    try {
      const data = await planRoute({
        start: { lat: Number(form.startLat), lng: Number(form.startLng) },
        finish: { lat: Number(form.finishLat), lng: Number(form.finishLng) },
        starting_miles_to_travel: Number(form.startingMiles || 500),
      });
      setResult(data);
      const n = (data.fuel_stops || []).length;
      const radius =
        data.corridor_miles != null ? ` · ${data.corridor_miles} mi search radius` : "";
      showStatus(
        `Route ready · ${n} fuel stop${n === 1 ? "" : "s"}${radius}`,
        "success"
      );
    } catch (err) {
      showStatus(String(err.message || err), "error");
    } finally {
      setPlanning(false);
    }
  }

  async function handleImport() {
    if (!file) {
      showStatus("Choose a CSV file first.", "error");
      return;
    }
    setImporting(true);
    setImportSummary(null);
    try {
      const data = await importStations(file);
      setImportSummary(data);
      showStatus(
        `Import done · ${data.stations_upserted} stations saved` +
          (data.geocode_failed ? ` · ${data.geocode_failed} geocode failures` : ""),
        "success"
      );
    } catch (err) {
      showStatus(String(err.message || err), "error");
    } finally {
      setImporting(false);
    }
  }

  return (
    <>
      <CssBaseline />
      <AppBar position="static" color="primary" elevation={1}>
        <Toolbar>
          <Box>
            <Typography variant="h6" component="h1">
              Fuel Route Demo
            </Typography>
            <Typography variant="body2" sx={{ opacity: 0.9 }}>
              USA trip · 500 mi max range · 10 mpg
            </Typography>
          </Box>
        </Toolbar>
      </AppBar>

      <Container maxWidth="md" sx={{ py: 3 }}>
        <Paper sx={{ p: 2, mb: 2 }}>
          <Typography variant="h6" gutterBottom>
            Plan trip
          </Typography>
          <PlanTripForm
            values={form}
            onChange={patchForm}
            onSubmit={handlePlan}
            loading={planning}
            onFillExample={() => setForm({ ...EXAMPLE })}
          />
        </Paper>

        <Paper sx={{ p: 2, mb: 2 }}>
          <Typography variant="h6" gutterBottom>
            Map
          </Typography>
          <RouteMap result={result} />
        </Paper>

        <Paper sx={{ p: 2, mb: 2 }}>
          <Typography variant="h6" gutterBottom>
            Totals
          </Typography>
          <TripTotals result={result} />
        </Paper>

        <Paper sx={{ p: 2, mb: 2 }}>
          <Typography variant="h6" gutterBottom>
            Import fuel prices
          </Typography>
          <ImportStations
            file={file}
            onFileChange={setFile}
            onSubmit={handleImport}
            loading={importing}
            summary={importSummary}
          />
        </Paper>
      </Container>

      <Snackbar
        open={status.open}
        autoHideDuration={6000}
        onClose={() => setStatus((s) => ({ ...s, open: false }))}
        anchorOrigin={{ vertical: "bottom", horizontal: "center" }}
      >
        <Alert
          severity={status.severity}
          onClose={() => setStatus((s) => ({ ...s, open: false }))}
          sx={{ width: "100%" }}
        >
          {status.message}
        </Alert>
      </Snackbar>
    </>
  );
}
```

- [ ] **Step 3: Simplify CSS**

Replace `frontend/src/index.css` with:

```css
html,
body,
#root {
  margin: 0;
  min-height: 100%;
}
```

Replace `frontend/src/App.css` with an empty file (or delete the import from `App.jsx` if present — `App.jsx` above has no `App.css` import).

Remove unused Vite starter assets if they remain (`frontend/src/assets/react.svg`, etc.) only if nothing imports them.

- [ ] **Step 4: Commit**

```bash
git add frontend/src/App.jsx frontend/src/App.css frontend/src/index.css frontend/index.html
git commit -m "Wire MUI demo page to Fuel Route APIs."
```

---

### Task 8: README + manual smoke check

**Files:**
- Modify: `README.md`

- [ ] **Step 1: Update README stack/status and setup**

Replace the **Status** line with something like:

```markdown
**Status:** API + React (Vite + MUI) demo UI in `frontend/` (Leaflet map, lat/lng trip form, CSV import).
```

In **Stack**, add:

```markdown
- Demo UI: Vite + React + MUI + Leaflet (`frontend/`)
```

Replace the **Setup** section run instructions so they include both servers:

```markdown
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
```

Replace the **Demo UI** section at the bottom with:

```markdown
## Demo UI

React app in `frontend/`: lat/lng trip form, Leaflet map (route + fuel stops), totals, and CSV import. Uses MUI and calls the APIs above through the Vite `/api` proxy.
```

- [ ] **Step 2: Manual smoke check**

1. Start Django: `python manage.py runserver`
2. Start Vite: `cd frontend && npm run dev`
3. Open `http://127.0.0.1:5173/`
4. Confirm CSRF load does not error (snackbar)
5. Click **Fill example** → **Plan route** (needs stations in DB — import CSV first if empty)
6. Confirm map polyline + markers + totals update
7. Optionally import `data/fuel-prices-for-be-assessment.csv` and confirm summary JSON

- [ ] **Step 3: Run backend tests once more**

Run: `pytest -v`

Expected: PASS

- [ ] **Step 4: Commit**

```bash
git add README.md
git commit -m "Document React frontend setup alongside Django API."
```

---

## Spec coverage checklist

| Spec item | Task |
|-----------|------|
| Vite + React in `frontend/`, MUI, Leaflet | 3, 5–7 |
| Remove Django template demo | 2 |
| Vite `/api` proxy | 3 |
| Stacked layout sections | 7 |
| Lat/lng plan + example | 5, 7 |
| Map polyline + stop popups, Esri tiles | 6 |
| Totals + stops list | 5, 7 |
| CSV import + summary + slow-import note | 5, 7 |
| `GET /api/csrf/` + `X-CSRFToken` | 1, 4, 7 |
| Loading/disabled submit + status | 7 |
| README two-process workflow | 8 |
| Delete demo page test; add CSRF test | 1, 2 |
| No new business endpoints | (unchanged APIs) |

---

## Self-review notes

- No TBD/placeholder steps; full component source included.
- CSRF path is `/api/csrf/` consistently.
- Example coords match the previous demo (`Denver → Kansas City`).
- Frontend unit tests intentionally omitted per spec (manual smoke only).
