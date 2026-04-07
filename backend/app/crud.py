from __future__ import annotations
from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from . import logic, models, schemas


def to_response(item: models.CardItem) -> schemas.CardResponse:
    return schemas.CardResponse(
        id=item.id,
        product_name=item.product_name,
        status=item.status,
        purchase_price=item.purchase_price,
        selling_price=item.selling_price,
        notes_sourcing=item.notes_sourcing,
        source_name=item.source_name,
        purchase_date=item.purchase_date,
        projected_profit=round(logic.projected_profit(item), 2),
        total_current_money=round(logic.total_current_money(item), 2),
        created_at=item.created_at,
        updated_at=item.updated_at,
    )


def list_items(db: Session, q: str | None = None, status: models.CardStatus | None = None) -> list[schemas.CardResponse]:
    query = db.query(models.CardItem)
    if q:
        query = query.filter(models.CardItem.product_name.ilike(f"%{q}%"))
    if status:
        query = query.filter(models.CardItem.status == status)
    items = query.order_by(models.CardItem.created_at.desc()).all()
    return [to_response(i) for i in items]


def get_item(db: Session, item_id: int) -> models.CardItem | None:
    return db.query(models.CardItem).filter(models.CardItem.id == item_id).first()


def create_item(db: Session, payload: schemas.CardCreate) -> schemas.CardResponse:
    item = models.CardItem(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    record_price_point(db, item.id, item.selling_price, source="manual")
    return to_response(item)


def update_item(db: Session, item: models.CardItem, payload: schemas.CardUpdate) -> schemas.CardResponse:
    data = payload.model_dump(exclude_unset=True)
    prior_price = item.selling_price
    for k, v in data.items():
        setattr(item, k, v)
    db.add(item)
    db.commit()
    db.refresh(item)
    if item.selling_price != prior_price:
        record_price_point(db, item.id, item.selling_price, source="manual")
    return to_response(item)


def delete_item(db: Session, item: models.CardItem) -> None:
    db.delete(item)
    db.commit()


def record_price_point(db: Session, card_item_id: int, price: float, source: str = "JustTCG") -> models.PriceHistory:
    p = models.PriceHistory(card_item_id=card_item_id, price=float(price), source=source)
    db.add(p)
    db.commit()
    db.refresh(p)
    return p


def get_price_history(db: Session, item_id: int, days: int = 90) -> list[models.PriceHistory]:
    cutoff = datetime.now(timezone.utc) - timedelta(days=max(days, 1))
    return (
        db.query(models.PriceHistory)
        .filter(models.PriceHistory.card_item_id == item_id)
        .filter(models.PriceHistory.captured_at >= cutoff)
        .order_by(models.PriceHistory.captured_at.asc())
        .all()
    )


def dashboard(db: Session) -> schemas.DashboardResponse:
    items = db.query(models.CardItem).all()
    total_capital = round(sum(i.purchase_price for i in items), 2)
    net_position = round(sum(logic.total_current_money(i) for i in items), 2)
    projected = round(sum(logic.projected_profit(i) for i in items), 2)

    in_stock = sum(1 for i in items if i.status == models.CardStatus.IN_STOCK)
    sold = sum(1 for i in items if i.status == models.CardStatus.SOLD)
    opened = sum(1 for i in items if i.status == models.CardStatus.OPENED)

    movers = sorted(items, key=lambda x: logic.projected_profit(x), reverse=True)

    source_rows = [schemas.SourcePerformance(**row) for row in logic.source_roi(items)]
    net_series = [schemas.NetPoint(**row) for row in logic.daily_net_position(items)]

    return schemas.DashboardResponse(
        summary=schemas.PortfolioSummary(
            total_capital_invested=total_capital,
            net_position=net_position,
            projected_portfolio_profit=projected,
            in_stock_count=in_stock,
            sold_count=sold,
            opened_count=opened,
        ),
        status_breakdown=[
            schemas.StatusBreakdown(status="In Stock", count=in_stock),
            schemas.StatusBreakdown(status="Sold", count=sold),
            schemas.StatusBreakdown(status="Opened", count=opened),
        ],
        biggest_movers=[
            schemas.Mover(
                product_name=i.product_name,
                status=i.status.value,
                purchase_price=i.purchase_price,
                selling_price=i.selling_price,
                projected_profit=round(logic.projected_profit(i), 2),
            )
            for i in movers[:10]
        ],
        source_performance=source_rows,
        net_position_series=net_series,
    )
