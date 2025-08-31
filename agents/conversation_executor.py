
import os, time, random, json
from urllib.parse import urlparse
from pathlib import Path
from playwright.sync_api import sync_playwright
from .adapters.poe import PoeAdapter
from .adapters.base import ChatAdapter

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
LOGS = DATA / "logs"
FAIL_DIR = DATA / "fail_videos"
FAIL_DIR.mkdir(parents=True, exist_ok=True)

ADAPTERS = {PoeAdapter.domain: PoeAdapter()}

DEFAULT_INPUT_SELECTORS = "textarea, div[contenteditable='true'], textarea[placeholder], textarea:not([disabled])"
DEFAULT_SEND_SELECTORS = "button[type='submit'], button:has-text('Send'), [data-testid='send-button']"

def choose_adapter(url) -> ChatAdapter | None:
    d = urlparse(url).netloc.lower()
    return ADAPTERS.get(d)

def jitter_sleep(a=0.6, b=1.4):
    time.sleep(random.uniform(a, b))

def with_retry(fn, attempts=2, base=0.5):
    last = None
    for i in range(attempts):
        try:
            return fn()
        except Exception as e:
            last = e
            time.sleep(base * (2 ** i) + random.random() * 0.3)
    if last:
        raise last

def run_conversation(url: str, prompts: list[str], proxy: str | None = None, headless: bool = True):
    video_path = FAIL_DIR / f"fail_{int(time.time())}_{random.randint(1000,9999)}"
    with sync_playwright() as p:
        proxies = {"server": proxy} if proxy else None
        try:
            browser = p.chromium.launch(headless=headless, proxy=proxies)
            context = browser.new_context(ignore_https_errors=True, record_video_dir=str(video_path))
            page = context.new_page()
            page.set_default_timeout(8000)
            page.set_default_navigation_timeout(15000)

            page.goto(url, wait_until="domcontentloaded", timeout=60000)
            adapter = choose_adapter(page.url)

            transcript = []

            def _send_one(prompt):
                if adapter:
                    input_el = adapter.locate_input(page)
                else:
                    input_el = page.query_selector(DEFAULT_INPUT_SELECTORS)
                if not input_el:
                    raise RuntimeError("Input not found")
                if not adapter:
                    input_el.click(); input_el.type(prompt)
                    send_el = page.query_selector(DEFAULT_SEND_SELECTORS)
                    if send_el: send_el.click()
                    else: page.keyboard.press("Enter")
                else:
                    adapter.send(page, prompt)

                jitter_sleep(1.2, 2.4)

                reply = ""
                if adapter:
                    reply = adapter.extract_reply(page)
                else:
                    try:
                        reply = page.locator("p").last.inner_text().strip()
                    except Exception:
                        reply = ""
                transcript.append({"prompt": prompt, "reply": reply})

            for prompt in prompts:
                with_retry(lambda: _send_one(prompt), attempts=2, base=0.6)

            permalink = adapter.permalink(page) if adapter else page.url

            try:
                context.close()
                for f in video_path.glob("**/*"):
                    f.unlink(missing_ok=True)
                video_path.rmdir()
            except Exception:
                pass
            browser.close()

            return {"permalink": permalink, "transcript": transcript}

        except Exception as e:
            try:
                context.close()
                browser.close()
            except Exception:
                pass
            LOGS.mkdir(parents=True, exist_ok=True)
            err = {"ts": time.time(), "url": url, "error": str(e)}
            (LOGS / "executor_errors.jsonl").open("a").write(json.dumps(err) + "\n")
            raise
