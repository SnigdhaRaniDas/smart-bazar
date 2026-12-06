"""Compare one item's price across markets, combining official data and user reports."""

from datetime import date, timedelta
from statistics import median, quantiles

from sqlalchemy import func, select

from .geo import haversine_km
from .models import Item, Market, PriceRecord, PriceReport
from .prices import SOURCE_RANK
from .schemas import Comparison, ItemOut, MarketNearby, MarketOut, MarketPrice

OFFICIAL_MAX_AGE = 14  # days: older official prices are not shown
REPORT_WINDOW = 3  # days of user reports pooled into one price
MAX_REPORTS_PER_DAY = 50  # per device
PLAUSIBLE_RANGE = (0.3, 3.0)  # a report must be within this factor of the reference price


def nearby(market: Market, lat: float | None, lng: float | None) -> MarketNearby:
    dist = None
    if lat is not None and lng is not None and market.lat is not None and market.lng is not None:
        dist = round(haversine_km(lat, lng, market.lat, market.lng), 2)
    return MarketNearby(**MarketOut.model_validate(market).model_dump(), distance_km=dist)


def latest_official(db, item_id: int, market_id: int, since: date) -> PriceRecord | None:
    rows = db.scalars(
        select(PriceRecord).where(PriceRecord.item_id == item_id, PriceRecord.market_id == market_id, PriceRecord.date >= since)
    ).all()
    if not rows:
        return None
    return max(rows, key=lambda r: (r.date, -SOURCE_RANK.get(r.source, 5)))


def pooled_reports(db, item_id: int, market_id: int, today: date) -> tuple[date, float, float, int] | None:
    """Pool recent user reports into (newest date, low, high, count). Low/high are the
    25th/75th percentiles when there are enough reports, so one odd report can't skew it."""
    rows = db.execute(
        select(PriceReport.date, PriceReport.price).where(
            PriceReport.item_id == item_id, PriceReport.market_id == market_id,
            PriceReport.date > today - timedelta(days=REPORT_WINDOW),
        )
    ).all()
    if not rows:
        return None
    prices = sorted(p for _d, p in rows)
    if len(prices) >= 4:
        q1, _q2, q3 = quantiles(prices, n=4)
        lo, hi = q1, q3
    else:
        lo = hi = median(prices)
    return max(d for d, _p in rows), round(lo), round(hi), len(prices)


def reference_price(db, item: Item, today: date) -> float | None:
    """Mid price from the newest city-average record, used to sanity-check reports."""
    avg_ids = [m.id for m in db.scalars(select(Market).where(Market.kind == "average"))]
    if not avg_ids:
        return None
    rec = db.scalars(
        select(PriceRecord).where(PriceRecord.item_id == item.id, PriceRecord.market_id.in_(avg_ids),
                                  PriceRecord.date >= today - timedelta(days=30))
        .order_by(PriceRecord.date.desc())
    ).first()
    return (rec.price_min + rec.price_max) / 2 if rec else None


def compare(db, item: Item, lat: float | None, lng: float | None, radius_km: float | None) -> Comparison:
    today = date.today()
    since = today - timedelta(days=OFFICIAL_MAX_AGE)
    reference = None
    results: list[MarketPrice] = []
    for m in db.scalars(select(Market)):
        info = nearby(m, lat, lng)
        if m.kind == "market" and radius_km and info.distance_km is not None and info.distance_km > radius_km:
            continue
        official = latest_official(db, item.id, m.id, since)
        reports = pooled_reports(db, item.id, m.id, today) if m.kind == "market" else None
        if reports and (official is None or reports[0] >= official.date):
            d, lo, hi, n = reports
            mp = MarketPrice(market=info, price_min=lo, price_max=hi, date=d, source="user", reports=n)
        elif official:
            mp = MarketPrice(market=info, price_min=official.price_min, price_max=official.price_max,
                             date=official.date, source=official.source, reports=0)
        else:
            continue
        if m.kind == "average":
            reference = mp
        else:
            results.append(mp)

    mid = lambda p: (p.price_min + p.price_max) / 2  # noqa: E731
    results.sort(key=lambda p: (mid(p), p.market.distance_km if p.market.distance_km is not None else 1e9))
    if results:
        results[0].cheapest = True
    return Comparison(item=ItemOut.model_validate(item), reference=reference, markets=results)


def add_report(db, item: Item, market: Market, price: float, reporter: str) -> tuple[bool, str]:
    today = date.today()
    if market.kind != "market":
        return False, "Prices can only be reported for a real market."
    count = db.scalar(select(func.count()).select_from(PriceReport)
                      .where(PriceReport.reporter == reporter, PriceReport.date == today))
    if count >= MAX_REPORTS_PER_DAY:
        return False, "Daily report limit reached. Thank you for helping!"
    ref = reference_price(db, item, today)
    if ref and not (ref * PLAUSIBLE_RANGE[0] <= price <= ref * PLAUSIBLE_RANGE[1]):
        return False, f"That price looks unusual (city average is about ৳{round(ref)}). Please check the price and unit."
    existing = db.scalar(select(PriceReport).where(
        PriceReport.reporter == reporter, PriceReport.item_id == item.id,
        PriceReport.market_id == market.id, PriceReport.date == today))
    if existing:
        existing.price = price  # one report per item, market and day per device: update it
    else:
        db.add(PriceReport(item_id=item.id, market_id=market.id, date=today, price=price, reporter=reporter))
    db.commit()
    return True, "Thanks! Your price was added."
