import httpx
from .config import settings


class JustTCGClient:
    """
    Adapter for JustTCG free API.
    Because endpoints may vary by plan/version, parser is defensive.
    Expected examples the parser handles:
    - {"data": [{"marketPrice": 123.45}]}
    - {"data": [{"price": 123.45}]}
    - {"price": 123.45}
    """

    async def get_market_price(self, product_name: str) -> float | None:
        headers = {}
        if settings.justtcg_api_key:
            headers["Authorization"] = f"Bearer {settings.justtcg_api_key}"

        # Adjust endpoint to your exact JustTCG docs if needed.
        # This generic search route is intentionally configurable.
        url = f"{settings.justtcg_api_base.rstrip('/')}/v1/search"
        params = {"q": product_name, "game": "pokemon", "limit": 1}

        try:
            async with httpx.AsyncClient(timeout=12) as client:
                resp = await client.get(url, params=params, headers=headers)
                resp.raise_for_status()
                payload = resp.json()
        except Exception:
            return None

        # Defensive extraction
        if isinstance(payload, dict):
            if isinstance(payload.get("price"), (int, float)):
                return float(payload["price"])

            data = payload.get("data")
            if isinstance(data, list) and data:
                top = data[0]
                if isinstance(top, dict):
                    for key in ["marketPrice", "market_price", "price", "tcgplayer_price"]:
                        val = top.get(key)
                        if isinstance(val, (int, float)):
                            return float(val)

        return None
