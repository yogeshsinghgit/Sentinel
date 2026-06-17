from __future__ import annotations
from datetime import datetime, timedelta, timezone
from typing import Optional
from jose import jwt, JWTError
from uuid import uuid4
from loguru import logger
from src.common.config.settings import get_settings

settings = get_settings()


def create_access_token(subject: str, roles: list[str], tenant_id: Optional[str]):
    jti = str(uuid4())
    now = datetime.now(tz=timezone.utc)

    payload = {
        "sub": subject,
        "jti": jti,
        "roles": roles,
        "tenant_id": tenant_id,
        "iss": settings.jwt_issuer,
        "aud": settings.jwt_audience,
        "iat": now,
        "exp": now + timedelta(minutes=settings.jwt_access_token_exp_minutes),
    }

    try:
        token = jwt.encode(
            payload,
            settings.get_private_key(),
            algorithm=settings.jwt_algorithm,
        )
        logger.info(f"Issued access token jti={jti} for user={subject}")
        return token, jti
    except Exception as e:
        logger.exception("Failed to create access token")
        raise





def verify_jwt(
    token: str,
    public_key: str,
    issuer: str,
    audience: str,
    algorithm: str,
) -> dict:
    try:
        payload = jwt.decode(
            token,
            public_key,
            algorithms=[algorithm],
            issuer=issuer,
            audience=audience,
        )
        logger.debug(f"JWT verified successfully jti={payload.get('jti')}")
        return payload
    except JWTError as e:
        logger.warning(f"JWT verification failed: {str(e)}")
        raise
