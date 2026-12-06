import { lazy, Suspense, useCallback, useEffect, useState } from "react";
import { api } from "../api";
import { fmtDate, km, num } from "../i18n";
import ReportForm from "./ReportForm";

const MarketMap = lazy(() => import("./MarketMap"));
const RADII = [3, 5, 10, null];

function priceText(p, lang) {
  return p.price_min === p.price_max ? `৳${num(p.price_min, lang)}` : `৳${num(p.price_min, lang)}–${num(p.price_max, lang)}`;
}

export default function MarketCompare({ item, lang, t }) {
  const [me, setMe] = useState(null);
  const [locState, setLocState] = useState(null); // null | "busy" | "denied"
  const [radius, setRadius] = useState(null);
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);

  const load = useCallback(() => {
    const params = me ? { lat: me.lat, lng: me.lng, radius_km: radius } : {};
    api.compare(item.slug, params).then(setData).catch(setError);
  }, [item.slug, me, radius]);
  useEffect(load, [load]);

  function locate() {
    const fail = () => {
      // The design preview can't ask for location, so it pretends you are at Karwan Bazar.
      if (import.meta.env.VITE_DEMO === "true") { setMe({ lat: 23.7509, lng: 90.3935 }); setRadius(5); setLocState("demo"); }
      else setLocState("denied");
    };
    if (!navigator.geolocation) return fail();
    setLocState("busy");
    navigator.geolocation.getCurrentPosition(
      (pos) => { setMe({ lat: pos.coords.latitude, lng: pos.coords.longitude }); setLocState(null); setRadius(5); },
      fail,
      { enableHighAccuracy: false, timeout: 10000, maximumAge: 600000 },
    );
  }

  if (error) return <p className="status">{t.error}</p>;
  if (!data) return <p className="status">{t.loading}</p>;
  const ref = data.reference;

  return (
    <section className="compare">
      <h3>{t.compare}</h3>
      <div className="compare-controls">
        <button className="locate" onClick={locate} disabled={locState === "busy"}>
          📍 {locState === "busy" ? t.locating : t.useLocation}
        </button>
        {me && (
          <div className="range-tabs">
            {RADII.map((r) => (
              <button key={r ?? "any"} className={r === radius ? "active" : ""} onClick={() => setRadius(r)}>
                {r ? `${num(r, lang)} ${t.km}` : t.anyDistance}
              </button>
            ))}
          </div>
        )}
      </div>
      {locState === "denied" && <p className="muted">{t.locationDenied}</p>}
      {locState === "demo" && <p className="muted">{t.demoLocation}</p>}
      {ref && <p className="muted">{t.cityAvg}: {priceText(ref, lang)} · {fmtDate(ref.date, lang)}</p>}

      {data.markets.length === 0 ? <p className="status">{t.noMarkets}</p> : (
        <>
          <Suspense fallback={<div className="map" />}>
            <MarketMap markets={data.markets} me={me} lang={lang} t={t} />
          </Suspense>
          <ol className="market-list">
            {data.markets.map((m) => (
              <li key={m.market.slug} className={m.cheapest ? "cheapest" : ""}>
                <div>
                  <div className="name">{m.market.name} {m.cheapest && <span className="badge">{t.cheapest}</span>}</div>
                  <div className="muted">
                    {m.market.distance_km != null && <>{km(m.market.distance_km, lang)} {t.km} · </>}
                    {fmtDate(m.date, lang)} · {m.source === "user" ? `${num(m.reports, lang)} ${t.reports}` : (t.source[m.source] || m.source)}
                  </div>
                </div>
                <div className="right">
                  <div className="price-sm">{priceText(m, lang)}</div>
                  <a className="muted" target="_blank" rel="noreferrer"
                    href={`https://www.google.com/maps/dir/?api=1&destination=${m.market.lat},${m.market.lng}`}>{t.directions} ↗</a>
                </div>
              </li>
            ))}
          </ol>
        </>
      )}
      <ReportForm item={item} me={me} lang={lang} t={t} onSent={load} />
    </section>
  );
}
