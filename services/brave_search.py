"""Brave Search API — returns top organic SERP URLs for a keyword."""

import os

import httpx

FILTERED_DOMAINS = {
    "facebook.com", "twitter.com", "x.com", "instagram.com",
    "youtube.com", "tiktok.com", "reddit.com", "wikipedia.org",
    "linkedin.com", "pinterest.com",
}


async def search(keyword: str, country: str = "NG", max_results: int = 5) -> list[str]:
    """Return top N organic result URLs from Brave Search, filtering irrelevant domains."""
    api_key = os.getenv("BRAVE_API_KEY")
    if not api_key:
        raise ValueError("BRAVE_API_KEY not set")

    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.get(
            "https://api.search.brave.com/res/v1/web/search",
            headers={"X-Subscription-Token": api_key, "Accept": "application/json"},
            params={"q": keyword, "count": max_results + 5},
        )
        resp.raise_for_status()

    results = resp.json().get("web", {}).get("results", [])

    urls = []
    for r in results:
        url = r.get("url", "")
        domain = url.split("//")[-1].split("/")[0].lower().removeprefix("www.")
        if domain not in FILTERED_DOMAINS:
            urls.append(url)
        if len(urls) >= max_results:
            break

    return urls
