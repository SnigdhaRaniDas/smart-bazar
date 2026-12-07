import { useEffect, useState } from "react";
import { api } from "../api";
import { num } from "../i18n";

function Row({ title, help, rows, kind, lang, t, onOpen }) {
  if (!rows?.length) return null;
  return (
    <section className={`rec rec-${kind}`}>
      <h2>{title} <small>{help}</small></h2>
      <div className="rec-strip">
        {rows.map((r) => (
          <button key={r.item.slug} className="rec-card" onClick={() => onOpen(r.item.slug)}>
            <span className="name">{lang === "bn" ? r.item.name_bn : r.item.name_en}</span>
            <span className="price-sm">৳{num(r.price_min, lang)}–{num(r.price_max, lang)}</span>
            {kind === "good" && <span className="change down">▼ {num(r.below_avg_pct, lang)}% {t.belowAvg}</span>}
            {kind === "rising" && <span className="change up">▲ {num(r.change_week_pct, lang)}% {t.week}</span>}
            {kind !== "season" && r.in_season && <span className="badge">{t.seasonBadge}</span>}
          </button>
        ))}
      </div>
    </section>
  );
}

export default function Recommendations({ lang, t, onOpen }) {
  const [data, setData] = useState(null);
  useEffect(() => { api.recommendations().then(setData).catch(() => setData(null)); }, []);
  if (!data) return null;
  const props = { lang, t, onOpen };
  return (
    <div className="recs">
      <Row title={t.goodBuys} help={t.goodBuysHelp} rows={data.good_buys} kind="good" {...props} />
      <Row title={t.inSeason} help={t.inSeasonHelp} rows={data.in_season} kind="season" {...props} />
      <Row title={t.rising} help={t.risingHelp} rows={data.rising} kind="rising" {...props} />
    </div>
  );
}
