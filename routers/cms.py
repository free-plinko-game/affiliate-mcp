import logging
import os

from fastapi import APIRouter
from pydantic import BaseModel

logger = logging.getLogger("affiliate-mcp.cms")

router = APIRouter()

_global_stubs = os.getenv("USE_STUBS", "true").lower() == "true"
USE_STUBS = (os.getenv("CMS_USE_STUBS") or str(_global_stubs)).lower() == "true"

if USE_STUBS:
    from stubs.cms_stub import publish
else:
    from services.ssh_publisher import publish


class PublishRequest(BaseModel):
    site_id: str
    title: str
    content: str
    slug: str
    url_prefix: str = ""
    meta_description: str = ""


@router.post("/publish")
async def cms_publish(req: PublishRequest):
    logger.info("cms/publish request: site_id=%s slug=%s url_prefix=%r title=%s", req.site_id, req.slug, req.url_prefix, req.title)
    logger.info("cms/publish full body: %s", req.model_dump_json())
    try:
        data = await publish(
            req.site_id, req.slug, req.url_prefix, req.title, req.content, req.meta_description
        )
        return {"success": True, "data": data, "source": "stub" if USE_STUBS else "ssh_publisher"}
    except Exception as e:
        return {"success": False, "error": str(e), "source": "ssh_publisher"}
