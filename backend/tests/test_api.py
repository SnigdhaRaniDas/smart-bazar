from datetime import date, timedelta

from fastapi.testclient import TestClient

from app.collector.common import ParsedPrice, save_prices
from app.collector.csv_import import import_csv
from app.collector.sample import generate


def client():
    from app.main import app
    return TestClient(app)


def test_latest_prices_and_changes(db):
    today = date.today()
    save_prices(db, [ParsedPrice("potato", 40, 50)], today - timedelta(days=7), "tcb-dhaka", "tcb")
    save_prices(db, [ParsedPrice("potato", 50, 60)], today, "tcb-dhaka", "tcb")
    # A sample row on the same day must not override the real TCB price.
    save_prices(db, [ParsedPrice("potato", 999, 999)], today, "tcb-dhaka", "sample")
    with client() as c:
        rows = c.get("/api/prices/latest", params={"category": "vegetable"}).json()
    potato = next(r for r in rows if r["item"]["slug"] == "potato")
    assert (potato["price_min"], potato["price_max"], potato["source"]) == (50, 60, "tcb")
    assert potato["change_week_pct"] == 22.2  # mid 45 -> 55


def test_history_search_and_errors(db):
    generate(db, days=30)
    with client() as c:
        h = c.get("/api/items/hilsa/history", params={"days": 30}).json()
        assert len(h["points"]) == 31 and h["item"]["name_bn"] == "ইলিশ"
        assert [r["item"]["slug"] for r in c.get("/api/prices/latest", params={"q": "ইলিশ"}).json()] == ["hilsa"]
        assert c.get("/api/items/nope/history").status_code == 404
        assert c.get("/api/prices/latest", params={"category": "toys"}).status_code == 422
        assert c.get("/api/meta").json()["sources"]["sample"]["records"] > 0


def test_csv_import(db, tmp_path):
    f = tmp_path / "p.csv"
    f.write_text("date,item,price_min,price_max,market\n2026-12-01,আলু,৫০,৫৫,karwan-bazar\n2026-12-01,rui,350,400,\n2026-12-01,unknown,1,2,\n", encoding="utf-8")
    n, skipped = import_csv(db, f, "tcb-dhaka")
    assert n == 2 and len(skipped) == 1
