from datetime import datetime, timedelta, timezone
import uuid
from typing import List, Optional
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field, EmailStr
from loguru import logger

from src.common.config.settings import get_settings
from src.domains.authentication.utils.password import hash_password, verify_password
from src.domains.authentication.utils.jwt_utils import create_access_token
from src.database.clients.lib import ClientRepository
from src.database.user.schema import User
from src.database.user.lib import UserRepository
from src.database.auth_credential.lib import PasswordCredentialRepository
from src.database.token.schema import TokenMetadata
from src.database.token.lib import TokenRepository
from src.database.user_session.schema import UserSession
from src.database.user_session.lib import UserSessionRepository

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)

settings = get_settings()
password_cred_repo = PasswordCredentialRepository()


class RegisterUserRequest(BaseModel):
    client_id: str
    email: EmailStr
    password: str


class RegisterUserResponse(BaseModel):
    id: str
    email: EmailStr
    tenant_id: str
    active: bool
    created_at: datetime


class LoginUserRequest(BaseModel):
    client_id: str
    email: EmailStr
    password: str


class LoginUserResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "Bearer"


@router.post("/register", response_model=RegisterUserResponse, status_code=status.HTTP_201_CREATED)
async def register_user(payload: RegisterUserRequest):
    # 1. Fetch and validate client
    client = await ClientRepository.get_by_id(payload.client_id)
    if not client or not client.active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Client not found or inactive",
        )

    # 2. Check user registration limits
    current_users = await UserRepository.count_by_tenant_id(client.id)
    if current_users >= client.user_limit:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Registration limit reached for the subscription tier ({client.subscription_tier.upper()}). Limit: {client.user_limit} users.",
        )

    # 3. Check if user already exists under this client
    existing_user = await UserRepository.get_by_email_and_tenant(payload.email, client.id)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User already registered under this client",
        )

    # 4. Create User
    user_id = f"usr_{uuid.uuid4().hex}"
    new_user = User(
        id=user_id,
        email=payload.email,
        tenant_id=client.id,
        active=True,
        is_deleted=False,
        created_at=datetime.now(tz=timezone.utc),
    )

    try:
        await UserRepository.create(new_user)
        # Create Password Credential
        hashed = hash_password(payload.password)
        await password_cred_repo.create(user_id=user_id, password_hash=hashed)

        return RegisterUserResponse(
            id=new_user.id,
            email=new_user.email,
            tenant_id=new_user.tenant_id,
            active=new_user.active,
            created_at=new_user.created_at,
        )
    except Exception as e:
        logger.error(f"Failed to register user: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to register user.",
        )


@router.post("/login", response_model=LoginUserResponse)
async def login_user(payload: LoginUserRequest):
    # 1. Validate client
    client = await ClientRepository.get_by_id(payload.client_id)
    if not client or not client.active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Client not found or inactive",
        )

    # 2. Get user by email and tenant
    user = await UserRepository.get_by_email_and_tenant(payload.email, client.id)
    if not user or not user.active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    # 3. Verify password
    cred = await password_cred_repo.get_by_user_id(user.id)
    if not cred or cred.disabled_at or not verify_password(payload.password, cred.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    # 4. Generate Tokens
    try:
        # Generate Access Token
        access_token, access_jti = create_access_token(
            subject=user.id,
            roles=["user"],
            tenant_id=client.id,
        )

        # Generate Refresh Token
        refresh_jti = str(uuid.uuid4())
        now = datetime.now(tz=timezone.utc)
        refresh_expires = now + timedelta(days=settings.jwt_refresh_token_exp_days)

        # Record Access Token Metadata
        access_expires = now + timedelta(minutes=settings.jwt_access_token_exp_minutes)
        await TokenRepository.create(
            TokenMetadata(
                jti=access_jti,
                token_type="access",
                user_id=user.id,
                expires_at=access_expires,
            )
        )

        # Record Refresh Token Metadata
        await TokenRepository.create(
            TokenMetadata(
                jti=refresh_jti,
                token_type="refresh",
                user_id=user.id,
                expires_at=refresh_expires,
            )
        )

        # Create Session
        await UserSessionRepository.create(
            UserSession(
                user_id=user.id,
                tenant_id=client.id,
                app_key="web",
                access_token_jti=access_jti,
                refresh_token_jti=refresh_jti,
                expires_at=access_expires,
                last_activity_at=now,
            )
        )

        # For simplicity, returning access_token as the refresh token token too, or a dummy refresh token value
        return LoginUserResponse(
            access_token=access_token,
            refresh_token=refresh_jti,
        )
    except Exception as e:
        logger.error(f"Login failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Authentication failed.",
        )
