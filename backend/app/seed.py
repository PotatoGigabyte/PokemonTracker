from sqlalchemy.orm import Session
from .models import CardItem, CardStatus


def seed_if_empty(db: Session) -> None:
    if db.query(CardItem).count() > 0:
        return

    sample = [
        CardItem(
            product_name="Pokemon Center Exclusive ETB - Temporal Forces",
            status=CardStatus.IN_STOCK,
            purchase_price=64.99,
            selling_price=88.00,
            notes_sourcing="Pokemon Center",
        ),
        CardItem(
            product_name="Costco 151 Bundle",
            status=CardStatus.SOLD,
            purchase_price=49.99,
            selling_price=84.99,
            notes_sourcing="Costco",
        ),
        CardItem(
            product_name="Crown Zenith ETB",
            status=CardStatus.OPENED,
            purchase_price=54.99,
            selling_price=0,
            notes_sourcing="Target",
        ),
    ]
    for s in sample:
        db.add(s)
    db.commit()
