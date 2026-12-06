import uuid

from fastapi import APIRouter, Depends, File, Form, Header, HTTPException, UploadFile
from pydantic import BaseModel
from sqlalchemy import select

from ..config import BASE_DIR
from ..db import get_db
from ..models import Item
from ..schemas import ItemOut, LatestPrice
from ..vision import BadImage, VisionUnavailable, get_recognizer, prepare_image
from .prices import latest_prices

router = APIRouter(prefix="/api")
PHOTOS_DIR = BASE_DIR / "data" / "photos"


class Guess(BaseModel):
    item: ItemOut | None  # None means "unknown"
    confidence: float
    price: LatestPrice | None


class Recognition(BaseModel):
    backend: str
    guesses: list[Guess]


async def read_photo(photo: UploadFile) -> bytes:
    try:
        return prepare_image(await photo.read())
    except BadImage as e:
        raise HTTPException(422, str(e)) from e


@router.post("/recognize", response_model=Recognition)
async def recognize(photo: UploadFile = File(...), db=Depends(get_db)):
    """Upload a photo of a fish or vegetable; get up to 3 guesses with today's price.
    The photo is not stored."""
    jpeg = await read_photo(photo)
    try:
        recognizer = get_recognizer()
    except VisionUnavailable as e:
        raise HTTPException(503, str(e)) from e
    from starlette.concurrency import run_in_threadpool

    preds = await run_in_threadpool(recognizer.predict, jpeg)
    items = {i.slug: i for i in db.scalars(select(Item))}
    prices = {p.item.slug: p for p in latest_prices(market="tcb-dhaka", category=None, q=None, db=db)}
    guesses = []
    for p in preds:
        item = items.get(p.slug)
        guesses.append(Guess(item=ItemOut.model_validate(item) if item else None,
                             confidence=p.confidence, price=prices.get(p.slug)))
    return Recognition(backend=recognizer.name, guesses=guesses)


@router.post("/recognize/feedback")
async def feedback(photo: UploadFile = File(...), item: str = Form(...),
                   x_client_id: str = Header(..., min_length=8, max_length=64), db=Depends(get_db)):
    """The shopper confirms or corrects what the photo shows and agrees to share it.
    The photo is saved as training data for the recognizer (see app/vision/train.py)."""
    if db.scalar(select(Item).where(Item.slug == item)) is None:
        raise HTTPException(404, "Unknown item")
    jpeg = await read_photo(photo)
    folder = PHOTOS_DIR / item
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{uuid.uuid4().hex}.jpg").write_bytes(jpeg)
    return {"ok": True, "message": "Thanks! This photo will help the app recognise items better."}
