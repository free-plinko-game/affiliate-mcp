import os

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()

USE_STUBS = os.getenv("USE_STUBS", "true").lower() == "true"
GSC_USE_STUBS = (os.getenv("GSC_USE_STUBS") or str(USE_STUBS)).lower() == "true"

# keyword_research always uses stubs (no Ahrefs key at MVP)
from stubs.seo_stub import keyword_research

if GSC_USE_STUBS:
    from stubs.seo_stub import rank_check
else:
    from services.google_search_console import rank_check


class KeywordResearchRequest(BaseModel):
    keyword: str
    country: str = "GB"


class RankCheckRequest(BaseModel):
    domain: str
    keyword: str


@router.post("/keyword-research")
async def seo_keyword_research(req: KeywordResearchRequest):
    try:
        data = await keyword_research(req.keyword, req.country)
        return {"success": True, "data": data, "source": "stub"}
    except Exception as e:
        return {"success": False, "error": str(e), "source": "ahrefs"}


@router.post("/rank-check")
async def seo_rank_check(req: RankCheckRequest):
    try:
        data = await rank_check(req.domain, req.keyword)
        return {"success": True, "data": data, "source": "stub" if GSC_USE_STUBS else "gsc"}
    except Exception as e:
        return {"success": False, "error": str(e), "source": "gsc"}
