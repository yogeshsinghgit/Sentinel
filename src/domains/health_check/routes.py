from fastapi import APIRouter
from loguru import logger
from datetime import datetime, timezone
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
        "timestamp": datetime.now(timezone.utc)
    }


# Add mongodb health check router

# Add redis health check router

# Add celery and RabbitMQ health check router