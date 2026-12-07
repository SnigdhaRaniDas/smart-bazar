// In-browser stand-in for the API, used by the demo build (VITE_DEMO=true) so the
// design can be previewed without a server. Prices are generated sample data.
import catalog from "./catalog.json";

const DAY = 86400000;
const today = new Date(new Date().toDateString());
const iso = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;

function rng(seed) {
  let s = seed >>> 0;
  return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
}
const hash = (str) => [...str].reduce((h, c) => (h * 31 + c.charCodeAt(0)) >>> 0, 7);

// 365 days of city-average prices per item.
const history = {};
for (const item of catalog.items) {
  const r = rng(hash(item.slug));
  const base = catalog.base[item.slug];
  const phase = r() * Math.PI * 2;
  history[item.slug] = [];
  for (let back = 365; back >= 0; back--) {
    const mid = base * (1 + 0.15 * Math.sin((2 * Math.PI * back) / 60 + phase)) * (0.97 + r() * 0.06);
    history[item.slug].push({ date: iso(new Date(today - back * DAY)), price_min: Math.round(mid * 0.92), price_max: Math.round(mid * 1.08), source: "sample" });
  }
}

const reports = []; // { item, market, price }

function km(a, b, c, d) {
  const rad = Math.PI / 180, x = Math.sin(((c - a) * rad) / 2) ** 2 + Math.cos(a * rad) * Math.cos(c * rad) * Math.sin(((d - b) * rad) / 2) ** 2;
  return Math.round(2 * 6371 * Math.asin(Math.sqrt(x)) * 100) / 100;
}
const withDist = (m, p) => ({ ...m, distance_km: p.lat != null ? km(+p.lat, +p.lng, m.lat, m.lng) : null });
const mid = (p) => (p.price_min + p.price_max) / 2;
const pct = (s, back) => {
  const a = s[s.length - 1], b = s[s.length - 1 - back];
  return b ? Math.round(((mid(a) - mid(b)) / mid(b)) * 1000) / 10 : null;
};
const items = (p) => catalog.items.filter((i) =>
  (!p.category || i.category === p.category) &&
  (!p.q || [i.name_en.toLowerCase(), i.name_bn, i.slug].some((n) => n.includes(p.q.toLowerCase()))));
const wait = (v) => new Promise((res) => setTimeout(() => res(structuredClone(v)), 150));

export const demoApi = {
  latest: (p = {}) => wait(items(p).map((item) => {
    const s = history[item.slug], last = s[s.length - 1];
    return { item, ...last, change_week_pct: pct(s, 7), change_month_pct: pct(s, 30) };
  })),
  history: (slug, p = {}) => {
    const item = catalog.items.find((i) => i.slug === slug);
    if (!item) return Promise.reject(new Error("404"));
    return wait({ item, market: catalog.markets[0], points: history[slug].slice(-(+p.days || 90) - 1) });
  },
  markets: () => wait(catalog.markets),
  tips: (slug) => wait(catalog.tips[slug]),
  recommendations: () => {
    const month = today.getMonth() + 1;
    const rows = catalog.items.map((item) => {
      const s = history[item.slug], last = s[s.length - 1], month30 = s.slice(-30).map(mid);
      const avg = month30.reduce((a, b) => a + b, 0) / month30.length;
      return { item, ...last, below_avg_pct: Math.round(((avg - mid(last)) / avg) * 1000) / 10,
        change_week_pct: pct(s, 7), in_season: catalog.tips[item.slug].season_months.includes(month) };
    });
    return wait({
      good_buys: rows.filter((r) => r.below_avg_pct >= 5).sort((a, b) => b.below_avg_pct - a.below_avg_pct).slice(0, 6),
      rising: rows.filter((r) => (r.change_week_pct ?? 0) >= 10).sort((a, b) => b.change_week_pct - a.change_week_pct).slice(0, 6),
      in_season: rows.filter((r) => r.in_season).sort((a, b) => b.below_avg_pct - a.below_avg_pct).slice(0, 6),
    });
  },
  nearby: (p = {}) => wait(catalog.markets.filter((m) => m.kind === "market").map((m) => withDist(m, p))
    .sort((a, b) => (a.distance_km ?? 0) - (b.distance_km ?? 0))),
  compare: (slug, p = {}) => {
    const item = catalog.items.find((i) => i.slug === slug);
    const s = history[slug], last = s[s.length - 1];
    const markets = catalog.markets.filter((m) => m.kind === "market").map((m) => {
      const mine = reports.filter((r) => r.item === slug && r.market === m.slug).map((r) => r.price);
      if (mine.length) {
        const sorted = [...mine].sort((a, b) => a - b), med = sorted[Math.floor(sorted.length / 2)];
        return { market: withDist(m, p), price_min: med, price_max: med, date: last.date, source: "user", reports: mine.length, cheapest: false };
      }
      const f = 0.85 + rng(hash(slug + m.slug))() * 0.3;
      return { market: withDist(m, p), price_min: Math.round(mid(last) * f * 0.95), price_max: Math.round(mid(last) * f * 1.05), date: last.date, source: "sample", reports: 0, cheapest: false };
    }).filter((x) => !p.radius_km || x.market.distance_km == null || x.market.distance_km <= p.radius_km)
      .sort((a, b) => mid(a) - mid(b));
    if (markets[0]) markets[0].cheapest = true;
    return wait({ item, reference: { market: withDist(catalog.markets[0], p), ...last, reports: 0, cheapest: false }, markets });
  },
  // The preview has no model, so it does not guess: it says so and lets the user pick.
  recognize: () => new Promise((res) => setTimeout(() => res({ backend: "demo", guesses: [] }), 600)),
  photoFeedback: () => wait({ ok: true }),
  report: ({ item, market, price }) => {
    const s = history[item], ref = mid(s[s.length - 1]);
    if (price < ref * 0.3 || price > ref * 3) return Promise.reject(new Error(`That price looks unusual (city average is about ৳${Math.round(ref)}). Please check the price and unit.`));
    reports.push({ item, market, price });
    return wait({ ok: true, message: "Thanks! Your price was added." });
  },
};
