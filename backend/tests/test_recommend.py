from datetime import date, timedelta

from fastapi.testclient import TestClient

from app.catalog import ITEMS
from app.collector.common import ParsedPrice, save_prices
from app.knowledge import SEASONS, TIPS, tips_for
from app.recommend import recommendations


def test_every_item_has_tips_and_valid_seasons():
    for slug, *_ in ITEMS:
        bn, en = TIPS[slug]
        assert bn and en
    assert all(1 <= m <= 12 for months in SEASONS.values() for m in months)
    assert tips_for("hilsa")["note_en"]


def test_good_buys_and_rising(db):
    today = date(2026, 12, 7)  # December: cauliflower is in season
    for back in range(30, 0, -1):
        d = today - timedelta(days=back)
        save_prices(db, [ParsedPrice("cauliflower", 50, 60), ParsedPrice("tomato", 80, 90), ParsedPrice("rui", 350, 400)],
                    d, "tcb-dhaka", "tcb")
    save_prices(db, [ParsedPrice("cauliflower", 35, 45),   # well below usual: good buy
                     ParsedPrice("tomato", 100, 110),      # +23% this week: rising
                     ParsedPrice("rui", 350, 400)], today, "tcb-dhaka", "tcb")
    rec = recommendations(db, today=today)
    assert [e["item"].slug for e in rec["good_buys"]] == ["cauliflower"]
    assert rec["good_buys"][0]["in_season"] is True
    assert [e["item"].slug for e in rec["rising"]] == ["tomato"]
    assert "rui" not in [e["item"].slug for e in rec["in_season"]]


def test_endpoints(db):
    save_prices(db, [ParsedPrice("potato", 50, 55)], date.today(), "tcb-dhaka", "tcb")
    from app.main import app
    with TestClient(app) as c:
        body = c.get("/api/recommendations").json()
        assert set(body) == {"good_buys", "rising", "in_season"}
        tips = c.get("/api/items/potato/tips").json()
        assert tips["tip_bn"] and 1 in tips["season_months"]
        assert c.get("/api/items/nope/tips").status_code == 404


def test_daily_schedule():
    from datetime import datetime

    from app.collector.daily import DHAKA, seconds_until_next_run

    assert seconds_until_next_run(datetime(2026, 12, 7, 13, 0, tzinfo=DHAKA)) == 3600
    assert seconds_until_next_run(datetime(2026, 12, 7, 15, 0, tzinfo=DHAKA)) == 23 * 3600
