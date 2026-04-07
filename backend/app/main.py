from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from .database import Base, engine, get_db
from . import crud, schemas
from .justtcg import JustTCGClient
from .seed import seed_if_empty

app = FastAPI(title="Pokemon Portfolio Tracker API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)


@app.on_event("startup")
def startup_seed() -> None:
    db = next(get_db())
    try:
        seed_if_empty(db)
    finally:
        db.close()


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/cards", response_model=list[schemas.CardResponse])
def list_cards(db: Session = Depends(get_db)):
    return crud.list_items(db)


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


@app.get("/dashboard", response_model=schemas.DashboardResponse)
def dashboard(db: Session = Depends(get_db)):
    return crud.dashboard(db)


@app.post("/cards/{item_id}/refresh-price", response_model=schemas.CardResponse)
async def refresh_price(item_id: int, db: Session = Depends(get_db)):
    item = crud.get_item(db, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    client = JustTCGClient()
    latest = await client.get_market_price(item.product_name)

    if latest is None:
        raise HTTPException(status_code=502, detail="Could not fetch price from JustTCG")

    item.selling_price = latest
    return crud.update_item(db, item, schemas.CardUpdate(selling_price=latest))
