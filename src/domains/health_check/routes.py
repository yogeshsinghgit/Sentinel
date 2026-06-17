from fastapi import APIRouter
from loguru import logger
from datetime import datetime, timezone

from src.common.config.settings import get_settings
from src.database.db_client import MongoClientManager
from src.redis_service.redis_client import RedisClientManager

settings = get_settings()

router = APIRouter(
    prefix="/health",
    tags=["Health"]
)


@router.get("/")
async def health_check():
    """
    Comprehensive health check endpoint verifying DB connections.
    """
    logger.info("Health check endpoint called")

    # 1. Check MongoDB Health
    mongodb_status = "down"
    try:
        await MongoClientManager.get_db().command("ping")
        mongodb_status = "up"
    except Exception as e:
        logger.error(f"MongoDB health check failed: {e}")

    # 2. Check Redis Health
    redis_status = "down"
    try:
        if await RedisClientManager.ping():
            redis_status = "up"
    except Exception as e:
        logger.error(f"Redis health check failed: {e}")

    overall_status = "healthy" if (mongodb_status == "up" and redis_status == "up") else "unhealthy"

    return {
        "status": overall_status,
        "service": settings.app_name,
        "timestamp": datetime.now(timezone.utc),
        "dependencies": {
            "mongodb": mongodb_status,
            "redis": redis_status
        }
    }