"""Stub analytics data for Sprint 0-1. Returns realistic fake data."""

import random


async def get_traffic(site_id: str, date_range: str = "last_30_days") -> dict:
    sessions = random.randint(2000, 8000)
    return {
        "site_id": site_id,
        "date_range": date_range,
        "sessions": sessions,
        "users": int(sessions * random.uniform(0.80, 0.95)),
        "bounce_rate": round(random.uniform(0.40, 0.75), 2),
    }
