import { MapContainer, TileLayer, CircleMarker, Popup } from "react-leaflet";
import "leaflet/dist/leaflet.css";
import { num } from "../i18n";

// OpenStreetMap tiles. For heavy traffic, switch to a paid tile provider (OSM's usage policy).
export default function MarketMap({ markets, me, lang, t }) {
  const center = me ? [me.lat, me.lng] : [23.7806, 90.4]; // Dhaka
  return (
    <>
    {import.meta.env.VITE_DEMO === "true" && <p className="muted">{t.demoMap}</p>}
    <MapContainer center={center} zoom={12} scrollWheelZoom={false} className="map">
      <TileLayer attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>' url="https://tile.openstreetmap.org/{z}/{x}/{y}.png" />
      {me && <CircleMarker center={[me.lat, me.lng]} radius={7} pathOptions={{ color: "#2b7bb9", fillOpacity: 0.9 }} />}
      {markets.filter((m) => m.market.lat != null).map((m) => (
        <CircleMarker key={m.market.slug} center={[m.market.lat, m.market.lng]} radius={m.cheapest ? 11 : 8}
          pathOptions={{ color: m.cheapest ? "#14804a" : "#5f6d65", fillOpacity: 0.7 }}>
          <Popup>
            <strong>{m.market.name}</strong><br />৳{num(m.price_min, lang)}–{num(m.price_max, lang)}
            {m.cheapest && <><br />{t.cheapest}</>}
          </Popup>
        </CircleMarker>
      ))}
    </MapContainer>
    </>
  );
}
