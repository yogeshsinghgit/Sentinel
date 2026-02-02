from typing import Optional
from loguru import logger

from src.database.db_client import MongoClientManager
from src.database.user.schema import User


class UserRepository:
    collection_name = "users"

    @classmethod
    def _collection(cls):
        return MongoClientManager.get_db()[cls.collection_name]

    @classmethod
    async def get_by_id(cls, user_id: str) -> Optional[User]:
        try:
            data = await cls._collection().find_one({"_id": user_id})
            if not data:
                logger.warning(f"User not found id={user_id}")
                return None
            return User(**data)
        except Exception as e:
            logger.exception("Failed to fetch user")
            raise
