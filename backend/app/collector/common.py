import re
from dataclasses import dataclass
from datetime import date

from sqlalchemy import select

from ..models import Item, Market, PriceRecord

BN_DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
NUMBER = re.compile(r"\d+(?:\.\d+)?")


def to_ascii_digits(text: str) -> str:
    return (text or "").translate(BN_DIGITS)


def parse_range(text: str) -> tuple[float, float] | None:
    """Parse '৳ ৪০-৫০', '40 - 50', '45' into (min, max). Returns None if no number."""
    text = to_ascii_digits(text).replace(",", "")
    nums = [float(n) for n in NUMBER.findall(text)]
    if not nums:
        return None
    if len(nums) == 1:
        return nums[0], nums[0]
    lo, hi = nums[0], nums[1]
    return (lo, hi) if lo <= hi else (hi, lo)


@dataclass
class ParsedPrice:
    item_slug: str
    price_min: float
    price_max: float


def save_prices(db, prices: list[ParsedPrice], day: date, market_slug: str, source: str) -> int:
    """Upsert one day's prices for a market. Returns how many rows were written."""
    market = db.scalar(select(Market).where(Market.slug == market_slug))
    if market is None:
        raise ValueError(f"Unknown market '{market_slug}'")
    items = {i.slug: i for i in db.scalars(select(Item))}
    written = 0
    for p in prices:
        item = items.get(p.item_slug)
        if item is None:
            continue
        rec = db.scalar(
            select(PriceRecord).where(
                PriceRecord.item_id == item.id,
                PriceRecord.market_id == market.id,
                PriceRecord.date == day,
                PriceRecord.source == source,
            )
        )
        if rec is None:
            rec = PriceRecord(item_id=item.id, market_id=market.id, date=day, source=source,
                              price_min=p.price_min, price_max=p.price_max)
            db.add(rec)
        else:
            rec.price_min, rec.price_max = p.price_min, p.price_max
        written += 1
    db.commit()
    return written
