import Button from "@mui/material/Button";
import CircularProgress from "@mui/material/CircularProgress";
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
    <Stack
      spacing={2}
      component="form"
      onSubmit={(e) => {
        e.preventDefault();
        onSubmit();
      }}
    >
      <Typography variant="body2" color="text.secondary">
        Every upload replaces all stations. First import can be slow (address lookups).
      </Typography>
      <Button variant="outlined" component="label" disabled={loading}>
        Choose CSV
        <input
          type="file"
          accept=".csv,text/csv"
          hidden
          disabled={loading}
          onChange={(e) => onFileChange(e.target.files?.[0] || null)}
        />
      </Button>
      <Typography variant="body2">{file ? file.name : "No file selected"}</Typography>
      <Button
        type="submit"
        variant="contained"
        disabled={loading || !file}
        startIcon={
          loading ? <CircularProgress size={16} color="inherit" /> : null
        }
      >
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
