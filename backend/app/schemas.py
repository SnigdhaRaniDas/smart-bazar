from datetime import date

from pydantic import BaseModel, ConfigDict


class ItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    slug: str
    name_en: str
    name_bn: str
    category: str
    unit: str


class MarketOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    slug: str
    name: str
    city: str
    area: str | None
    lat: float | None
    lng: float | None


class LatestPrice(BaseModel):
    item: ItemOut
    date: date
    price_min: float
    price_max: float
    source: str
    change_week_pct: float | None  # change of the mid price vs ~7 days earlier
    change_month_pct: float | None  # vs ~30 days earlier


class HistoryPoint(BaseModel):
    date: date
    price_min: float
    price_max: float
    source: str


class ItemHistory(BaseModel):
    item: ItemOut
    market: MarketOut
    points: list[HistoryPoint]
