from typing import Optional
import redis.asyncio as aioredis
from loguru import logger

from src.common.config.settings import get_settings

settings = get_settings()


class RedisClientManager:
    _client: Optional[aioredis.Redis] = None

    @classmethod
    def get_client(cls) -> aioredis.Redis:
        if cls._client is None:
            logger.info(f"Initializing Redis client connecting to {settings.redis_host}:{settings.redis_port}")
            cls._client = aioredis.Redis(
                host=settings.redis_host,
                port=settings.redis_port,
                db=settings.redis_db,
                decode_responses=True
            )
        return cls._client

    @classmethod
    async def close(cls):
        if cls._client is not None:
            logger.info("Closing Redis connection pool")
            await cls._client.aclose()
            cls._client = None

    @classmethod
    async def set_value(cls, key: str, value: str, expire_seconds: Optional[int] = None) -> bool:
        try:
            client = cls.get_client()
            await client.set(key, value, ex=expire_seconds)
            return True
        except Exception as e:
            logger.error(f"Redis set failed for key {key}: {e}")
            return False

    @classmethod
    async def get_value(cls, key: str) -> Optional[str]:
        try:
            client = cls.get_client()
            return await client.get(key)
        except Exception as e:
            logger.error(f"Redis get failed for key {key}: {e}")
            return None

    @classmethod
    async def delete_key(cls, key: str) -> bool:
        try:
            client = cls.get_client()
            result = await client.delete(key)
            return result > 0
        except Exception as e:
            logger.error(f"Redis delete failed for key {key}: {e}")
            return False

    @classmethod
    async def ping(cls) -> bool:
        try:
            client = cls.get_client()
            return await client.ping()
        except Exception as e:
            logger.error(f"Redis ping failed: {e}")
            return False
