"""Stub CMS (SSH publisher) data for Sprint 0-1. Returns realistic fake data."""


async def publish(
    site_id: str,
    slug: str,
    url_prefix: str = "",
    title: str = "",
    content: str = "",
    meta_description: str = "",
) -> dict:
    prefix = url_prefix.strip("/")

    if prefix:
        path = f"/var/www/affiliate/{site_id}/{prefix}/{slug}/index.html"
        url = f"http://68.183.44.120/{prefix}/{slug}/"
    else:
        path = f"/var/www/affiliate/{site_id}/{slug}/index.html"
        url = f"http://68.183.44.120/{slug}/"

    return {
        "url": url,
        "path": path,
        "status": "published",
    }
