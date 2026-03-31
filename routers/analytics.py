import os

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()

USE_STUBS = os.getenv("USE_STUBS", "true").lower() == "true"

if USE_STUBS:
    from stubs.analytics_stub import get_traffic
else:
    from services.ga4 import get_traffic


class TrafficRequest(BaseModel):
    site_id: str
    date_range: str = "last_30_days"


@router.post("/traffic")
async def analytics_traffic(req: TrafficRequest):
    try:
        data = await get_traffic(req.site_id, req.date_range)
        return {"success": True, "data": data, "source": "stub" if USE_STUBS else "ga4"}
    except Exception as e:
        return {"success": False, "error": str(e), "source": "ga4"}
