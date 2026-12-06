# Smart Bazar (স্মার্ট বাজার)

An app that helps shoppers in Bangladesh check today's prices for vegetables, fish and
daily staples, see how prices have moved, and (in later steps) compare nearby markets,
recognise items from a photo, and get suggestions.

**Status: Step 1 of 4, foundation and price tracking.**

| Part | Tech | Folder |
|---|---|---|
| API | Python, FastAPI, SQLAlchemy (SQLite locally, Postgres in production) | `backend/` |
| Price collector | Downloads the TCB daily retail price PDF and reads its table | `backend/app/collector/` |
| Web app | React + Vite, works on phones, Bangla/English | `frontend/` |

## Run it on your computer

You need Python 3.11+ and Node.js 20+.

```bash
# 1. API
cd backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
python -m app.collector.run sample # optional: fake prices so you can try the app
python -m app.collector.run tcb    # real prices from TCB (needs internet)
uvicorn app.main:app --reload      # http://localhost:8000/docs

# 2. Web app (new terminal)
cd frontend
npm install
npm run dev                        # http://localhost:5173
```

Run the tests with `cd backend && pytest`.

## Getting prices

| Command | What it does |
|---|---|
| `python -m app.collector.run tcb` | Fetches the newest TCB daily price PDF and saves today's prices. Run it once a day (e.g. cron `0 14 * * *` Dhaka time). |
| `python -m app.collector.run tcb-pdf file.pdf` | Reads a TCB PDF you downloaded yourself. |
| `python -m app.collector.run csv prices.csv --market karwan-bazar` | Imports prices from a spreadsheet. Columns: `date,item,price_min,price_max,market`. Item can be a slug (`potato`) or a Bangla name (`আলু`). |
| `python -m app.collector.run sample` / `clear-sample` | Adds or removes clearly-labelled sample prices. The app shows a "sample data" notice while they are the newest data. |

When two sources give a price for the same item and day, the API prefers TCB, then CSV,
then user reports, and uses sample data only if nothing else exists.

To track a new item, add it to `backend/app/catalog.py` with the Bangla names used in
price lists.

## API

| Endpoint | Returns |
|---|---|
| `GET /api/prices/latest?category=vegetable&q=আলু` | Latest price for each item, with 1-week and 1-month change |
| `GET /api/items/{slug}/history?days=90` | Daily price history for one item |
| `GET /api/items`, `GET /api/markets` | The item catalogue and market list |
| `GET /api/meta` | Last update date per data source |

Interactive docs: `http://localhost:8000/docs`.

## Known limits

* The TCB PDF reader was tested on PDFs we built to match TCB's table layout, not yet on a
  live TCB file (the TCB site couldn't be reached from the build machine). If TCB changes
  its layout or uses a non-Unicode Bangla font, `parse_rows` in
  `backend/app/collector/tcb.py` may need adjusting. Try `tcb-pdf` on a downloaded file first.
* TCB covers Dhaka and mostly staples; many vegetables and fish may be missing. Step 2 adds
  more markets and user price reports.

## Roadmap

1. **Foundation and price tracking** (this step)
2. Nearby market comparison: markets on a map, cheapest nearby, user price reports
3. Photo recognition for fish and vegetables
4. Recommendations, Bangla/English content, and public launch
