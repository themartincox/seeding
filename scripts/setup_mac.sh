#!/usr/bin/env bash
set -euo pipefail
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m playwright install chromium
cp -n .env.example .env || true
echo "Setup complete. Edit .env (SERPAPI_KEY), then run: source .venv/bin/activate && streamlit run app_streamlit.py"
