"""Price queries shared by the API routes."""

from datetime import date, timedelta

from sqlalchemy import select

from .models import Item, Market, PriceRecord

# When several sources report the same item on the same day, trust them in this order.
SOURCE_RANK = {"tcb": 0, "csv": 1, "user": 2, "sample": 9}


def daily_series(db, market: Market, item_ids: list[int] | None, since: date) -> dict[int, list[PriceRecord]]:
    """One record per item per day (best source wins), oldest first."""
    q = select(PriceRecord).where(PriceRecord.market_id == market.id, PriceRecord.date >= since)
    if item_ids is not None:
        q = q.where(PriceRecord.item_id.in_(item_ids))
    best: dict[tuple[int, date], PriceRecord] = {}
    for r in db.scalars(q):
        key = (r.item_id, r.date)
        cur = best.get(key)
        if cur is None or SOURCE_RANK.get(r.source, 5) < SOURCE_RANK.get(cur.source, 5):
            best[key] = r
    series: dict[int, list[PriceRecord]] = {}
    for (item_id, _d), r in sorted(best.items(), key=lambda kv: kv[0][1]):
        series.setdefault(item_id, []).append(r)
    return series


def mid(r: PriceRecord) -> float:
    return (r.price_min + r.price_max) / 2


def pct_change(series: list[PriceRecord], days_back: int) -> float | None:
    """Percent change of the latest mid price vs the latest record at least `days_back` days earlier."""
    latest = series[-1]
    target = latest.date - timedelta(days=days_back)
    older = [r for r in series if r.date <= target]
    if not older:
        return None
    base = mid(older[-1])
    return round((mid(latest) - base) / base * 100, 1) if base else None


def items_query(category: str | None, q: str | None):
    stmt = select(Item).order_by(Item.category, Item.name_en)
    if category:
        stmt = stmt.where(Item.category == category)
    if q:
        like = f"%{q.strip()}%"
        stmt = stmt.where(Item.name_en.ilike(like) | Item.name_bn.like(like) | Item.slug.ilike(like))
    return stmt
