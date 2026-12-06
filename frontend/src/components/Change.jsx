import { num } from "../i18n";

// For shoppers, a price going up is bad news (red) and going down is good (green).
export default function Change({ pct, label, lang }) {
  if (pct == null) return null;
  const dir = pct > 0 ? "up" : pct < 0 ? "down" : "flat";
  const arrow = { up: "▲", down: "▼", flat: "●" }[dir];
  const value = `${num(Math.abs(pct), lang)}%`;
  return (
    <span className={`change ${dir}`} title={label}>
      {arrow} {value} <small>{label}</small>
    </span>
  );
}
