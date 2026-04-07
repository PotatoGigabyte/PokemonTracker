from __future__ import annotations
import csv
import io
from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI, File, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from .config import settings
from .database import Base, engine, get_db
from . import crud, schemas
from .csv_io import parse_import_csv
from .justtcg import JustTCGClient
from .models import CardItem, CardStatus
from .seed import seed_if_empty

@asynccontextmanager
async def lifespan(app: FastAPI):
    db = next(get_db())
    try:
        seed_if_empty(db)
    finally:
        db.close()
    yield


app = FastAPI(title="Pokemon Portfolio Tracker API", version="2.0.0", lifespan=lifespan)

origins = [o.strip() for o in settings.allow_origins.split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins or ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)


@app.get("/health")
def health() -> dict:
    return {"ok": True, "service": "pokemon-tracker-api"}


@app.get("/cards", response_model=list[schemas.CardResponse])
def list_cards(
    q: str | None = Query(default=None),
    status: CardStatus | None = Query(default=None),
    db: Session = Depends(get_db),
):
    return crud.list_items(db, q=q, status=status)


@app.get("/cards/{item_id}", response_model=schemas.CardResponse)
def get_card(item_id: int, db: Session = Depends(get_db)):
    item = crud.get_item(db, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return crud.to_response(item)


@app.post("/cards", response_model=schemas.CardResponse)
def create_card(payload: schemas.CardCreate, db: Session = Depends(get_db)):
    return crud.create_item(db, payload)


@app.patch("/cards/{item_id}", response_model=schemas.CardResponse)
def update_card(item_id: int, payload: schemas.CardUpdate, db: Session = Depends(get_db)):
    item = crud.get_item(db, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return crud.update_item(db, item, payload)


@app.delete("/cards/{item_id}")
def delete_card(item_id: int, db: Session = Depends(get_db)):
    item = crud.get_item(db, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    crud.delete_item(db, item)
    return {"deleted": True}


@app.get("/cards/{item_id}/history", response_model=list[schemas.PricePoint])
def card_history(item_id: int, days: int = 90, db: Session = Depends(get_db)):
    item = crud.get_item(db, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return crud.get_price_history(db, item_id=item_id, days=days)


@app.get("/dashboard", response_model=schemas.DashboardResponse)
def dashboard(db: Session = Depends(get_db)):
    return crud.dashboard(db)


@app.post("/cards/{item_id}/refresh-price", response_model=schemas.CardResponse)
async def refresh_price(item_id: int, db: Session = Depends(get_db)):
    item = crud.get_item(db, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    latest = await JustTCGClient().get_market_price(item.product_name)
    if latest is None:
        raise HTTPException(status_code=502, detail="Could not fetch price from JustTCG")

    item.selling_price = latest
    db.add(item)
    db.commit()
    db.refresh(item)
    crud.record_price_point(db, item.id, latest, source="JustTCG")
    return crud.to_response(item)


@app.post("/prices/refresh-all", response_model=schemas.BulkRefreshResult)
async def refresh_all_prices(db: Session = Depends(get_db)):
    items = db.query(CardItem).all()
    refreshed = 0
    failed = 0
    client = JustTCGClient()

    for item in items:
        latest = await client.get_market_price(item.product_name)
        if latest is None:
            failed += 1
            continue
        item.selling_price = latest
        db.add(item)
        db.commit()
        db.refresh(item)
        crud.record_price_point(db, item.id, latest, source="JustTCG")
        refreshed += 1

    return schemas.BulkRefreshResult(refreshed=refreshed, failed=failed)


@app.get("/export/csv")
def export_csv(db: Session = Depends(get_db)):
    items = db.query(CardItem).order_by(CardItem.created_at.desc()).all()

    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow([
        "product_name",
        "status",
        "purchase_price",
        "selling_price",
        "notes_sourcing",
        "source_name",
        "purchase_date",
    ])

    for i in items:
        writer.writerow([
            i.product_name,
            i.status.value,
            i.purchase_price,
            i.selling_price,
            i.notes_sourcing or "",
            i.source_name or "",
            i.purchase_date.isoformat() if i.purchase_date else "",
        ])

    out.seek(0)
    return StreamingResponse(
        iter([out.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=pokemon_tracker_export.csv"},
    )


@app.post("/import/csv", response_model=schemas.ImportResult)
async def import_csv(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Please upload a .csv file")

    content = (await file.read()).decode("utf-8", errors="ignore")
    rows, skipped = parse_import_csv(content)

    imported = 0
    for row in rows:
        payload = schemas.CardCreate(**row)
        crud.create_item(db, payload)
        imported += 1

    return schemas.ImportResult(imported=imported, skipped=skipped)
