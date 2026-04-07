from datetime import date, timedelta
from sqlalchemy.orm import Session
from .models import CardItem, CardStatus
from .crud import record_price_point


def seed_if_empty(db: Session) -> None:
    if db.query(CardItem).count() > 0:
        return

    sample = [
        CardItem(
            product_name="Pokemon Center Exclusive ETB - Temporal Forces",
            status=CardStatus.IN_STOCK,
            purchase_price=64.99,
            selling_price=88.00,
            notes_sourcing="Pokemon Center drop",
            source_name="Pokemon Center",
            purchase_date=date.today() - timedelta(days=21),
        ),
        CardItem(
            product_name="Costco 151 Bundle",
            status=CardStatus.SOLD,
            purchase_price=49.99,
            selling_price=84.99,
            notes_sourcing="Holiday restock",
            source_name="Costco",
            purchase_date=date.today() - timedelta(days=14),
        ),
        CardItem(
            product_name="Crown Zenith ETB",
            status=CardStatus.OPENED,
            purchase_price=54.99,
            selling_price=0,
            notes_sourcing="Personal rip",
            source_name="Target",
            purchase_date=date.today() - timedelta(days=8),
        ),
    ]
    for item in sample:
        db.add(item)
    db.commit()

    rows = db.query(CardItem).all()
    for r in rows:
        record_price_point(db, r.id, r.selling_price, source="seed")
