# Deployment

## Option A: Docker Compose
```bash
docker compose up --build
```

Frontend: http://localhost:3000
Backend: http://localhost:8000

## Option B: Separate deploy
- Deploy backend on Render/Railway/Fly
- Deploy frontend on Vercel
- Set NEXT_PUBLIC_API_BASE to backend URL

## Production checklist
- Set JUSTTCG_API_KEY if required by your plan
- Restrict ALLOW_ORIGINS to your frontend domain
- Use managed Postgres for high volume (optional migration)
- Add authentication layer if serving multiple users
