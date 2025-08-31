
# AI Brand Seeding — Turnkey (SerpAPI) + Query Generator

## Quickstart
```bash
unzip brand_seeding_serpapi_turnkey_with_generator.zip
cd brand_seeding_serpapi_turnkey_with_generator
./scripts/setup_mac.sh
# open .env and set SERPAPI_KEY=your_key
./scripts/run_gui.sh
```
Open http://localhost:8501

### What you get
- **GUI dashboard**: run conversations, view logs, export CSV.
- **Auto-discover (SerpAPI)**: paste queries or click Load defaults.
- **Auto-generate Discovery Queries**: builds queries from your brand/services/locations/competitors and runs them end-to-end.
- **Robust executor**: adapter-based (Poe example), semantic locators, retries, short timeouts.
- **Index checker**: SerpAPI site: queries to verify indexed mentions.
- **Debug**: headful toggle; videos saved on failures to `data/fail_videos/`.

### Ethics
Use on **public, indexable** chat UIs only. Respect site ToS.
