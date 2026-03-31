"""Stub SEO data for Sprint 0-1. Returns realistic fake data."""

import random


async def keyword_research(keyword: str, country: str = "GB") -> dict:
    return {
        "keyword": keyword,
        "country": country,
        "volume": random.choice([720, 1900, 3600, 8100, 14800]),
        "difficulty": random.randint(20, 75),
        "cpc": round(random.uniform(0.50, 5.00), 2),
        "related": [
            f"{keyword} review",
            f"best {keyword}",
            f"{keyword} 2026",
            f"{keyword} UK",
            f"{keyword} comparison",
        ],
    }


async def rank_check(domain: str, keyword: str) -> dict:
    return {
        "domain": domain,
        "keyword": keyword,
        "position": random.randint(5, 80),
        "url": f"https://{domain}/{keyword.replace(' ', '-').lower()}",
        "measured_at": "2026-03-30T12:00:00Z",
    }
