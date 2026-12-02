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
