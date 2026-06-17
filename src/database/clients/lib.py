from datetime import datetime, timezone
from typing import Optional, List
from loguru import logger

from src.database.db_client import MongoClientManager
from src.database.clients.schema import Client


class ClientRepository:
    collection_name = "clients"

    @classmethod
    def _collection(cls):
        return MongoClientManager.get_db()[cls.collection_name]

    @classmethod
    async def create(cls, client: Client) -> Client:
        try:
            client_dict = client.model_dump(by_alias=True)
            await cls._collection().insert_one(client_dict)
            logger.info(f"Client created with id={client.id}")
            return client
        except Exception as e:
            logger.exception("Failed to create client")
            raise

    @classmethod
    async def get_by_id(cls, client_id: str) -> Optional[Client]:
        try:
            data = await cls._collection().find_one({"_id": client_id, "is_deleted": False})
            if not data:
                logger.warning(f"Client not found id={client_id}")
                return None
            return Client(**data)
        except Exception as e:
            logger.exception("Failed to fetch client")
            raise

    @classmethod
    async def get_all(cls) -> List[Client]:
        try:
            cursor = cls._collection().find({"is_deleted": False})
            clients = []
            async for data in cursor:
                clients.append(Client(**data))
            return clients
        except Exception as e:
            logger.exception("Failed to fetch all clients")
            raise

    @classmethod
    async def delete(cls, client_id: str) -> bool:
        try:
            result = await cls._collection().update_one(
                {"_id": client_id},
                {"$set": {"is_deleted": True, "active": False}}
            )
            return result.modified_count > 0
        except Exception as e:
            logger.exception(f"Failed to delete client id={client_id}")
            raise
