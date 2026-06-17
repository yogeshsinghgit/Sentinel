from datetime import datetime, timezone
from loguru import logger
from typing import Optional

from src.database.db_client import MongoClientManager
from src.database.auth_credential.schema import PasswordCredential


class PasswordCredentialRepository:
    collection_name = "password_credentials"

    def _collection(self):
        db = MongoClientManager.get_db()
        return db[self.collection_name]

    
    def _now(self):
        return datetime.now(tz=timezone.utc)

    async def create(
        self,
        user_id: str,
        password_hash: str,
    ) -> PasswordCredential:
        now = self._now()

        credential = PasswordCredential(
            user_id=user_id,
            password_hash=password_hash,
            created_at=now,
            last_rotated_at=now,
        )

        try:
            await self._collection().insert_one(credential.model_dump())
            logger.info(f"Password credential created for user={user_id}")
            return credential
        except Exception as e:
            logger.exception("Failed to create password credential")
            raise

    async def get_by_user_id(self, user_id: str) -> Optional[PasswordCredential]:
        try:
            data = await self._collection().find_one({"user_id": user_id})
            if not data:
                logger.warning(f"No password credential found for user={user_id}")
                return None
            return PasswordCredential(**data)
        except Exception as e:
            logger.exception("Failed to fetch password credential")
            raise

    async def disable(self, user_id: str):
        try:
            await self._collection().update_one(
                {"user_id": user_id},
                {"$set": {"disabled_at": self._now()}},
            )
            logger.info(f"Password credential disabled for user={user_id}")
        except Exception as e:
            logger.exception("Failed to disable password credential")
            raise
