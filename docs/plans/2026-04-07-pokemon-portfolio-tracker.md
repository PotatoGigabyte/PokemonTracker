# Pokemon Portfolio Tracker Implementation Plan

> For Hermes: Execute with GSD workflow (Goal -> Steps -> Done) and stability-first checks.

Goal:
Build a production-ready Pokemon inventory/profit tracker with Next.js + FastAPI + SQLite, preserving user-provided business logic and integrating JustTCG market pricing.

Architecture:
- FastAPI backend provides CRUD, analytics, and market refresh endpoints.
- SQLite stores products and computed metrics.
- Next.js dashboard renders table + charts (net position, biggest movers, status mix).

Tech Stack:
- Backend: FastAPI, SQLAlchemy, Pydantic, httpx, pytest
- Frontend: Next.js, TypeScript, Recharts

Tasks:
1. Backend data model + formulas
2. JustTCG integration service
3. Analytics endpoints
4. Frontend dashboard + charts
5. Stability: validation, error handling, tests, seed data
