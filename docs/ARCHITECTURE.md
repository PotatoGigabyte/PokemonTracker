# Architecture

## Overview
PokemonTracker is split into two services:

1. Frontend (Next.js)
- Renders dashboard, forms, inventory table, and charts.
- Calls backend REST API.

2. Backend (FastAPI)
- Stores data in SQLite.
- Applies portfolio formulas.
- Integrates with JustTCG for market pricing.
- Produces analytics for charts.

## Data Model

CardItem:
- product_name
- status (In Stock, Sold, Opened)
- purchase_price
- selling_price
- notes_sourcing
- source_name
- purchase_date

PriceHistory:
- card_item_id
- price
- source
- captured_at

## Formula Engine
- projected_profit:
  - Opened => -purchase_price
  - else => selling_price - purchase_price
- total_current_money:
  - Sold => selling_price - purchase_price
  - else => -purchase_price

## Analytics
- Portfolio totals
- Status distribution
- Biggest movers
- Source ROI breakdown
- Net position timeline
