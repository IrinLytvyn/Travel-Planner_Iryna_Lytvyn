import requests
from django.core.cache import cache

ARTIC_BASE = "https://api.artic.edu/api/v1"
CACHE_TTL_SECONDS = 60 * 60


class ArticAPIError(Exception):
    pass


def fetch_artwork(external_id: int) -> dict | None:
    """
    Returns artwork JSON (data...) if exists, else None.
    Cached to reduce calls.
    """
    cache_key = f"artic:artwork:{external_id}"
    cached = cache.get(cache_key)
    if cached is not None:
        return cached

    url = f"{ARTIC_BASE}/artworks/{external_id}"
    try:
        resp = requests.get(url, timeout=8)
    except requests.RequestException as e:
        raise ArticAPIError("Failed to reach Art Institute API") from e

    if resp.status_code == 404:
        cache.set(cache_key, None, CACHE_TTL_SECONDS)
        return None

    if resp.status_code >= 400:
        raise ArticAPIError(f"Art Institute API error: {resp.status_code}")

    payload = resp.json()
    data = payload.get("data")
    cache.set(cache_key, data, CACHE_TTL_SECONDS)
    return data
