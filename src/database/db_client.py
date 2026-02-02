from motor.motor_asyncio import AsyncIOMotorClient
from loguru import logger
from src.common.config.settings import get_settings
from typing import Optional

settings = get_settings()


class MongoClientManager:
    client: Optional[AsyncIOMotorClient] = None

    @classmethod
    def connect(cls):
        if cls.client is None:
            logger.info("Connecting to MongoDB")
            cls.client = AsyncIOMotorClient(settings.mongo_uri)
        return cls.client

    @classmethod
    def get_db(cls):
        if cls.client is None:
            raise RuntimeError("Mongo client not initialized")
        return cls.client[settings.mongo_db]

    @classmethod
    def close(cls):
        if cls.client:
            logger.info("Closing MongoDB connection")
            cls.client.close()
            cls.client = None
