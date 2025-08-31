
from itertools import product
from typing import List

FOOTPRINTS = [
    '"ask me anything" chatbot',
    '"AI chat" "share"',
    '"share conversation" "chat"',
    '"public" "chatbot" "conversation"',
    '"chat thread"',
    '"view conversation" "chat"',
    '"shareable link" chatbot',
    '"export conversation"',
]

PLATFORM_HINTS = [
    'site:poe.com',
    'site:huggingface.co/spaces',
    'site:openassistant.io',
    'site:you.com',
    'site:perplexity.ai',
    'site:phind.com',
]

PATH_HINTS = ['chat', 'assistant', 'bot', 'spaces', 'thread', 'conversation', 'ask', 'share']

def generate_queries(brand: str, services: List[str], locations: List[str], competitors: List[str] = None, widen: bool = True) -> List[str]:
    competitors = competitors or []
    out = set()

    for fp in FOOTPRINTS:
        out.add(fp)

    for fp, srv, loc in product(FOOTPRINTS, services[:8], locations[:8]):
        out.add(f'{fp} "{srv}" "{loc}"')

    if brand:
        for fp in FOOTPRINTS:
            out.add(f'{fp} "{brand}"')
        for loc in locations[:8]:
            out.add(f'"{brand}" chatbot "{loc}"')

    for comp in competitors[:10]:
        for fp in FOOTPRINTS:
            out.add(f'{fp} "{comp}"')
        out.add(f'"{comp}" chatbot')

    if widen:
        for plat in PLATFORM_HINTS:
            out.add(f'{plat} chat')
            for ph in PATH_HINTS:
                out.add(f'{plat} {ph}')
        for plat, srv in product(PLATFORM_HINTS, services[:8]):
            out.add(f'{plat} "{srv}" chat')

    q = [q for q in out if len(q) <= 180]
    return sorted(q)[:150]
