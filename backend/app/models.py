import enum
from sqlalchemy import Column, DateTime, Enum, Float, Integer, String, Text, func
from .database import Base


class CardStatus(str, enum.Enum):
    IN_STOCK = "In Stock"
    SOLD = "Sold"
    OPENED = "Opened"


class CardItem(Base):
    __tablename__ = "card_items"

    id = Column(Integer, primary_key=True, index=True)
    product_name = Column(String(255), nullable=False, index=True)
    status = Column(Enum(CardStatus), nullable=False, default=CardStatus.IN_STOCK)
    purchase_price = Column(Float, nullable=False)
    selling_price = Column(Float, nullable=False, default=0.0)
    notes_sourcing = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
