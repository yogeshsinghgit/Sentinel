from fastapi import APIRouter
from datetime import datetime
from src.common.config.settings import get_settings

settings = get_settings()

router = APIRouter(
    prefix="/health",
    tags=["Health"]
)


@router.get("/")
async def health_check():
    """
    Basic health check endpoint.
    """

    logger.info("Health check endpoint called")

    return {
        "status": "healthy",
        "service": settings.app_name,
        "timestamp": datetime.now(UTC)
    }
