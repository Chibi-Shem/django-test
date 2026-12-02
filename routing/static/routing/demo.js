(function () {
  const statusEl = document.getElementById("status");
  const stopsList = document.getElementById("stops-list");
  const importResult = document.getElementById("import-result");

  let map;
  let routeLayer;
  let stopsLayer;

  function setStatus(message, isError) {
    statusEl.textContent = message || "";
    statusEl.classList.toggle("error", Boolean(isError));
  }

  function csrfToken() {
    const input = document.querySelector("[name=csrfmiddlewaretoken]");
    return input ? input.value : "";
  }

  function initMap() {
    map = L.map("map").setView([39.5, -98.35], 4);
    // Esri street tiles work for local demos without an API key.
    // (OSM.org and CARTO public endpoints now block or require keys.)
    L.tileLayer(
      "https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}",
      {
        maxZoom: 19,
        attribution:
          "Tiles &copy; Esri &mdash; Source: Esri, DeLorme, NAVTEQ, USGS, " +
          "Intermap, iPC, NRCAN, Esri Japan, METI, Esri China (Hong Kong), " +
          "Esri (Thailand), TomTom",
      }
    ).addTo(map);
    routeLayer = L.layerGroup().addTo(map);
    stopsLayer = L.layerGroup().addTo(map);
  }

  function fillExample() {
    document.getElementById("start-lat").value = "39.7392";
    document.getElementById("start-lng").value = "-104.9903";
    document.getElementById("finish-lat").value = "39.0997";
    document.getElementById("finish-lng").value = "-94.5786";
    document.getElementById("starting-miles").value = "500";
  }

  function renderTotals(data) {
    document.getElementById("total-distance").textContent =
      `${data.total_distance_miles} mi`;
    document.getElementById("total-gallons").textContent =
      `${data.total_gallons} gal`;
    document.getElementById("total-gallons-bought").textContent =
      `${data.total_gallons_bought} gal`;
    document.getElementById("total-fuel-cost").textContent =
      `$${Number(data.total_fuel_cost).toFixed(2)}`;
  }

  function renderStops(stops) {
    stopsList.innerHTML = "";
    stops.forEach((stop, i) => {
      const li = document.createElement("li");
      li.textContent =
        `${i + 1}. ${stop.name} (${stop.city}, ${stop.state}) — ` +
        `$${stop.price_per_gallon}/gal · ${stop.gallons} gal · $${stop.cost}`;
      stopsList.appendChild(li);
    });
  }

  function drawRoute(data) {
    routeLayer.clearLayers();
    stopsLayer.clearLayers();

    const geo = data.route && data.route.geometry;
    if (geo) {
      const layer = L.geoJSON(geo, {
        style: { color: "#1f5c4a", weight: 4, opacity: 0.9 },
      }).addTo(routeLayer);
      map.fitBounds(layer.getBounds(), { padding: [28, 28] });
    }

    (data.fuel_stops || []).forEach((stop) => {
      const marker = L.marker([stop.location.lat, stop.location.lng]).addTo(stopsLayer);
      marker.bindPopup(
        `<strong>${stop.name}</strong><br>` +
          `${stop.city}, ${stop.state}<br>` +
          `$${stop.price_per_gallon}/gal<br>` +
          `${stop.gallons} gal · $${stop.cost}`
      );
    });
  }

  async function planRoute(event) {
    event.preventDefault();
    setStatus("Planning route…");

    const body = {
      start: {
        lat: Number(document.getElementById("start-lat").value),
        lng: Number(document.getElementById("start-lng").value),
      },
      finish: {
        lat: Number(document.getElementById("finish-lat").value),
        lng: Number(document.getElementById("finish-lng").value),
      },
      starting_miles_to_travel: Number(
        document.getElementById("starting-miles").value || 500
      ),
    };

    try {
      const resp = await fetch("/api/route/", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": csrfToken(),
        },
        body: JSON.stringify(body),
      });
      const data = await resp.json().catch(() => ({}));
      if (!resp.ok) {
        const detail = data.detail || JSON.stringify(data);
        throw new Error(detail);
      }
      renderTotals(data);
      renderStops(data.fuel_stops || []);
      drawRoute(data);
      const n = (data.fuel_stops || []).length;
      const radius = data.corridor_miles != null ? ` · ${data.corridor_miles} mi search radius` : "";
      setStatus(`Route ready · ${n} fuel stop${n === 1 ? "" : "s"}${radius}`);
    } catch (err) {
      setStatus(String(err.message || err), true);
    }
  }

  async function importCsv(event) {
    event.preventDefault();
    const fileInput = document.getElementById("csv-file");
    if (!fileInput.files || !fileInput.files[0]) {
      setStatus("Choose a CSV file first.", true);
      return;
    }

    setStatus("Uploading CSV (may take a while on first import)…");
    importResult.hidden = true;

    const formData = new FormData();
    formData.append("file", fileInput.files[0]);

    try {
      const resp = await fetch("/api/fuel-stations/import/", {
        method: "POST",
        headers: { "X-CSRFToken": csrfToken() },
        body: formData,
      });
      const data = await resp.json().catch(() => ({}));
      if (!resp.ok) {
        const detail = data.detail || JSON.stringify(data);
        throw new Error(detail);
      }
      importResult.textContent = JSON.stringify(data, null, 2);
      importResult.hidden = false;
      setStatus(
        `Import done · ${data.stations_upserted} stations saved` +
          (data.geocode_failed ? ` · ${data.geocode_failed} geocode failures` : "")
      );
    } catch (err) {
      setStatus(String(err.message || err), true);
    }
  }

  document.addEventListener("DOMContentLoaded", () => {
    initMap();
    document.getElementById("route-form").addEventListener("submit", planRoute);
    document.getElementById("import-form").addEventListener("submit", importCsv);
    document.getElementById("fill-example").addEventListener("click", fillExample);
  });
})();
