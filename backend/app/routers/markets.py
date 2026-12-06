from fastapi import APIRouter, Depends, Header, HTTPException, Query
from sqlalchemy import select

from ..compare import add_report, compare, nearby
from ..db import get_db
from ..models import Item, Market
from ..schemas import Comparison, MarketNearby, ReportIn, ReportOut

router = APIRouter(prefix="/api")

Lat = Query(None, ge=20.5, le=26.7)  # roughly Bangladesh
Lng = Query(None, ge=88.0, le=92.7)


@router.get("/markets/nearby", response_model=list[MarketNearby])
def markets_nearby(lat: float | None = Lat, lng: float | None = Lng, db=Depends(get_db)):
    """Physical markets, nearest first when a location is given."""
    markets = [nearby(m, lat, lng) for m in db.scalars(select(Market).where(Market.kind == "market"))]
    return sorted(markets, key=lambda m: (m.distance_km is None, m.distance_km or 0, m.name))


@router.get("/compare/{slug}", response_model=Comparison)
def compare_item(slug: str, lat: float | None = Lat, lng: float | None = Lng,
                 radius_km: float | None = Query(None, gt=0, le=100), db=Depends(get_db)):
    """One item's latest price in every market, cheapest first."""
    item = db.scalar(select(Item).where(Item.slug == slug))
    if item is None:
        raise HTTPException(404, f"Item '{slug}' not found")
    return compare(db, item, lat, lng, radius_km)


@router.post("/reports", response_model=ReportOut)
def report_price(body: ReportIn, x_client_id: str = Header(..., min_length=8, max_length=64), db=Depends(get_db)):
    """A shopper reports the price they saw. The app sends a random per-device id in X-Client-Id."""
    item = db.scalar(select(Item).where(Item.slug == body.item))
    market = db.scalar(select(Market).where(Market.slug == body.market))
    if item is None or market is None:
        raise HTTPException(404, "Unknown item or market")
    ok, message = add_report(db, item, market, body.price, x_client_id)
    if not ok:
        raise HTTPException(422, message)
    return ReportOut(ok=True, message=message)
