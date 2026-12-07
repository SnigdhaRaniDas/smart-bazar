from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .catalog import seed_catalog
from .config import CORS_ORIGINS, STATIC_DIR
from .db import SessionLocal, init_db
from .routers import markets, prices, recommend, vision


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    with SessionLocal() as db:
        seed_catalog(db)
    yield


app = FastAPI(title="Smart Bazar API", version="0.1.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=CORS_ORIGINS, allow_methods=["GET", "POST"], allow_headers=["*"])
app.include_router(prices.router)
app.include_router(markets.router)
app.include_router(vision.router)
app.include_router(recommend.router)


@app.get("/api/health")
def health():
    return {"status": "ok"}


if STATIC_DIR:
    from pathlib import Path

    from fastapi.staticfiles import StaticFiles

    if Path(STATIC_DIR, "index.html").exists():
        # Mounted last so /api routes win. html=True serves index.html for "/".
        app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="web")
