"""Page scraper — fetches a URL and extracts clean text content with BeautifulSoup."""

import httpx
from bs4 import BeautifulSoup

MAX_TOKENS = 3000
CHARS_PER_TOKEN = 4
MIN_WORD_COUNT = 300


async def fetch_page(url: str) -> dict:
    """Fetch a page, strip boilerplate, return structured content under 3000 tokens."""
    async with httpx.AsyncClient(timeout=5.0, follow_redirects=True) as client:
        resp = await client.get(url, headers={"User-Agent": "affiliate-mcp/1.0"})
        resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "html.parser")

    # Remove boilerplate elements
    for tag in soup.find_all(["nav", "footer", "header", "script", "style", "noscript", "aside"]):
        tag.decompose()

    title = soup.title.get_text(strip=True) if soup.title else ""
    h2_headings = [h2.get_text(strip=True) for h2 in soup.find_all("h2")]
    has_table = bool(soup.find("table"))
    has_faq = any(
        "faq" in (el.get("class", []) + [el.get("id", "")])
        for el in soup.find_all(True)
    ) or any("faq" in h.lower() for h in h2_headings)

    clean_text = soup.get_text(separator=" ", strip=True)
    word_count = len(clean_text.split())

    if word_count < MIN_WORD_COUNT:
        raise ValueError(f"Page too thin ({word_count} words, minimum {MIN_WORD_COUNT})")

    # Truncate to stay under 3000 tokens
    max_chars = MAX_TOKENS * CHARS_PER_TOKEN
    if len(clean_text) > max_chars:
        clean_text = clean_text[:max_chars]

    return {
        "title": title,
        "word_count": word_count,
        "h2_headings": h2_headings,
        "has_table": has_table,
        "has_faq": has_faq,
        "clean_text": clean_text,
    }
