
import os, httpx
key = os.getenv("SERPAPI_KEY") or ""
if not key:
    print("SERPAPI_KEY not set. Edit .env or export it in your shell."); raise SystemExit(1)
params = {"engine":"google","q":"site:poe.com chat","num":5,"api_key":key}
r = httpx.get("https://serpapi.com/search.json", params=params, timeout=15)
print("HTTP", r.status_code)
print(r.json().get("search_metadata", {}))
