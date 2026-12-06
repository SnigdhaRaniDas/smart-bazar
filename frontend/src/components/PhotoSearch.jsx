import { useEffect, useRef, useState } from "react";
import { api } from "../api";
import { num } from "../i18n";

const DEMO = import.meta.env.VITE_DEMO === "true";

export default function PhotoSearch({ lang, t, onOpen }) {
  const input = useRef(null);
  const [photo, setPhoto] = useState(null); // File
  const [preview, setPreview] = useState(null);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [items, setItems] = useState([]);
  const [fb, setFb] = useState(null); // null | "sent"

  useEffect(() => () => preview && URL.revokeObjectURL(preview), [preview]);

  async function choose(e) {
    const file = e.target.files?.[0];
    e.target.value = "";
    if (!file) return;
    setPhoto(file); setPreview(URL.createObjectURL(file)); setResult(null); setError(null); setFb(null);
    try {
      setResult(await api.recognize(file));
      if (!items.length) api.latest({}).then((rows) => setItems(rows.map((r) => r.item))).catch(() => {});
    } catch (err) {
      setError(err.message);
    }
  }

  async function confirm(slug) {
    if (!slug) return;
    try { await api.photoFeedback(photo, slug); setFb("sent"); } catch (err) { setError(err.message); }
  }

  const name = (item) => (lang === "bn" ? item.name_bn : item.name_en);
  const top = result?.guesses?.find((g) => g.item);
  const unsure = result && (!result.guesses[0]?.item || result.guesses[0].confidence < 0.4);

  return (
    <section className="photo">
      <button className="photo-btn" onClick={() => input.current?.click()}>
        <svg viewBox="0 0 24 24" width="22" height="22" aria-hidden><path fill="currentColor" d="M9 3 7.2 5H4a2 2 0 0 0-2 2v11a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-3.2L15 3H9Zm3 5a5 5 0 1 1 0 10 5 5 0 0 1 0-10Zm0 2a3 3 0 1 0 0 6 3 3 0 0 0 0-6Z"/></svg>
        <span><strong>{photo ? t.retake : t.photoSearch}</strong>{!photo && <small>{t.photoHelp}</small>}</span>
      </button>
      <input ref={input} type="file" accept="image/*" capture="environment" hidden onChange={choose} />

      {photo && (
        <div className="photo-result">
          <img src={preview} alt="" />
          <div className="photo-body">
            {error ? <p className="err">{error}</p>
              : !result ? <p className="muted">{t.recognizing}</p>
              : (
                <>
                  {DEMO && <p className="muted">{t.demoPhoto}</p>}
                  {unsure && <p className="muted">{t.notSure}</p>}
                  <ol className="guesses">
                    {result.guesses.filter((g) => g.item).map((g, i) => (
                      <li key={g.item.slug} className={i === 0 && !unsure ? "best" : ""}>
                        <button onClick={() => onOpen(g.item.slug)}>
                          <span className="name">{name(g.item)}</span>
                          <span className="muted"> {num(g.confidence * 100, lang)}% {t.sure}</span>
                          {g.price && <span className="price-sm">৳{num(g.price.price_min, lang)}–{num(g.price.price_max, lang)}</span>}
                        </button>
                      </li>
                    ))}
                  </ol>
                  {fb === "sent" ? <p className="ok">{t.thanksPhoto}</p> : (
                    <div className="feedback">
                      <span>{t.isItRight}</span>
                      {top && <button onClick={() => confirm(top.item.slug)}>{t.yes}</button>}
                      <select defaultValue="" onChange={(e) => confirm(e.target.value)} aria-label={t.wrongPick}>
                        <option value="" disabled>{t.wrongPick}</option>
                        {items.map((it) => <option key={it.slug} value={it.slug}>{name(it)}</option>)}
                      </select>
                      <small className="muted">{t.shareNote}</small>
                    </div>
                  )}
                </>
              )}
            <button className="link" onClick={() => { setPhoto(null); setResult(null); }}>{t.close}</button>
          </div>
        </div>
      )}
    </section>
  );
}
