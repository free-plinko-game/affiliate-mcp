"""Competitor analysis — orchestrates Brave search, page scraping, and OpenAI insights."""

import json
import logging
import os

import httpx

from services.brave_search import search
from services.page_scraper import fetch_page

logger = logging.getLogger("affiliate-mcp.competitor_analysis")


async def analyse(keyword: str, country: str = "NG", max_competitors: int = 5) -> dict:
    """Full pipeline: search → scrape → get insights. Returns competitors + confidence + insights."""
    urls = await search(keyword, country, max_competitors)
    logger.info("Brave returned %d URLs for '%s'", len(urls), keyword)

    scraped_pages = []
    failed_urls = []
    for url in urls:
        try:
            page = await fetch_page(url)
            page["url"] = url
            scraped_pages.append(page)
            logger.info("Scraped %s (%d words)", url, page["word_count"])
        except Exception as e:
            failed_urls.append(url)
            logger.warning("Failed to scrape %s: %s", url, e)

    pages_ok = len(scraped_pages)
    pages_failed = len(failed_urls)
    total = pages_ok + pages_failed

    if pages_ok >= 4:
        reliability = "high"
    elif pages_ok >= 2:
        reliability = f"medium — {pages_ok} of {total} pages returned content"
    else:
        reliability = f"low — only {pages_ok} of {total} pages returned content"

    confidence = {
        "pages_successfully_scraped": pages_ok,
        "pages_failed": pages_failed,
        "reliability": reliability,
    }

    if not scraped_pages:
        return {
            "keyword": keyword,
            "competitors": [],
            "insights": {"error": "No competitor pages could be scraped"},
            "confidence": confidence,
        }

    insights = await _get_insights(keyword, scraped_pages)

    competitors = [
        {
            "url": p["url"],
            "title": p["title"],
            "estimated_word_count": p["word_count"],
            "h2_headings": p["h2_headings"],
            "has_table": p["has_table"],
            "has_faq": p["has_faq"],
        }
        for p in scraped_pages
    ]

    return {
        "keyword": keyword,
        "competitors": competitors,
        "insights": insights,
        "confidence": confidence,
    }


async def _get_insights(keyword: str, scraped_pages: list[dict]) -> dict:
    """Send scraped competitor content to OpenAI GPT-4o-mini for structured analysis."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY not set")

    competitor_content = ""
    for i, page in enumerate(scraped_pages, 1):
        competitor_content += (
            f"\n--- Competitor {i}: {page.get('title', 'Unknown')} ({page.get('url', '')}) ---\n"
            f"Word count: {page.get('word_count', 0)}\n"
            f"H2 headings: {', '.join(page.get('h2_headings', []))}\n"
            f"Has table: {page.get('has_table', False)}\n"
            f"Has FAQ: {page.get('has_faq', False)}\n"
            f"Content excerpt: {page.get('clean_text', '')[:2000]}\n"
        )

    prompt = f"""You are a senior SEO strategist specialising in Nigerian betting affiliates.

Analyse these competitor pages for "{keyword}" and return JSON with:

- avg_word_count
- content_format: dominant format ("listicle", "review", "guide", "comparison")
- common_headings: list of H2/H3 patterns appearing in 2+ pages
- missing_nigerian_angles: topics a Nigerian audience needs that NO competitor covers
  (think: local payment methods, NPFL, AFCON, mobile data costs, naira fluctuation)
- weakest_competitor: url of the thinnest/lowest quality ranking page + why it's beatable
- untapped_keyword_variations: keyword phrases appearing in competitor H2s we could target
- recommended_word_count: word count needed to outrank the current top result
- recommended_structure: suggested H2 outline for a page that would outrank all of these
- strategic_recommendation: one specific, actionable decision for the next content piece

Return JSON only. Be specific and opinionated — vague analysis is useless.

Competitor content:
{competitor_content}"""

    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={
                "model": "gpt-4o-mini",
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.3,
                "response_format": {"type": "json_object"},
            },
        )
        resp.raise_for_status()

    content = resp.json()["choices"][0]["message"]["content"]
    return json.loads(content)
