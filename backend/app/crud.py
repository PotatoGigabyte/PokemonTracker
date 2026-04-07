from sqlalchemy.orm import Session
from . import models, schemas, logic


def to_response(item: models.CardItem) -> schemas.CardResponse:
    return schemas.CardResponse(
        id=item.id,
        product_name=item.product_name,
        status=item.status,
        purchase_price=item.purchase_price,
        selling_price=item.selling_price,
        notes_sourcing=item.notes_sourcing,
        projected_profit=round(logic.projected_profit(item), 2),
        total_current_money=round(logic.total_current_money(item), 2),
        created_at=item.created_at,
        updated_at=item.updated_at,
    )


def create_item(db: Session, payload: schemas.CardCreate) -> schemas.CardResponse:
    item = models.CardItem(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return to_response(item)


def list_items(db: Session) -> list[schemas.CardResponse]:
    items = db.query(models.CardItem).order_by(models.CardItem.created_at.desc()).all()
    return [to_response(i) for i in items]


def get_item(db: Session, item_id: int) -> models.CardItem | None:
    return db.query(models.CardItem).filter(models.CardItem.id == item_id).first()


def update_item(db: Session, item: models.CardItem, payload: schemas.CardUpdate) -> schemas.CardResponse:
    data = payload.model_dump(exclude_unset=True)
    for k, v in data.items():
        setattr(item, k, v)
    db.add(item)
    db.commit()
    db.refresh(item)
    return to_response(item)


def delete_item(db: Session, item: models.CardItem) -> None:
    db.delete(item)
    db.commit()


def dashboard(db: Session) -> schemas.DashboardResponse:
    items = db.query(models.CardItem).all()

    total_capital = round(sum(i.purchase_price for i in items), 2)
    net_position = round(sum(logic.total_current_money(i) for i in items), 2)
    projected = round(sum(logic.projected_profit(i) for i in items), 2)

    in_stock = sum(1 for i in items if i.status == models.CardStatus.IN_STOCK)
    sold = sum(1 for i in items if i.status == models.CardStatus.SOLD)
    opened = sum(1 for i in items if i.status == models.CardStatus.OPENED)

    movers = sorted(items, key=lambda x: logic.projected_profit(x), reverse=True)
    top = movers[:10]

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
            for i in top
        ],
    )
