import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# SQLite by default; set DATABASE_URL to a Postgres URL in production,
# e.g. postgresql+psycopg://user:pass@host/smartbazar
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'smartbazar.db'}")

# Comma-separated list of frontend origins allowed to call the API.
CORS_ORIGINS = [o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",") if o.strip()]

# TCB daily retail market price page (lists links to daily PDFs).
TCB_PRICE_PAGE = os.getenv("TCB_PRICE_PAGE", "https://tcb.gov.bd/site/view/daily_rmp/-")
