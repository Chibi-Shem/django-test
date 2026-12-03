import Button from "@mui/material/Button";
import CircularProgress from "@mui/material/CircularProgress";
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
            slotProps={{ htmlInput: { step: "any" } }}
          />
          <TextField
            label="Start lng"
            type="number"
            value={values.startLng}
            onChange={(e) => onChange({ startLng: e.target.value })}
            required
            fullWidth
            slotProps={{ htmlInput: { step: "any" } }}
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
            slotProps={{ htmlInput: { step: "any" } }}
          />
          <TextField
            label="Finish lng"
            type="number"
            value={values.finishLng}
            onChange={(e) => onChange({ finishLng: e.target.value })}
            required
            fullWidth
            slotProps={{ htmlInput: { step: "any" } }}
          />
        </Stack>
        <TextField
          label="Starting miles to travel"
          type="number"
          value={values.startingMiles}
          onChange={(e) => onChange({ startingMiles: e.target.value })}
          fullWidth
          slotProps={{ htmlInput: { min: 0, max: 500, step: "any" } }}
        />
        <Stack direction="row" spacing={1} alignItems="center">
          <Button
            type="submit"
            variant="contained"
            disabled={loading}
            startIcon={
              loading ? <CircularProgress size={16} color="inherit" /> : null
            }
          >
            {loading ? "Planning…" : "Plan route"}
          </Button>
          <Button
            type="button"
            variant="outlined"
            onClick={onFillExample}
            disabled={loading}
          >
            Fill example
          </Button>
        </Stack>
      </Stack>
    </form>
  );
}

export { EXAMPLE };
