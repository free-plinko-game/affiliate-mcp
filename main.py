import os

from dotenv import load_dotenv
from fastapi import FastAPI

load_dotenv()

from routers import seo, analytics, cms, competitor, ledger, research

app = FastAPI(title="affiliate-mcp", version="0.1.0")

app.include_router(seo.router, prefix="/tools/seo", tags=["seo"])
app.include_router(analytics.router, prefix="/tools/analytics", tags=["analytics"])
app.include_router(cms.router, prefix="/tools/cms", tags=["cms"])
app.include_router(competitor.router, prefix="/tools/competitor", tags=["competitor"])
app.include_router(ledger.router, prefix="/tools/ledger", tags=["ledger"])
app.include_router(research.router, prefix="/tools/research", tags=["research"])


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "use_stubs": os.getenv("USE_STUBS", "true").lower() == "true",
    }


if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv("PORT", "8001"))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)
