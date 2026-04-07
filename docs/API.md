# API Reference

Base URL: `http://localhost:8000`

## Health
GET `/health`

## Cards
GET `/cards?q=&status=`
GET `/cards/{id}`
POST `/cards`
PATCH `/cards/{id}`
DELETE `/cards/{id}`

## Pricing
POST `/cards/{id}/refresh-price`
POST `/prices/refresh-all`

## History
GET `/cards/{id}/history?days=90`

## Dashboard
GET `/dashboard`

## CSV
GET `/export/csv`
POST `/import/csv` (multipart file)
