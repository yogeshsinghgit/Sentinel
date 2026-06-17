from datetime import datetime, timezone
from typing import Optional
from loguru import logger

from src.database.db_client import MongoClientManager
from src.database.token.schema import TokenMetadata


class TokenRepository:
    collection_name = "tokens"

    @classmethod
    def _collection(cls):
        return MongoClientManager.get_db()[cls.collection_name]

    @classmethod
    async def is_active(cls, jti: str) -> bool:
        try:
            token = await cls._collection().find_one({"jti": jti})
            if not token:
                logger.warning(f"Token jti={jti} not found")
                return False

            if token.get("revoked_at"):
                logger.warning(f"Token jti={jti} revoked")
                return False

            if token["expires_at"] < datetime.now(tz=timezone.utc):
                logger.warning(f"Token jti={jti} expired")
                return False

            return True
        except Exception as e:
            logger.exception("Token introspection failed")
            raise

    @classmethod
    async def create(cls, token_meta: TokenMetadata) -> TokenMetadata:
        try:
            await cls._collection().insert_one(token_meta.model_dump())
            logger.info(f"Token metadata recorded jti={token_meta.jti}")
            return token_meta
        except Exception as e:
            logger.exception("Failed to insert token metadata")
            raise

