# PokemonTracker (Consumer Ready)

A production-style Pokemon portfolio tracker for sealed products and card assets.

Core value:
- Track inventory, realized cash flow, and projected gains.
- Refresh live prices from JustTCG.
- Visualize what is changing the most.
- Import/export via CSV.

Tech stack:
- Frontend: Next.js 14 + TypeScript + Recharts
- Backend: FastAPI + SQLAlchemy + SQLite
- CI: GitHub Actions (backend tests + frontend build)

## Business Rules (as requested)

Status options:
- In Stock
- Sold
- Opened

Projected Profit:
- If Opened: `-purchase_price`
- Else: `selling_price - purchase_price`

Total Current Money (Cash Flow):
- If Sold: `selling_price - purchase_price`
- Else: `-purchase_price`

## Quickstart

### Backend
```bash
cd backend
python3 -m pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

Open:
- App: http://localhost:3000
- API docs: http://localhost:8000/docs

## Environment

Backend `.env` example:
```env
DATABASE_URL=sqlite:///./pokemon_tracker.db
JUSTTCG_API_BASE=https://api.justtcg.com
JUSTTCG_API_KEY=
ALLOW_ORIGINS=http://localhost:3000
```

Frontend `.env.local` example:
```env
NEXT_PUBLIC_API_BASE=http://localhost:8000
```

## Features

- Inventory CRUD
- Status-aware formulas
- Portfolio dashboard cards
- Biggest movers chart
- Status mix chart
- Source ROI chart
- Trend chart from price history
- Single-item and bulk price refresh
- CSV import/export

## Repository docs

- docs/ARCHITECTURE.md
- docs/API.md
- docs/USER_GUIDE.md
- docs/DEPLOYMENT.md
- docs/plans/2026-04-07-gsd-consumer-release.md
