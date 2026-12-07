from datetime import date

from pydantic import BaseModel, ConfigDict, Field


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
    kind: str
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


class MarketNearby(MarketOut):
    distance_km: float | None


class ReportIn(BaseModel):
    item: str  # item slug
    market: str  # market slug
    price: float = Field(gt=0, lt=100_000)


class ReportOut(BaseModel):
    ok: bool
    message: str


class MarketPrice(BaseModel):
    market: MarketNearby
    price_min: float
    price_max: float
    date: date
    source: str  # tcb | csv | user
    reports: int  # number of user reports behind the price (0 for official data)
    cheapest: bool = False


class Comparison(BaseModel):
    item: ItemOut
    reference: MarketPrice | None  # city average, for context
    markets: list[MarketPrice]


class Tips(BaseModel):
    tip_bn: str
    tip_en: str
    note_bn: str | None
    note_en: str | None
    season_months: list[int]


class Recommendation(BaseModel):
    item: ItemOut
    date: date
    price_min: float
    price_max: float
    source: str
    below_avg_pct: float  # how far below its 30-day average the price is (negative = above)
    change_week_pct: float | None
    in_season: bool


class Recommendations(BaseModel):
    good_buys: list[Recommendation]
    rising: list[Recommendation]
    in_season: list[Recommendation]
