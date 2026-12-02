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
