"""Weekly recommendations: good buys, prices to watch and seasonal picks."""

from datetime import date, timedelta
from statistics import mean

from sqlalchemy import select

from .knowledge import in_season
from .models import Item, Market
from .prices import daily_series, mid, pct_change

GOOD_BUY_BELOW_AVG = 5.0  # % below the 30-day average to count as a good buy
RISING_WEEK = 10.0  # % up in a week to count as "rising"


def recommendations(db, market_slug: str = "tcb-dhaka", today: date | None = None, limit: int = 6):
    today = today or date.today()
    market = db.scalar(select(Market).where(Market.slug == market_slug))
    items = {i.id: i for i in db.scalars(select(Item))}
    series = daily_series(db, market, None, today - timedelta(days=45)) if market else {}

    good, rising, seasonal = [], [], []
    for item_id, s in series.items():
        item = items[item_id]
        last = s[-1]
        if (today - last.date).days > 7:
            continue  # too old to recommend from
        month = [mid(r) for r in s if r.date > last.date - timedelta(days=30)]
        avg = mean(month) if month else mid(last)
        below = round((avg - mid(last)) / avg * 100, 1) if avg else 0.0
        week = pct_change(s, 7)
        seasonal_now = in_season(item.slug, today.month)
        entry = {"item": item, "record": last, "below_avg_pct": below, "change_week_pct": week, "in_season": seasonal_now}
        if below >= GOOD_BUY_BELOW_AVG:
            good.append(entry)
        if week is not None and week >= RISING_WEEK:
            rising.append(entry)
        if seasonal_now:
            seasonal.append(entry)

    good.sort(key=lambda e: (-(e["below_avg_pct"] + (3 if e["in_season"] else 0))))
    rising.sort(key=lambda e: -e["change_week_pct"])
    seasonal.sort(key=lambda e: -e["below_avg_pct"])
    return {"good_buys": good[:limit], "rising": rising[:limit], "in_season": seasonal[:limit]}
