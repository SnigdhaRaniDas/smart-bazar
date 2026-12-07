const BASE = import.meta.env.VITE_API_BASE || "";

async function get(path, params = {}) {
  const qs = new URLSearchParams(Object.entries(params).filter(([, v]) => v !== "" && v != null));
  const res = await fetch(`${BASE}/api${path}${qs.size ? `?${qs}` : ""}`);
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
  return res.json();
}

// A random id kept on this device, so the server can limit spam without accounts.
function clientId() {
  try {
    let id = localStorage.getItem("clientId");
    if (!id) {
      id = crypto.randomUUID();
      localStorage.setItem("clientId", id);
    }
    return id;
  } catch {
    return crypto.randomUUID();
  }
}

async function upload(path, fields) {
  const form = new FormData();
  for (const [k, v] of Object.entries(fields)) form.append(k, v);
  const res = await fetch(`${BASE}/api${path}`, { method: "POST", headers: { "X-Client-Id": clientId() }, body: form });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(typeof data.detail === "string" ? data.detail : `${res.status} ${res.statusText}`);
  return data;
}

async function post(path, body) {
  const res = await fetch(`${BASE}/api${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-Client-Id": clientId() },
    body: JSON.stringify(body),
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(typeof data.detail === "string" ? data.detail : `${res.status} ${res.statusText}`);
  return data;
}

const realApi = {
  latest: (params) => get("/prices/latest", params),
  history: (slug, params) => get(`/items/${slug}/history`, params),
  markets: () => get("/markets"),
  recommendations: () => get("/recommendations"),
  tips: (slug) => get(`/items/${slug}/tips`),
  nearby: (params) => get("/markets/nearby", params),
  compare: (slug, params) => get(`/compare/${slug}`, params),
  report: (body) => post("/reports", body),
  recognize: (photo) => upload("/recognize", { photo }),
  photoFeedback: (photo, item) => upload("/recognize/feedback", { photo, item }),
};

// The demo build swaps in an in-browser fake API with sample data.
export const api = import.meta.env.VITE_DEMO === "true"
  ? (await import("./demo/demoApi.js")).demoApi
  : realApi;
