
import os
from typing import Optional, Tuple
import httpx

SERPAPI_KEY = os.getenv("SERPAPI_KEY")
SERPAPI_ENDPOINT = "https://serpapi.com/search.json"

def is_indexed_serpapi(brand: str, domain: str, permalink: str) -> Tuple[bool, Optional[int], Optional[str]]:
    if not SERPAPI_KEY:
        return (False, None, None)
    q = f'site:{domain} "{brand}"'
    params = {"engine": "google", "q": q, "num": 50, "api_key": SERPAPI_KEY}
    with httpx.Client(timeout=25) as client:
        r = client.get(SERPAPI_ENDPOINT, params=params)
        r.raise_for_status()
        data = r.json()
    results = data.get("organic_results", [])
    for i, item in enumerate(results, start=1):
        url = item.get("link", "") or item.get("formattedUrl", "")
        if not url: continue
        if permalink in url or url.startswith(permalink):
            snippet = item.get("snippet") or item.get("title") or ""
            return (True, i, snippet)
    return (False, None, None)
