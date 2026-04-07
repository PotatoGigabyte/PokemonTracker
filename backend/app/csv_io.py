from __future__ import annotations
import csv
import io
from datetime import datetime
from .models import CardStatus

EXPECTED_HEADERS = [
    "product_name",
    "status",
    "purchase_price",
    "selling_price",
    "notes_sourcing",
    "source_name",
    "purchase_date",
]


def parse_import_csv(content: str) -> tuple[list[dict], int]:
    f = io.StringIO(content)
    reader = csv.DictReader(f)
    rows: list[dict] = []
    skipped = 0

    for raw in reader:
        try:
            status = raw.get("status", "").strip()
            if status not in [s.value for s in CardStatus]:
                raise ValueError("invalid status")

            purchase_date = raw.get("purchase_date", "").strip() or None
            if purchase_date:
                purchase_date = datetime.strptime(purchase_date, "%Y-%m-%d").date()

            row = {
                "product_name": raw.get("product_name", "").strip(),
                "status": status,
                "purchase_price": float(raw.get("purchase_price", "0")),
                "selling_price": float(raw.get("selling_price", "0")),
                "notes_sourcing": raw.get("notes_sourcing", "").strip() or None,
                "source_name": raw.get("source_name", "").strip() or None,
                "purchase_date": purchase_date,
            }

            if not row["product_name"]:
                raise ValueError("missing product name")
            rows.append(row)
        except Exception:
            skipped += 1

    return rows, skipped
