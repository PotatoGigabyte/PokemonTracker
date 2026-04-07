from .models import CardItem, CardStatus


def projected_profit(item: CardItem) -> float:
    if item.status == CardStatus.OPENED:
        return -float(item.purchase_price)
    return float(item.selling_price) - float(item.purchase_price)


def total_current_money(item: CardItem) -> float:
    if item.status == CardStatus.SOLD:
        return float(item.selling_price) - float(item.purchase_price)
    return -float(item.purchase_price)
