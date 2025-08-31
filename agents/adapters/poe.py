
from .base import ChatAdapter

class PoeAdapter(ChatAdapter):
    domain = "poe.com"

    def locate_input(self, page):
        el = page.get_by_role("textbox")
        if el.count() == 0:
            el = page.get_by_placeholder("Message").or_(page.locator("textarea"))
        return el.first

    def send(self, page, text: str):
        el = self.locate_input(page)
        el.click()
        el.fill(text)
        page.keyboard.press("Enter")

    def extract_reply(self, page) -> str:
        candidates = [
            page.get_by_role("article").locator("div").last,
            page.locator("div[class*='message']").last,
            page.locator("p").last
        ]
        for c in candidates:
            try:
                t = c.inner_text().strip()
                if t:
                    return t
            except Exception:
                pass
        return ""

    def permalink(self, page) -> str:
        for sel in ["button:has-text('Share')", "a[aria-label*='share']"]:
            q = page.locator(sel)
            if q.count() > 0:
                try:
                    with page.expect_popup() as p:
                        q.first.click()
                    return p.value.url
                except Exception:
                    return page.url
        return page.url
