"""Generate clearly-labelled sample prices so the app can be tried before real data exists.

Sample rows are stored with source="sample" and the app shows a "sample data" badge
for them. Delete them with `python -m app.collector.run clear-sample`.
"""

import math
import random
from datetime import date, timedelta

from .common import ParsedPrice, save_prices

# Rough typical Dhaka retail prices (BDT) used only as a base for fake data.
BASE = {
    "potato": 55, "onion-local": 90, "onion-imported": 75, "garlic-local": 200, "ginger": 220,
    "green-chili": 120, "tomato": 80, "brinjal": 70, "pointed-gourd": 60, "cucumber": 50,
    "bitter-gourd": 80, "cauliflower": 45, "cabbage": 40, "pumpkin": 40, "bottle-gourd": 60,
    "carrot": 70, "hilsa": 1400, "rui": 380, "katla": 400, "pangas": 190, "tilapia": 220,
    "shrimp-golda": 900, "rice-coarse": 55, "lentil-coarse": 110, "egg-farm": 50, "chicken-broiler": 190,
}


def generate(db, days: int = 120, market_slug: str = "tcb-dhaka", seed: int = 42) -> int:
    rng = random.Random(seed)
    today = date.today()
    total = 0
    phases = {slug: rng.uniform(0, 2 * math.pi) for slug in BASE}
    for back in range(days, -1, -1):
        day = today - timedelta(days=back)
        prices = []
        for slug, base in BASE.items():
            seasonal = 1 + 0.15 * math.sin(2 * math.pi * back / 60 + phases[slug])
            mid = base * seasonal * rng.uniform(0.97, 1.03)
            spread = mid * 0.08
            prices.append(ParsedPrice(slug, round(mid - spread), round(mid + spread)))
        total += save_prices(db, prices, day, market_slug, "sample")
    return total


def generate_markets(db, days: int = 14, seed: int = 7) -> int:
    """Sample prices for each physical market: the city price times a market-specific factor."""
    from sqlalchemy import select

    from ..models import Market

    rng = random.Random(seed)
    today = date.today()
    total = 0
    for market in db.scalars(select(Market).where(Market.kind == "market")):
        factor = {slug: rng.uniform(0.85, 1.15) for slug in BASE}
        for back in range(days, -1, -1):
            day = today - timedelta(days=back)
            prices = []
            for slug, base in BASE.items():
                mid = base * factor[slug] * rng.uniform(0.97, 1.03)
                prices.append(ParsedPrice(slug, round(mid * 0.95), round(mid * 1.05)))
            total += save_prices(db, prices, day, market.slug, "sample")
    return total
