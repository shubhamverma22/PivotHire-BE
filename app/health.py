from fastapi import APIRouter, Depends
from app.db.mongo import get_db

router = APIRouter()

@router.get("/health", tags=["Health"])
async def health_check(db=Depends(get_db)):
    try:
        # Ping the database to confirm connection
        await db.command("ping")
        return {"status": "ok", "mongo": "connected"}
    except Exception as e:
        return {"status": "error", "mongo": "not_connected", "details": str(e)}
