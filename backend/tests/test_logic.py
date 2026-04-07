from app.logic import projected_profit, total_current_money, source_roi
from app.models import CardItem, CardStatus


def make_item(status, buy, sell, source='Target'):
    return CardItem(product_name='x', status=status, purchase_price=buy, selling_price=sell, source_name=source)


def test_projected_profit_opened_is_negative_purchase_price():
    i = make_item(CardStatus.OPENED, 50, 200)
    assert projected_profit(i) == -50


def test_projected_profit_in_stock_uses_spread():
    i = make_item(CardStatus.IN_STOCK, 50, 80)
    assert projected_profit(i) == 30


def test_total_current_money_only_realized_when_sold():
    sold = make_item(CardStatus.SOLD, 50, 80)
    stock = make_item(CardStatus.IN_STOCK, 50, 80)
    opened = make_item(CardStatus.OPENED, 50, 80)
    assert total_current_money(sold) == 30
    assert total_current_money(stock) == -50
    assert total_current_money(opened) == -50


def test_source_roi_groups_by_source():
    rows = source_roi([
        make_item(CardStatus.SOLD, 50, 80, 'Costco'),
        make_item(CardStatus.IN_STOCK, 60, 90, 'Costco'),
        make_item(CardStatus.OPENED, 20, 0, 'Target'),
    ])
    assert rows[0]['source'] == 'Costco'
    assert rows[0]['count'] == 2
