from datetime import date

from app.catalog import match_item
from app.collector.common import parse_range
from app.collector.tcb import find_latest_pdf_url, parse_date, parse_rows


def test_parse_range_bangla_and_ascii():
    assert parse_range("৳ ৪০-৫০") == (40, 50)
    assert parse_range("40 - 50") == (40, 50)
    assert parse_range("১,২০০-১,৪০০") == (1200, 1400)
    assert parse_range("45") == (45, 45)
    assert parse_range("—") is None


def test_match_item_prefers_longest_alias():
    assert match_item("আলু") == "potato"
    assert match_item("পেঁয়াজ (দেশী)") == "onion-local"
    assert match_item("পেঁয়াজ ( আমদানি )") == "onion-imported"
    assert match_item("Hilsa") == "hilsa"
    assert match_item("চিনি") is None


def test_parse_rows_handles_both_layouts():
    rows = [
        ["পণ্যের নাম", "মাপের একক", "আজকের মূল্য", None],
        ["আলু", "কেজি", "৫০-৫৫", "৪৫-৫০"],          # min-max in one cell
        ["টমেটো", "কেজি", "৮০", "১০০", "৭০", "৯০"],   # min and max in two cells
        ["চিনি", "কেজি", "১২০-১২৫"],                  # not tracked
        ["ইলিশ মাছ", "কেজি", "১,২০০-১,৬০০"],
    ]
    got = {p.item_slug: (p.price_min, p.price_max) for p in parse_rows(rows)}
    assert got == {"potato": (50, 55), "tomato": (80, 100), "hilsa": (1200, 1600)}


def test_find_latest_pdf_url_and_date():
    html = '<a href="/x.html">x</a><a href="/sites/files/files/tcb/daily_rmp/6-12-2026.pdf">today</a><a href="old.pdf">old</a>'
    assert find_latest_pdf_url(html, "https://tcb.gov.bd/site/view/daily_rmp/-") == \
        "https://tcb.gov.bd/sites/files/files/tcb/daily_rmp/6-12-2026.pdf"
    assert parse_date("তারিখ: ০৬/১২/২০২৬") == date(2026, 12, 6)
