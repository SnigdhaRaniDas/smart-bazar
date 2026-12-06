import Change from "./Change";
import { num } from "../i18n";

export default function PriceCard({ row, lang, t, onOpen }) {
  const { item } = row;
  const name = lang === "bn" ? item.name_bn : item.name_en;
  const other = lang === "bn" ? item.name_en : item.name_bn;
  const price = row.price_min === row.price_max
    ? `৳${num(row.price_min, lang)}`
    : `৳${num(row.price_min, lang)}–${num(row.price_max, lang)}`;
  return (
    <button className="card" onClick={() => onOpen(item.slug)}>
      <div className="card-head">
        <span className={`dot ${item.category}`} aria-hidden />
        <div>
          <div className="name">{name}</div>
          <div className="sub">{other}</div>
        </div>
      </div>
      <div className="price">{price}</div>
      <div className="unit">{t.perUnit[item.unit] || item.unit}</div>
      <div className="changes">
        <Change pct={row.change_week_pct} label={t.week} lang={lang} />
        <Change pct={row.change_month_pct} label={t.month} lang={lang} />
      </div>
    </button>
  );
}
