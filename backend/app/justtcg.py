import httpx
from .config import settings


class JustTCGClient:
    async def get_market_price(self, product_name: str) -> float | None:
        headers = {"Accept": "application/json"}
        if settings.justtcg_api_key:
            headers["Authorization"] = f"Bearer {settings.justtcg_api_key}"
            headers["X-API-Key"] = settings.justtcg_api_key

        base = settings.justtcg_api_base.rstrip('/')
        candidate_routes = [
            (f"{base}/v1/search", {"q": product_name, "game": "pokemon", "limit": 1}),
            (f"{base}/search", {"q": product_name, "game": "pokemon", "limit": 1}),
        ]

        async with httpx.AsyncClient(timeout=12) as client:
            for url, params in candidate_routes:
                try:
                    resp = await client.get(url, params=params, headers=headers)
                    if resp.status_code >= 400:
                        continue
                    price = self._extract_price(resp.json())
                    if price is not None:
                        return price
                except Exception:
                    continue
        return None

    @staticmethod
    def _extract_price(payload) -> float | None:
        if isinstance(payload, dict):
            direct_candidates = ["price", "marketPrice", "market_price", "tcgplayer_price"]
            for k in direct_candidates:
                val = payload.get(k)
                if isinstance(val, (int, float)):
                    return float(val)

            data = payload.get("data")
            if isinstance(data, list) and data:
                top = data[0]
                if isinstance(top, dict):
                    for k in direct_candidates:
                        val = top.get(k)
                        if isinstance(val, (int, float)):
                            return float(val)
        return None
