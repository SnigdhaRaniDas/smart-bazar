# Smart Bazar (স্মার্ট বাজার)

An app that helps shoppers in Bangladesh check today's prices for vegetables, fish and
daily staples, see how prices have moved, and (in later steps) compare nearby markets,
recognise items from a photo, and get suggestions.

**Status: all 4 steps built (price tracking, nearby market comparison, photo recognition, recommendations). Not deployed yet: see [DEPLOY.md](DEPLOY.md).**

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

### Design preview without a server

`cd frontend && npm run build:demo` builds the app into `frontend/dist-demo/` with an
in-browser fake API and sample prices, so it can be opened as a static page anywhere.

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
| `GET /api/recommendations` | This week's good buys (5%+ below the 30-day average), prices rising 10%+ in a week, and items in season |
| `GET /api/items/{slug}/tips` | Buying and storage tips (Bangla + English), season months, notes such as the hilsa fishing ban |
| `GET /api/meta` | Last update date per data source |
| `GET /api/markets/nearby?lat=23.75&lng=90.39` | Physical markets, nearest first |
| `GET /api/compare/{slug}?lat=&lng=&radius_km=5` | One item's price in each market, cheapest first, plus the city average |
| `POST /api/recognize` | Upload `photo` (multipart). Up to 3 guesses with confidence and today's price. The photo is not stored |
| `POST /api/recognize/feedback` | `photo` + `item`: the shopper confirms or corrects the item and agrees to share the photo for training |
| `POST /api/reports` | A shopper reports a price. Body `{"item","market","price"}`, header `X-Client-Id` (random per-device id the app creates) |

Interactive docs: `http://localhost:8000/docs`.

## Market comparison and user reports

Each market's price comes from whichever is newer: official/imported data for that market
(TCB, CSV) or the last 3 days of user reports. With 4 or more reports, the app shows the
middle half of reported prices, so one wrong report can't skew it.

Reports are checked before they are saved: the market must be a real market, the price
must be within 0.3x to 3x the city average, each device can send 50 reports a day, and a
second report for the same item, market and day replaces the first.

Market locations are in `backend/app/catalog.py`. **They are approximate and should be
checked on a map before launch.** The map uses OpenStreetMap tiles; switch to a paid tile
provider if traffic grows.

## Photo recognition

Two recognizers, chosen with `VISION_BACKEND`. **The project uses `clip` (free) by default.**

| Backend | Setup | Cost | Notes |
|---|---|---|---|
| `claude` | `ANTHROPIC_API_KEY=...` (or `ant auth login`) | Paid per photo (roughly under 1 US cent each with `claude-opus-5-5`; change with `VISION_MODEL`) | Best accuracy with no training data. Photos are shrunk to 1024 px first |
| `clip` | `pip install -r requirements-vision.txt` (PyTorch, large) | Free, runs on your server | Zero-shot at first; gets better after training on real photos |

`VISION_BACKEND=auto` uses Claude when an API key is set, otherwise CLIP. If the chosen
recognizer isn't installed, the endpoint answers 503 and the app shows a message.

### Set up the free CLIP recognizer

```bash
cd backend
# CPU-only PyTorch is much smaller than the default GPU build:
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements-vision.txt
uvicorn app.main:app --reload
```

The first photo takes a minute: CLIP downloads its weights (about 600 MB) once and caches
them. Later photos take about a second on a normal laptop CPU. To try it, open the app, tap
the photo button and pick a photo, for example a tilapia. Or from a terminal:
`curl -F photo=@tilapia.jpg http://localhost:8000/api/recognize`.

Without training, CLIP often mixes up similar fish (rui, katla, tilapia). Each confirmed or
corrected photo in the app is saved for training; run `python -m app.vision.train` once you
have about 20 photos per item.

**Getting better over time:** when a shopper taps "Yes, correct" or picks the right item, the
photo is saved under `backend/data/photos/<item>/`. Once you have about 20+ photos per item,
run `python -m app.vision.train`: it trains a classifier on top of CLIP, prints its accuracy on
held-back photos and saves `backend/models/probe.pt`, which the CLIP backend then uses. You can
also add your own photos to those folders. Keep `data/` out of git (it is in `.gitignore`).

**Not yet measured:** accuracy on real Bangladeshi market photos. Before launch, collect a small
test set (e.g. 20 photos per item) and compare both backends on it.

## Known limits

* The TCB PDF reader was tested on PDFs we built to match TCB's table layout, not yet on a
  live TCB file (the TCB site couldn't be reached from the build machine). If TCB changes
  its layout or uses a non-Unicode Bangla font, `parse_rows` in
  `backend/app/collector/tcb.py` may need adjusting. Try `tcb-pdf` on a downloaded file first.
* TCB covers Dhaka and mostly staples; many vegetables and fish may be missing. User reports
  and CSV imports per market fill the gap.
* Database changes are managed with Alembic (`backend/migrations/`); they run automatically
  when the app starts. After changing `models.py`, run `alembic revision --autogenerate -m "..."`
  in `backend/`. A local `smartbazar.db` made before migrations existed should be deleted once.
* Seasons and tips in `backend/app/knowledge.py` are general guidance and need checking by
  someone who knows the local bazar.
* Only Dhaka markets are listed so far.

## Roadmap

1. Foundation and price tracking (done)
2. Nearby market comparison: markets on a map, cheapest nearby, user price reports (done)
3. Photo recognition for fish and vegetables (done)
4. Recommendations, Bangla/English content (done) and public launch ([DEPLOY.md](DEPLOY.md))
