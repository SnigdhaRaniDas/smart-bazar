"""Import prices from a CSV file, for data typed up by hand or from other sources.

Columns: date,item,price_min,price_max[,market]
  date      YYYY-MM-DD
  item      a catalogue slug (e.g. potato) or a Bangla/English name (e.g. আলু)
  market    a market slug; defaults to the --market option
"""

import csv
from collections import defaultdict
from datetime import date
from pathlib import Path

from ..catalog import match_item
from .common import ParsedPrice, parse_range, save_prices
from ..catalog import ITEMS

SLUGS = {slug for slug, *_ in ITEMS}


def import_csv(db, path: str | Path, default_market: str, source: str = "csv") -> tuple[int, list[str]]:
    grouped: dict[tuple[date, str], list[ParsedPrice]] = defaultdict(list)
    skipped: list[str] = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for n, row in enumerate(csv.DictReader(f), start=2):
            name = (row.get("item") or "").strip()
            slug = name if name in SLUGS else match_item(name)
            lo = parse_range(row.get("price_min", ""))
            hi = parse_range(row.get("price_max", "") or row.get("price_min", ""))
            try:
                day = date.fromisoformat((row.get("date") or "").strip())
            except ValueError:
                day = None
            if not slug or not lo or not hi or not day:
                skipped.append(f"line {n}: {name or '(blank)'}")
                continue
            market = (row.get("market") or "").strip() or default_market
            grouped[(day, market)].append(ParsedPrice(slug, lo[0], hi[0]))
    total = sum(save_prices(db, prices, day, market, source) for (day, market), prices in grouped.items())
    return total, skipped
