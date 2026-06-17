from datetime import datetime, timezone
from typing import Optional
from loguru import logger

from src.database.db_client import MongoClientManager
from src.database.user_session.schema import UserSession


class UserSessionRepository:
    collection_name = "user_sessions"

    @classmethod
    def _collection(cls):
        return MongoClientManager.get_db()[cls.collection_name]

    @classmethod
    async def get_active_session(
        cls,
        user_id: str,
        app_key: str,
        access_token_jti: str,
    ) -> Optional[UserSession]:
        try:
            data = await cls._collection().find_one(
                {
                    "user_id": user_id,
                    "app_key": app_key,
                    "access_token_jti": access_token_jti,
                    "revoked_at": None,
                    "expires_at": {"$gt": datetime.now(tz=timezone.utc)},
                }
            )

            if not data:
                logger.warning(
                    f"No active session found user={user_id} jti={access_token_jti}"
                )
                return None

            return UserSession(**data)
        except Exception as e:
            logger.exception("Failed to fetch active session")
            raise

    @classmethod
    async def create(cls, session: UserSession) -> UserSession:
        try:
            await cls._collection().insert_one(session.model_dump())
            logger.info(f"User session created user={session.user_id} jti={session.access_token_jti}")
            return session
        except Exception as e:
            logger.exception("Failed to create user session")
            raise

