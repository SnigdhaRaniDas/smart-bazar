import { useEffect, useState } from "react";
import { Area, ComposedChart, CartesianGrid, Line, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api } from "../api";
import { fmtDate, num } from "../i18n";
import MarketCompare from "./MarketCompare";
import ItemTips from "./ItemTips";

const RANGES = [30, 90, 365];

export default function ItemDetail({ slug, lang, t, onBack }) {
  const [days, setDays] = useState(90);
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    let live = true;
    setError(null);
    api.history(slug, { days })
      .then((d) => live && setData(d))
      .catch((e) => live && setError(e));
    return () => { live = false; };
  }, [slug, days]);

  if (error) return <p className="status">{t.error}</p>;
  if (!data) return <p className="status">{t.loading}</p>;

  const { item, points } = data;
  const last = points[points.length - 1];
  const chart = points.map((p) => ({ date: p.date, range: [p.price_min, p.price_max], mid: (p.price_min + p.price_max) / 2 }));
  const lows = points.map((p) => p.price_min);
  const highs = points.map((p) => p.price_max);

  return (
    <section className="detail">
      <button className="back" onClick={onBack}>{t.back}</button>
      <h2>{lang === "bn" ? item.name_bn : item.name_en} <span className="sub">{lang === "bn" ? item.name_en : item.name_bn}</span></h2>
      {last && (
        <p className="big-price">
          ৳{num(last.price_min, lang)}–{num(last.price_max, lang)} <small>{t.perUnit[item.unit] || item.unit} · {fmtDate(last.date, lang)} · {t.source[last.source] || last.source}</small>
        </p>
      )}
      <ItemTips slug={item.slug} lang={lang} t={t} />
      <div className="range-tabs" role="tablist">
        {RANGES.map((d) => (
          <button key={d} role="tab" aria-selected={d === days} className={d === days ? "active" : ""} onClick={() => setDays(d)}>
            {num(d, lang)} {t.days}
          </button>
        ))}
      </div>
      <h3>{t.trend}</h3>
      {points.length > 1 ? (
        <div className="chart">
          <ResponsiveContainer width="100%" height={280}>
            <ComposedChart data={chart} margin={{ top: 8, right: 8, left: 0, bottom: 0 }}>
              <CartesianGrid stroke="#e7ece9" vertical={false} />
              <XAxis dataKey="date" tickFormatter={(d) => fmtDate(d, lang).replace(/,? \d{4}$/, "")} minTickGap={32} tick={{ fontSize: 12 }} />
              <YAxis width={56} tickFormatter={(v) => `৳${num(v, lang)}`} tick={{ fontSize: 12 }} domain={["auto", "auto"]} />
              <Tooltip
                formatter={(v, name) => name === "range" ? [`৳${num(v[0], lang)}–${num(v[1], lang)}`, `${t.low}–${t.high}`] : [`৳${num(v, lang)}`, "≈"]}
                labelFormatter={(d) => fmtDate(d, lang)}
              />
              <Area type="monotone" dataKey="range" stroke="none" fill="#14804a" fillOpacity={0.15} />
              <Line type="monotone" dataKey="mid" stroke="#14804a" strokeWidth={2} dot={false} />
            </ComposedChart>
          </ResponsiveContainer>
          <p className="minmax">
            {t.low}: ৳{num(Math.min(...lows), lang)} · {t.high}: ৳{num(Math.max(...highs), lang)}
          </p>
        </div>
      ) : (
        <p className="status">{t.empty}</p>
      )}
      <MarketCompare item={item} lang={lang} t={t} />
    </section>
  );
}
