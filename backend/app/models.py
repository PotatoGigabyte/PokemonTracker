import enum
from sqlalchemy import Column, Date, DateTime, Enum, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import relationship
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
    source_name = Column(String(80), nullable=True, index=True)
    purchase_date = Column(Date, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    price_points = relationship("PriceHistory", back_populates="card_item", cascade="all, delete-orphan")


class PriceHistory(Base):
    __tablename__ = "price_history"

    id = Column(Integer, primary_key=True)
    card_item_id = Column(Integer, ForeignKey("card_items.id", ondelete="CASCADE"), index=True, nullable=False)
    price = Column(Float, nullable=False)
    source = Column(String(50), nullable=False, default="JustTCG")
    captured_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False, index=True)

    card_item = relationship("CardItem", back_populates="price_points")
