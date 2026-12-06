"""Collect daily retail prices for Dhaka from the Trading Corporation of Bangladesh (TCB).

TCB publishes a "daily retail market price" list (দৈনিক খুচরা বাজার দর) as a PDF
linked from its website. This module:
  1. downloads the TCB price page and finds the newest PDF link,
  2. extracts the table from the PDF with pdfplumber,
  3. matches each row to an item in our catalogue and parses its price range.

Rows are usually: item name | unit | today's price (min-max) | week ago | month ago | ...
We only take today's price, which is the first price column after the unit.
"""

import io
import re
from datetime import date
from urllib.parse import urljoin

import httpx
from bs4 import BeautifulSoup

from ..catalog import match_item
from ..config import TCB_PRICE_PAGE
from .common import ParsedPrice, parse_range, to_ascii_digits

DATE_IN_TEXT = re.compile(r"(\d{1,2})[./-](\d{1,2})[./-](\d{2,4})")
HEADERS = {"User-Agent": "SmartBazarPriceCollector/0.1"}


def find_latest_pdf_url(html: str, base_url: str = TCB_PRICE_PAGE) -> str | None:
    """Return the first PDF link on the TCB price page (the page lists newest first)."""
    soup = BeautifulSoup(html, "html.parser")
    for a in soup.find_all("a", href=True):
        href = a["href"]
        if href.lower().split("?")[0].endswith(".pdf"):
            return urljoin(base_url, href)
    return None


def parse_date(text: str) -> date | None:
    m = DATE_IN_TEXT.search(to_ascii_digits(text))
    if not m:
        return None
    d, mth, y = (int(g) for g in m.groups())
    if y < 100:
        y += 2000
    try:
        return date(y, mth, d)
    except ValueError:
        return None


def parse_rows(rows: list[list[str | None]]) -> list[ParsedPrice]:
    """Turn table rows into prices for the items we track. Unknown rows are skipped."""
    found: dict[str, ParsedPrice] = {}
    for row in rows:
        cells = [(c or "").strip() for c in row]
        if len(cells) < 3 or not cells[0]:
            continue
        slug = match_item(cells[0])
        if slug is None or slug in found:
            continue
        # Today's price: either one cell "40-50" right after the unit,
        # or two cells "40" | "50" (min and max in separate columns).
        after_unit = cells[2:]
        rng = None
        if after_unit and re.search(r"\d.*[-–].*\d", to_ascii_digits(after_unit[0])):
            rng = parse_range(after_unit[0])
        elif len(after_unit) >= 2 and parse_range(after_unit[0]) and parse_range(after_unit[1]):
            lo, hi = parse_range(after_unit[0])[0], parse_range(after_unit[1])[0]
            rng = (min(lo, hi), max(lo, hi))
        elif after_unit:
            rng = parse_range(after_unit[0])
        if rng:
            found[slug] = ParsedPrice(slug, *rng)
    return list(found.values())


def parse_pdf(pdf_bytes: bytes) -> tuple[date | None, list[ParsedPrice]]:
    import pdfplumber

    rows: list[list[str | None]] = []
    first_text = ""
    with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
        for i, page in enumerate(pdf.pages):
            if i == 0:
                first_text = page.extract_text() or ""
            for table in page.extract_tables():
                rows.extend(table)
    return parse_date(first_text), parse_rows(rows)


def fetch_latest(client: httpx.Client | None = None) -> tuple[date | None, list[ParsedPrice], str]:
    """Download and parse the newest TCB price PDF. Returns (date, prices, pdf_url)."""
    own = client is None
    client = client or httpx.Client(headers=HEADERS, timeout=60, follow_redirects=True)
    try:
        page = client.get(TCB_PRICE_PAGE)
        page.raise_for_status()
        pdf_url = find_latest_pdf_url(page.text, str(page.url))
        if not pdf_url:
            raise RuntimeError("No PDF link found on the TCB price page; the page layout may have changed.")
        pdf = client.get(pdf_url)
        pdf.raise_for_status()
        day, prices = parse_pdf(pdf.content)
        return day, prices, pdf_url
    finally:
        if own:
            client.close()
