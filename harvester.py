
import os
import httpx
from typing import List, Set
from urllib.parse import urlparse

from finder import discover, results_to_targets_rows

SERPAPI_KEY = os.getenv("SERPAPI_KEY")
SERPAPI_ENDPOINT = "https://serpapi.com/search.json"

DEFAULT_QUERIES = [
    '"ask me anything" chatbot',
    '"powered by" "AI chat"',
    '"AI chat" "share"',
    '"share conversation" "chat"',
    '"public" "chatbot" "conversation"',
    '"chat thread" AI',
    'site:poe.com chat',
    'site:huggingface.co/spaces chat',
    'site:openassistant.io chat'
]

PREFERRED_DOMAINS = {"poe.com","huggingface.co","openassistant.io","perplexity.ai","you.com","phind.com"}
CHAT_PATH_HINTS = ["chat","bot","assistant","spaces","space","thread","conversation","ask","share"]

def _sanitize_multiline_text(text: str) -> List[str]:
    return [ln.strip() for ln in text.replace("\\n", "\n").splitlines() if ln.strip()]

def serpapi_search(query: str, count: int = 20) -> List[str]:
    if not SERPAPI_KEY:
        raise RuntimeError("SERPAPI_KEY not set")
    params = {"engine": "google", "q": query, "num": min(count, 50), "api_key": SERPAPI_KEY}
    urls = []
    with httpx.Client(timeout=25) as client:
        r = client.get(SERPAPI_ENDPOINT, params=params)
        r.raise_for_status()
        data = r.json()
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
    for kw in CHAT_PATH_HINTS:
        if kw in path: score += 2
    if any(x in domain for x in ["medium.com","reddit.com","twitter.com","x.com","youtube.com"]):
        score -= 5
    return score

def harvest(queries_text: str = "", use_defaults: bool = True, max_urls: int = 60) -> List[str]:
    queries: List[str] = []
    if use_defaults: queries.extend(DEFAULT_QUERIES)
    if queries_text: queries.extend(_sanitize_multiline_text(queries_text))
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
        if len(candidates) >= max_urls * 3:
            break
    candidates.sort(key=_score_url, reverse=True)
    return candidates[:max_urls]

def run_auto_discovery(queries_text: str = "", limit: int = 40, headless: bool = True, use_defaults: bool = True):
    urls = harvest(queries_text=queries_text, use_defaults=use_defaults, max_urls=limit)
    results = discover(urls, headless=headless)
    targets = results_to_targets_rows(results)
    return {"results": results, "targets": targets, "candidates": urls}
