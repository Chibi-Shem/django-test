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
import PlanTripForm, {
  EXAMPLE_COORDS,
  EXAMPLE_TEXT,
} from "./components/PlanTripForm";
import RouteMap from "./components/RouteMap";
import TripTotals from "./components/TripTotals";
import ImportStations from "./components/ImportStations";

const initialForm = {
  startQuery: "",
  finishQuery: "",
  startLat: "",
  startLng: "",
  finishLat: "",
  finishLng: "",
  startingMiles: "500",
};

export default function App() {
  const [form, setForm] = useState(initialForm);
  const [locationMode, setLocationMode] = useState("text");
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
      const start =
        locationMode === "text"
          ? { query: form.startQuery.trim() }
          : { lat: Number(form.startLat), lng: Number(form.startLng) };
      const finish =
        locationMode === "text"
          ? { query: form.finishQuery.trim() }
          : { lat: Number(form.finishLat), lng: Number(form.finishLng) };
      const data = await planRoute({
        start,
        finish,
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
            locationMode={locationMode}
            onLocationModeChange={setLocationMode}
            onChange={patchForm}
            onSubmit={handlePlan}
            loading={planning}
            onFillExample={() =>
              setForm((prev) => ({
                ...prev,
                ...(locationMode === "text" ? EXAMPLE_TEXT : EXAMPLE_COORDS),
              }))
            }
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
