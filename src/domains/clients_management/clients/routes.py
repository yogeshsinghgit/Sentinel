from datetime import datetime, timezone
import secrets
from typing import List, Optional
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field, EmailStr
from loguru import logger

from src.database.clients.schema import Client
from src.database.clients.lib import ClientRepository
from src.database.user.lib import UserRepository

router = APIRouter(
    prefix="/admin/clients",
    tags=["Admin Client Management"],
)


class CreateClientRequest(BaseModel):
    name: str
    email: EmailStr
    subscription_tier: str = "free"  # "free" or "paid"
    allowed_redirect_uris: List[str] = []


class ClientResponse(BaseModel):
    id: str
    name: str
    email: EmailStr
    subscription_tier: str
    user_limit: int
    client_secret: str
    allowed_redirect_uris: List[str]
    active: bool
    created_at: datetime
    current_users: int = 0


@router.post("", response_model=ClientResponse, status_code=status.HTTP_201_CREATED)
async def create_client(payload: CreateClientRequest):
    tier = payload.subscription_tier.lower()
    if tier not in ["free", "paid"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="subscription_tier must be 'free' or 'paid'",
        )

    user_limit = 100 if tier == "paid" else 10

    client_id = f"cli_{secrets.token_hex(8)}"
    client_secret = f"secret_{secrets.token_hex(16)}"

    new_client = Client(
        id=client_id,
        name=payload.name,
        email=payload.email,
        subscription_tier=tier,
        user_limit=user_limit,
        client_secret=client_secret,
        allowed_redirect_uris=payload.allowed_redirect_uris,
        active=True,
        is_deleted=False,
        created_at=datetime.now(tz=timezone.utc),
    )

    try:
        await ClientRepository.create(new_client)
        return ClientResponse(
            id=new_client.id,
            name=new_client.name,
            email=new_client.email,
            subscription_tier=new_client.subscription_tier,
            user_limit=new_client.user_limit,
            client_secret=new_client.client_secret,
            allowed_redirect_uris=new_client.allowed_redirect_uris,
            active=new_client.active,
            created_at=new_client.created_at,
            current_users=0,
        )
    except Exception as e:
        logger.error(f"Failed to create client: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to register client.",
        )


@router.get("", response_model=List[ClientResponse])
async def list_clients():
    try:
        clients = await ClientRepository.get_all()
        response = []
        for client in clients:
            user_count = await UserRepository.count_by_tenant_id(client.id)
            response.append(
                ClientResponse(
                    id=client.id,
                    name=client.name,
                    email=client.email,
                    subscription_tier=client.subscription_tier,
                    user_limit=client.user_limit,
                    client_secret=client.client_secret,
                    allowed_redirect_uris=client.allowed_redirect_uris,
                    active=client.active,
                    created_at=client.created_at,
                    current_users=user_count,
                )
            )
        return response
    except Exception as e:
        logger.error(f"Failed to list clients: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve clients.",
        )


@router.get("/{client_id}", response_model=ClientResponse)
async def get_client(client_id: str):
    client = await ClientRepository.get_by_id(client_id)
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Client not found",
        )

    user_count = await UserRepository.count_by_tenant_id(client.id)
    return ClientResponse(
        id=client.id,
        name=client.name,
        email=client.email,
        subscription_tier=client.subscription_tier,
        user_limit=client.user_limit,
        client_secret=client.client_secret,
        allowed_redirect_uris=client.allowed_redirect_uris,
        active=client.active,
        created_at=client.created_at,
        current_users=user_count,
    )


@router.delete("/{client_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_client(client_id: str):
    deleted = await ClientRepository.delete(client_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Client not found or already deleted",
        )
    return
