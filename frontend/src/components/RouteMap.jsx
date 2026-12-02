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
