# Pokemon Portfolio Tracker (Next.js + FastAPI + SQLite)

A stable, API-driven tracker for sealed Pokemon products and cards using your requested rules:
- Status-aware profit logic (`In Stock`, `Sold`, `Opened`)
- Realized cash-flow logic (`Total Current Money`)
- Portfolio aggregates and chart-ready analytics
- JustTCG market price refresh integration

## Stack
- Frontend: Next.js 14 (App Router)
- Backend: FastAPI + SQLAlchemy
- DB: SQLite
- Charts: Recharts

## Quick Start

### 1) Backend
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 2) Frontend
```bash
cd frontend
npm install
npm run dev
```

Open: http://localhost:3000

Backend API docs: http://localhost:8000/docs

## Env Configuration
Create `backend/.env`:
```env
DATABASE_URL=sqlite:///./pokemon_tracker.db
JUSTTCG_API_BASE=https://api.justtcg.com
JUSTTCG_API_KEY=
```

If JustTCG auth is not required for your endpoint, leave `JUSTTCG_API_KEY` blank.

## Rules Implemented
- Projected Profit:
  - Opened => `-purchase_price`
  - In Stock/Sold => `selling_price - purchase_price`
- Total Current Money:
  - Sold => `selling_price - purchase_price`
  - In Stock/Opened => `-purchase_price`

## Stability Notes
- Pydantic schema validation
- Strong enum for `Status`
- Graceful JustTCG failure handling
- Unit tests for core portfolio math
