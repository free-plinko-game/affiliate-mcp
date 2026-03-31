from fastapi import APIRouter, Query
from pydantic import BaseModel

from db.ledger import log_entry, get_recent

router = APIRouter()


class LedgerLogRequest(BaseModel):
    pipeline_run_id: str | None = None
    agent: str
    action: str
    input_summary: str | None = None
    output_summary: str | None = None
    target_url: str | None = None
    target_kw: str | None = None
    status: str = "completed"


@router.post("/log")
async def ledger_log(entry: LedgerLogRequest):
    try:
        data = log_entry(
            agent=entry.agent,
            action=entry.action,
            status=entry.status,
            pipeline_run_id=entry.pipeline_run_id,
            input_summary=entry.input_summary,
            output_summary=entry.output_summary,
            target_url=entry.target_url,
            target_kw=entry.target_kw,
        )
        return {"success": True, "data": data, "source": "ledger"}
    except Exception as e:
        return {"success": False, "error": str(e), "source": "ledger"}


@router.get("/recent")
async def ledger_recent(limit: int = Query(default=20, le=100)):
    try:
        entries = get_recent(limit)
        return {"success": True, "data": entries, "source": "ledger"}
    except Exception as e:
        return {"success": False, "error": str(e), "source": "ledger"}
