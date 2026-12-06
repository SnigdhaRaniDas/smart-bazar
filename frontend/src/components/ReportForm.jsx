import { useEffect, useState } from "react";
import { api } from "../api";
import { km } from "../i18n";

export default function ReportForm({ item, me, lang, t, onSent }) {
  const [markets, setMarkets] = useState([]);
  const [market, setMarket] = useState("");
  const [price, setPrice] = useState("");
  const [state, setState] = useState({ busy: false, msg: null, ok: false });

  useEffect(() => {
    api.nearby(me ? { lat: me.lat, lng: me.lng } : {}).then((ms) => {
      setMarkets(ms);
      setMarket((cur) => cur || ms[0]?.slug || "");
    }).catch(() => {});
  }, [me]);

  async function submit(e) {
    e.preventDefault();
    setState({ busy: true, msg: null, ok: false });
    try {
      await api.report({ item: item.slug, market, price: Number(price) });
      setState({ busy: false, msg: t.thanks, ok: true });
      setPrice("");
      onSent?.();
    } catch (err) {
      setState({ busy: false, msg: err.message, ok: false });
    }
  }

  const unit = t.perUnit[item.unit] || item.unit;
  return (
    <form className="report" onSubmit={submit}>
      <h3>{t.report}</h3>
      <p className="muted">{t.reportHelp}</p>
      <label>
        {t.market}
        <select value={market} onChange={(e) => setMarket(e.target.value)} required>
          {markets.map((m) => (
            <option key={m.slug} value={m.slug}>
              {m.name}{m.distance_km != null ? ` (${km(m.distance_km, lang)} ${t.km})` : ""}
            </option>
          ))}
        </select>
      </label>
      <label>
        {t.price} <span className="muted">{unit}</span>
        <input type="number" inputMode="decimal" min="1" step="any" value={price} onChange={(e) => setPrice(e.target.value)} required />
      </label>
      <button type="submit" disabled={state.busy || !market}>{state.busy ? t.sending : t.send}</button>
      {state.msg && <p className={state.ok ? "ok" : "err"} role="status">{state.msg}</p>}
    </form>
  );
}
