from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select

from ..db import get_db
from ..knowledge import tips_for
from ..models import Item
from ..recommend import recommendations
from ..schemas import ItemOut, Recommendation, Recommendations, Tips

router = APIRouter(prefix="/api")


def to_out(e) -> Recommendation:
    r = e["record"]
    return Recommendation(item=ItemOut.model_validate(e["item"]), date=r.date, price_min=r.price_min,
                          price_max=r.price_max, source=r.source, below_avg_pct=e["below_avg_pct"],
                          change_week_pct=e["change_week_pct"], in_season=e["in_season"])


@router.get("/recommendations", response_model=Recommendations)
def get_recommendations(market: str = "tcb-dhaka", db=Depends(get_db)):
    """This week's good buys (below their usual price), prices rising fast, and what's in season."""
    rec = recommendations(db, market)
    return Recommendations(**{k: [to_out(e) for e in v] for k, v in rec.items()})


@router.get("/items/{slug}/tips", response_model=Tips)
def item_tips(slug: str, db=Depends(get_db)):
    if db.scalar(select(Item).where(Item.slug == slug)) is None:
        raise HTTPException(404, f"Item '{slug}' not found")
    return Tips(**tips_for(slug))
