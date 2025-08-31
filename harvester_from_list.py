
import os
import httpx
from typing import List, Set
from urllib.parse import urlparse
from finder import discover, results_to_targets_rows

SERPAPI_KEY = os.getenv("SERPAPI_KEY")
SERPAPI_ENDPOINT = "https://serpapi.com/search.json"

PREFERRED_DOMAINS = {"poe.com","huggingface.co","openassistant.io","perplexity.ai","you.com","phind.com"}
CHAT_PATH_HINTS = ["chat","bot","assistant","spaces","space","thread","conversation","ask","share"]

def serpapi_search(query: str, count: int = 20) -> List[str]:
    if not SERPAPI_KEY:
        raise RuntimeError("SERPAPI_KEY not set")
    params = {"engine": "google", "q": query, "num": min(count, 50), "api_key": SERPAPI_KEY}
    with httpx.Client(timeout=25) as client:
        r = client.get(SERPAPI_ENDPOINT, params=params)
        r.raise_for_status()
        data = r.json()
    urls = []
    for item in data.get("organic_results", []):
        url = item.get("link", "") or item.get("formattedUrl", "")
        if url: urls.append(url)
    return urls

def _score_url(u: str) -> int:
    try:
        parsed = urlparse(u)
        domain = parsed.netloc.lower()
        path = (parsed.path or "").lower()
    except Exception:
        return 0
    score = 0
    if domain in PREFERRED_DOMAINS: score += 5
    for kw in ["chat","bot","assistant","spaces","space","thread","conversation","ask","share"]:
        if kw in path: score += 2
    if any(x in domain for x in ["medium.com","reddit.com","twitter.com","x.com","youtube.com"]):
        score -= 5
    return score

def run_auto_discovery_from_list(queries: List[str], limit: int = 60, headless: bool = True):
    seen: Set[str] = set()
    candidates: List[str] = []
    for q in queries:
        try:
            hits = serpapi_search(q, count=25)
            for u in hits:
                if u not in seen:
                    seen.add(u); candidates.append(u)
        except Exception:
            continue
        if len(candidates) >= limit * 3:
            break
    candidates.sort(key=_score_url, reverse=True)
    urls = candidates[:limit]
    results = discover(urls, headless=headless)
    targets = results_to_targets_rows(results)
    return {"results": results, "targets": targets, "candidates": urls}
