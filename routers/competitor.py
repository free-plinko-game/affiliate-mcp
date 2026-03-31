import logging
import os

from fastapi import APIRouter
from pydantic import BaseModel

logger = logging.getLogger("affiliate-mcp.competitor")

router = APIRouter()

_global_stubs = os.getenv("USE_STUBS", "true").lower() == "true"
USE_STUBS = (os.getenv("COMPETITOR_USE_STUBS") or str(_global_stubs)).lower() == "true"

if USE_STUBS:
    from stubs.competitor_stub import analyse
else:
    from services.competitor_analysis import analyse


class CompetitorRequest(BaseModel):
    keyword: str
    country: str = "NG"
    max_competitors: int = 5


@router.post("/analyse")
async def competitor_analyse(req: CompetitorRequest):
    logger.info("competitor/analyse request: %s", req.model_dump_json())
    try:
        data = await analyse(req.keyword, req.country, req.max_competitors)
        return {"success": True, "data": data, "source": "stub" if USE_STUBS else "brave_openai"}
    except Exception as e:
        return {"success": False, "error": str(e), "source": "brave_openai"}
