"""Command-line entry point for collecting prices.

  python -m app.collector.run tcb                # fetch today's TCB list
  python -m app.collector.run tcb-pdf FILE.pdf   # parse a TCB PDF you downloaded
  python -m app.collector.run csv FILE.csv [--market karwan-bazar]
  python -m app.collector.run sample             # load sample data for trying the app
  python -m app.collector.run clear-sample       # remove sample data

Run `tcb` once a day (cron, GitHub Actions, or your host's scheduler).
"""

import argparse
import sys
from datetime import date
from pathlib import Path

from sqlalchemy import delete

from ..catalog import seed_catalog
from ..db import SessionLocal, init_db
from ..models import PriceRecord
from . import csv_import, sample, tcb
from .common import save_prices


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m app.collector.run")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("tcb")
    p = sub.add_parser("tcb-pdf"); p.add_argument("file"); p.add_argument("--date")
    p = sub.add_parser("csv"); p.add_argument("file"); p.add_argument("--market", default="tcb-dhaka")
    p = sub.add_parser("sample"); p.add_argument("--days", type=int, default=120)
    sub.add_parser("clear-sample")
    args = ap.parse_args(argv)

    init_db()
    with SessionLocal() as db:
        seed_catalog(db)
        if args.cmd == "tcb":
            day, prices, url = tcb.fetch_latest()
            day = day or date.today()
            n = save_prices(db, prices, day, "tcb-dhaka", "tcb")
            print(f"TCB {day}: saved {n} prices from {url}")
        elif args.cmd == "tcb-pdf":
            day, prices = tcb.parse_pdf(Path(args.file).read_bytes())
            day = date.fromisoformat(args.date) if args.date else (day or date.today())
            n = save_prices(db, prices, day, "tcb-dhaka", "tcb")
            print(f"TCB {day}: saved {n} prices from {args.file}")
        elif args.cmd == "csv":
            n, skipped = csv_import.import_csv(db, args.file, args.market)
            print(f"Imported {n} prices; skipped {len(skipped)} rows")
            for s in skipped:
                print("  skipped", s)
        elif args.cmd == "sample":
            n = sample.generate(db, days=args.days) + sample.generate_markets(db)
            print(f"Generated {n} sample prices")
        elif args.cmd == "clear-sample":
            res = db.execute(delete(PriceRecord).where(PriceRecord.source == "sample"))
            db.commit()
            print(f"Removed {res.rowcount} sample prices")
    return 0


if __name__ == "__main__":
    sys.exit(main())
