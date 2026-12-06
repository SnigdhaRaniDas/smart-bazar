from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select

from ..db import get_db
from ..models import Item, Market, PriceRecord
from ..prices import daily_series, items_query, pct_change
from ..schemas import HistoryPoint, ItemHistory, ItemOut, LatestPrice, MarketOut

router = APIRouter(prefix="/api")

Category = Query(None, pattern="^(vegetable|fish|other)$")


def get_market(db, slug: str) -> Market:
    market = db.scalar(select(Market).where(Market.slug == slug))
    if market is None:
        raise HTTPException(404, f"Market '{slug}' not found")
    return market


@router.get("/items", response_model=list[ItemOut])
def list_items(category: str | None = Category, q: str | None = None, db=Depends(get_db)):
    return db.scalars(items_query(category, q)).all()


@router.get("/markets", response_model=list[MarketOut])
def list_markets(db=Depends(get_db)):
    return db.scalars(select(Market).order_by(Market.name)).all()


@router.get("/prices/latest", response_model=list[LatestPrice])
def latest_prices(
    market: str = "tcb-dhaka",
    category: str | None = Category,
    q: str | None = None,
    db=Depends(get_db),
):
    m = get_market(db, market)
    items = db.scalars(items_query(category, q)).all()
    if not items:
        return []
    since = date.today() - timedelta(days=60)
    series = daily_series(db, m, [i.id for i in items], since)
    out = []
    for item in items:
        s = series.get(item.id)
        if not s:
            continue
        last = s[-1]
        out.append(LatestPrice(
            item=ItemOut.model_validate(item), date=last.date,
            price_min=last.price_min, price_max=last.price_max, source=last.source,
            change_week_pct=pct_change(s, 7), change_month_pct=pct_change(s, 30),
        ))
    return out


@router.get("/items/{slug}/history", response_model=ItemHistory)
def item_history(slug: str, market: str = "tcb-dhaka", days: int = Query(90, ge=7, le=730), db=Depends(get_db)):
    item = db.scalar(select(Item).where(Item.slug == slug))
    if item is None:
        raise HTTPException(404, f"Item '{slug}' not found")
    m = get_market(db, market)
    s = daily_series(db, m, [item.id], date.today() - timedelta(days=days)).get(item.id, [])
    return ItemHistory(
        item=ItemOut.model_validate(item), market=MarketOut.model_validate(m),
        points=[HistoryPoint(date=r.date, price_min=r.price_min, price_max=r.price_max, source=r.source) for r in s],
    )


@router.get("/meta")
def meta(db=Depends(get_db)):
    """When prices were last updated, per source."""
    rows = db.execute(select(PriceRecord.source, func.max(PriceRecord.date), func.count()).group_by(PriceRecord.source)).all()
    return {"sources": {src: {"last_date": d.isoformat() if d else None, "records": n} for src, d, n in rows}}
