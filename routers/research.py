from fastapi import APIRouter

router = APIRouter()


@router.get("/status")
async def research_status():
    return {
        "success": True,
        "data": {"message": "Research router placeholder — not yet implemented"},
        "source": "research",
    }
