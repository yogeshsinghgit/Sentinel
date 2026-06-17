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

    @classmethod
    async def create(cls, user: User) -> User:
        try:
            user_dict = user.model_dump(by_alias=True)
            await cls._collection().insert_one(user_dict)
            logger.info(f"User created with id={user.id} tenant_id={user.tenant_id}")
            return user
        except Exception as e:
            logger.exception("Failed to create user")
            raise

    @classmethod
    async def count_by_tenant_id(cls, tenant_id: str) -> int:
        try:
            count = await cls._collection().count_documents({"tenant_id": tenant_id, "is_deleted": False})
            return count
        except Exception as e:
            logger.exception(f"Failed to count users for tenant={tenant_id}")
            raise

    @classmethod
    async def get_by_email_and_tenant(cls, email: str, tenant_id: str) -> Optional[User]:
        try:
            data = await cls._collection().find_one({"email": email, "tenant_id": tenant_id, "is_deleted": False})
            if not data:
                return None
            return User(**data)
        except Exception as e:
            logger.exception(f"Failed to get user by email and tenant email={email} tenant={tenant_id}")
            raise

