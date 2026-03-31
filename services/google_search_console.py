"""Google Search Console API wrapper — queries search analytics via service account."""

import os
from datetime import datetime, timedelta, timezone

from google.oauth2 import service_account
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/webmasters.readonly"]


def get_client():
    """Return an authenticated GSC service client."""
    creds_path = os.getenv("GSC_CREDENTIALS_PATH", "./credentials/gsc.json")
    credentials = service_account.Credentials.from_service_account_file(
        creds_path, scopes=SCOPES
    )
    return build("searchconsole", "v1", credentials=credentials)


def query_search_analytics(site_url: str, keyword: str, days: int = 28) -> list[dict]:
    """Query GSC search analytics for a specific keyword, return raw row data."""
    service = get_client()
    end_date = datetime.now(timezone.utc).date()
    start_date = end_date - timedelta(days=days)

    body = {
        "startDate": start_date.isoformat(),
        "endDate": end_date.isoformat(),
        "dimensions": ["query", "page"],
        "dimensionFilterGroups": [
            {
                "filters": [
                    {
                        "dimension": "query",
                        "operator": "contains",
                        "expression": keyword.lower(),
                    }
                ]
            }
        ],
        "rowLimit": 10,
    }

    response = service.searchanalytics().query(siteUrl=site_url, body=body).execute()
    return response.get("rows", [])


def resolve_site_url(domain: str) -> str:
    """Find the GSC property URL for a domain. Checks both URL and domain properties."""
    service = get_client()
    sites = service.sites().list().execute()
    entries = sites.get("siteEntry", [])

    # Try exact matches: https://domain/, http://domain/, sc-domain:domain
    for prefix in [f"https://{domain}/", f"http://{domain}/", f"sc-domain:{domain}"]:
        for entry in entries:
            if entry["siteUrl"] == prefix:
                return prefix

    raise ValueError(f"Domain '{domain}' not found in GSC. Available: {[e['siteUrl'] for e in entries]}")


async def rank_check(domain: str, keyword: str) -> dict:
    """Check ranking position for a domain + keyword via GSC search analytics."""
    site_url = resolve_site_url(domain)
    rows = query_search_analytics(site_url, keyword)

    if not rows:
        return {
            "domain": domain,
            "keyword": keyword,
            "position": None,
            "url": None,
            "measured_at": datetime.now(timezone.utc).isoformat(),
            "impressions": 0,
            "clicks": 0,
            "note": "No data found for this keyword in the last 28 days",
        }

    best = min(rows, key=lambda r: r["position"])
    return {
        "domain": domain,
        "keyword": keyword,
        "position": round(best["position"], 1),
        "url": best["keys"][1],
        "measured_at": datetime.now(timezone.utc).isoformat(),
        "impressions": best.get("impressions", 0),
        "clicks": best.get("clicks", 0),
    }
