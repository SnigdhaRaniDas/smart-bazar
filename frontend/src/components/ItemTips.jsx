import { useEffect, useState } from "react";
import { api } from "../api";

export default function ItemTips({ slug, lang, t }) {
  const [tips, setTips] = useState(null);
  useEffect(() => { api.tips(slug).then(setTips).catch(() => setTips(null)); }, [slug]);
  if (!tips) return null;
  const tip = lang === "bn" ? tips.tip_bn : tips.tip_en;
  const note = lang === "bn" ? tips.note_bn : tips.note_en;
  const now = new Date().getMonth() + 1;
  return (
    <section className="tips">
      <h3>{t.tipsTitle}</h3>
      {tip && <p>{tip}</p>}
      {note && <p className="note">{note}</p>}
      {tips.season_months.length > 0 && (
        <div className="months" aria-label={t.seasonMonths}>
          <span className="muted">{t.seasonMonths}:</span>
          {t.months.map((m, i) => (
            <span key={m} className={`m ${tips.season_months.includes(i + 1) ? "on" : ""} ${i + 1 === now ? "now" : ""}`}>{m}</span>
          ))}
        </div>
      )}
    </section>
  );
}
