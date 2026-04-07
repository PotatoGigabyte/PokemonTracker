from datetime import date, datetime
from pydantic import BaseModel, Field, ConfigDict
from .models import CardStatus


class CardBase(BaseModel):
    product_name: str = Field(min_length=2, max_length=255)
    status: CardStatus
    purchase_price: float = Field(ge=0)
    selling_price: float = Field(ge=0)
    notes_sourcing: str | None = None
    source_name: str | None = Field(default=None, max_length=80)
    purchase_date: date | None = None


class CardCreate(CardBase):
    pass


class CardUpdate(BaseModel):
    product_name: str | None = Field(default=None, min_length=2, max_length=255)
    status: CardStatus | None = None
    purchase_price: float | None = Field(default=None, ge=0)
    selling_price: float | None = Field(default=None, ge=0)
    notes_sourcing: str | None = None
    source_name: str | None = Field(default=None, max_length=80)
    purchase_date: date | None = None


class CardResponse(CardBase):
    id: int
    projected_profit: float
    total_current_money: float
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PricePoint(BaseModel):
    id: int
    card_item_id: int
    price: float
    source: str
    captured_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PortfolioSummary(BaseModel):
    total_capital_invested: float
    net_position: float
    projected_portfolio_profit: float
    in_stock_count: int
    sold_count: int
    opened_count: int


class StatusBreakdown(BaseModel):
    status: str
    count: int


class Mover(BaseModel):
    product_name: str
    status: str
    purchase_price: float
    selling_price: float
    projected_profit: float


class SourcePerformance(BaseModel):
    source: str
    invested: float
    projected_profit: float
    roi_percent: float
    count: int


class NetPoint(BaseModel):
    date: str
    net_position: float


class DashboardResponse(BaseModel):
    summary: PortfolioSummary
    status_breakdown: list[StatusBreakdown]
    biggest_movers: list[Mover]
    source_performance: list[SourcePerformance]
    net_position_series: list[NetPoint]


class BulkRefreshResult(BaseModel):
    refreshed: int
    failed: int


class ImportResult(BaseModel):
    imported: int
    skipped: int
