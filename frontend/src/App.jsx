import { lazy, Suspense, useEffect, useMemo, useState } from "react";
import { api } from "./api";
import { TEXT, fmtDate } from "./i18n";
import PriceCard from "./components/PriceCard";
import PhotoSearch from "./components/PhotoSearch";
import Recommendations from "./components/Recommendations";
// The chart library is large, so the detail page loads only when opened.
const ItemDetail = lazy(() => import("./components/ItemDetail"));

const CATEGORIES = ["", "vegetable", "fish", "other"];

function useHashItem() {
  // #item-potato opens an item, so links can be shared and the back button works.
  const read = () => (window.location.hash.match(/^#item-([\w-]+)/) || [])[1] || null;
  const [slug, setSlug] = useState(read);
  useEffect(() => {
    const on = () => setSlug(read());
    window.addEventListener("hashchange", on);
    return () => window.removeEventListener("hashchange", on);
  }, []);
  const open = (s) => { window.location.hash = s ? `item-${s}` : ""; };
  return [slug, open];
}

export default function App() {
  const [lang, setLang] = useState(() => { try { return localStorage.getItem("lang") || "bn"; } catch { return "bn"; } });
  const [category, setCategory] = useState("");
  const [query, setQuery] = useState("");
  const [rows, setRows] = useState(null);
  const [error, setError] = useState(null);
  const [slug, openItem] = useHashItem();
  const t = TEXT[lang];

  useEffect(() => { try { localStorage.setItem("lang", lang); } catch { /* storage blocked */ } document.documentElement.lang = lang; }, [lang]);

  useEffect(() => {
    let live = true;
    setError(null);
    const timer = setTimeout(() => {
      api.latest({ category, q: query.trim() })
        .then((d) => live && setRows(d))
        .catch((e) => live && setError(e));
    }, 200);
    return () => { live = false; clearTimeout(timer); };
  }, [category, query]);

  const lastDate = useMemo(() => rows?.reduce((m, r) => (r.date > m ? r.date : m), ""), [rows]);
  const hasSample = rows?.some((r) => r.source === "sample");

  return (
    <div className="app">
      {import.meta.env.VITE_DEMO === "true" && <p className="demo-banner">{t.demoBanner}</p>}
      <header>
        <div>
          <h1>{t.title}</h1>
          <p className="tagline">{t.tagline}</p>
        </div>
        <button className="lang" onClick={() => setLang(lang === "bn" ? "en" : "bn")}>
          {lang === "bn" ? "English" : "বাংলা"}
        </button>
      </header>

      {slug ? (
        <Suspense fallback={<p className="status">{t.loading}</p>}>
          <ItemDetail slug={slug} lang={lang} t={t} onBack={() => openItem(null)} />
        </Suspense>
      ) : (
        <main>
          <PhotoSearch lang={lang} t={t} onOpen={openItem} />
          <input className="search" type="search" placeholder={t.search} value={query} onChange={(e) => setQuery(e.target.value)} />
          {!query.trim() && !category && <Recommendations lang={lang} t={t} onOpen={openItem} />}
          <nav className="tabs">
            {CATEGORIES.map((c) => (
              <button key={c || "all"} className={c === category ? "active" : ""} onClick={() => setCategory(c)}>
                {t[c || "all"]}
              </button>
            ))}
          </nav>
          {lastDate && <p className="updated">{t.updated}: {fmtDate(lastDate, lang)}</p>}
          {hasSample && import.meta.env.VITE_DEMO !== "true" && <p className="sample-note"><strong>{t.sample}.</strong> {t.sampleNote}</p>}
          {error ? <p className="status">{t.error}</p>
            : !rows ? <p className="status">{t.loading}</p>
            : rows.length === 0 ? <p className="status">{t.empty}</p>
            : (
              <div className="grid">
                {rows.map((r) => <PriceCard key={r.item.slug} row={r} lang={lang} t={t} onOpen={openItem} />)}
              </div>
            )}
        </main>
      )}
      <footer>Smart Bazar · {lang === "bn" ? "দামের উৎস: টিসিবি (ঢাকা)" : "Price source: TCB (Dhaka)"}</footer>
    </div>
  );
}
