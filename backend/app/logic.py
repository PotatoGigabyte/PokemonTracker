from collections import defaultdict
from datetime import date
from .models import CardItem, CardStatus


def projected_profit(item: CardItem) -> float:
    if item.status == CardStatus.OPENED:
        return -float(item.purchase_price)
    return float(item.selling_price) - float(item.purchase_price)


def total_current_money(item: CardItem) -> float:
    if item.status == CardStatus.SOLD:
        return float(item.selling_price) - float(item.purchase_price)
    return -float(item.purchase_price)


def source_roi(items: list[CardItem]) -> list[dict]:
    grouped = defaultdict(lambda: {"invested": 0.0, "projected": 0.0, "count": 0})
    for item in items:
        key = (item.source_name or "Unknown").strip() or "Unknown"
        grouped[key]["invested"] += float(item.purchase_price)
        grouped[key]["projected"] += projected_profit(item)
        grouped[key]["count"] += 1

    rows = []
    for source, vals in grouped.items():
        invested = vals["invested"]
        roi_pct = (vals["projected"] / invested * 100.0) if invested > 0 else 0.0
        rows.append({
            "source": source,
            "invested": round(invested, 2),
            "projected_profit": round(vals["projected"], 2),
            "roi_percent": round(roi_pct, 2),
            "count": vals["count"],
        })

    rows.sort(key=lambda x: x["projected_profit"], reverse=True)
    return rows


def daily_net_position(items: list[CardItem]) -> list[dict]:
    if not items:
        return []

    grouped = defaultdict(float)
    for item in items:
        day = item.purchase_date or date.today()
        grouped[day.isoformat()] += total_current_money(item)

    running = 0.0
    series = []
    for day in sorted(grouped.keys()):
        running += grouped[day]
        series.append({"date": day, "net_position": round(running, 2)})
    return series
