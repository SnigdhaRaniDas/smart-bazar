from datetime import date, timedelta

from fastapi.testclient import TestClient

from app.collector.common import ParsedPrice, save_prices
from app.geo import haversine_km

HDR = {"X-Client-Id": "device-123456"}


def client():
    from app.main import app
    return TestClient(app)


def test_haversine_karwan_to_mohammadpur():
    # Karwan Bazar to Mohammadpur Krishi Market is roughly 4 km.
    assert 3.5 < haversine_km(23.7509, 90.3935, 23.7664, 90.3575) < 4.5


def test_nearby_sorted_by_distance(db):
    with client() as c:
        rows = c.get("/api/markets/nearby", params={"lat": 23.7509, "lng": 90.3935}).json()
    assert rows[0]["slug"] == "karwan-bazar" and rows[0]["distance_km"] == 0
    assert all(r["kind"] == "market" for r in rows)
    assert [r["distance_km"] for r in rows] == sorted(r["distance_km"] for r in rows)


def test_compare_mixes_official_and_reports(db):
    today = date.today()
    save_prices(db, [ParsedPrice("potato", 50, 60)], today, "tcb-dhaka", "tcb")
    save_prices(db, [ParsedPrice("potato", 48, 52)], today - timedelta(days=1), "karwan-bazar", "csv")
    with client() as c:
        for i, p in enumerate([40, 42, 44, 46]):
            r = c.post("/api/reports", json={"item": "potato", "market": "hatirpool", "price": p},
                       headers={"X-Client-Id": f"device-{i:08d}"})
            assert r.status_code == 200, r.text
        res = c.get("/api/compare/potato", params={"lat": 23.74, "lng": 90.392}).json()
    assert res["reference"]["market"]["slug"] == "tcb-dhaka"
    first, second = res["markets"][:2]
    assert first["market"]["slug"] == "hatirpool" and first["cheapest"] and first["source"] == "user"
    assert first["reports"] == 4 and 40 <= first["price_min"] <= first["price_max"] <= 46
    assert second["market"]["slug"] == "karwan-bazar" and second["source"] == "csv"


def test_radius_filter(db):
    today = date.today()
    save_prices(db, [ParsedPrice("rui", 350, 400)], today, "uttara-rajlakshmi", "csv")
    save_prices(db, [ParsedPrice("rui", 360, 410)], today, "karwan-bazar", "csv")
    with client() as c:
        res = c.get("/api/compare/rui", params={"lat": 23.7509, "lng": 90.3935, "radius_km": 5}).json()
    assert [m["market"]["slug"] for m in res["markets"]] == ["karwan-bazar"]


def test_report_validation(db):
    save_prices(db, [ParsedPrice("hilsa", 1200, 1400)], date.today(), "tcb-dhaka", "tcb")
    with client() as c:
        post = lambda body, h=HDR: c.post("/api/reports", json=body, headers=h)  # noqa: E731
        assert post({"item": "hilsa", "market": "karwan-bazar", "price": 50}).status_code == 422  # implausible
        assert post({"item": "hilsa", "market": "tcb-dhaka", "price": 1300}).status_code == 422  # not a real market
        assert post({"item": "hilsa", "market": "karwan-bazar", "price": 1300}, {}).status_code == 422  # no device id
        assert post({"item": "nope", "market": "karwan-bazar", "price": 1300}).status_code == 404
        assert post({"item": "hilsa", "market": "karwan-bazar", "price": 1300}).status_code == 200
        # Same device, same day: the report is updated, not duplicated.
        assert post({"item": "hilsa", "market": "karwan-bazar", "price": 1350}).status_code == 200
        res = c.get("/api/compare/hilsa").json()
    km = next(m for m in res["markets"] if m["market"]["slug"] == "karwan-bazar")
    assert km["reports"] == 1 and km["price_min"] == 1350
