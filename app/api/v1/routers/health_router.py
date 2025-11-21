# app/api/v1/routers/health_router.py
import logging
from fastapi import APIRouter, Depends
from app.db.mongo import get_database

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/health", tags=["health"])
async def health_check(db=Depends(get_database)):
    """
    Health check endpoint.
    - Verifies FastAPI is running.
    - Verifies MongoDB connection using `ping` command.
    """
    try:
        # Motor async ping
        await db.command("ping")
        logger.info("Health check OK: MongoDB ping successful")
        return {
            "status": "ok",
            "server": "up",
            "database": "up"
        }
    except Exception as e:
        logger.exception("Health check FAILED: MongoDB ping error")
        return {
            "status": "degraded",
            "server": "up",
            "database": "down",
            "error": str(e),
        }
