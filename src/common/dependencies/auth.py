from typing import Optional
from fastapi import Header, HTTPException, status
from loguru import logger

from src.common.config.settings import get_settings
from src.domains.authentication.utils.verify_jwt import verify_jwt
from src.domains.authentication.service import introspect_token
from src.database.user_session.lib import UserSessionRepository
from src.database.user.lib import UserRepository

settings = get_settings()


async def get_current_user(
    authorization: Optional[str] = Header(None, alias="Authorization"),
):
    # --------------------------------------------------
    # 1. Extract Bearer token
    # --------------------------------------------------
    if not authorization:
        logger.warning("Missing Authorization header")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)

    parts = authorization.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        logger.warning("Invalid Authorization header format")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)

    token = parts[1]

    # --------------------------------------------------
    # 2. Verify JWT
    # --------------------------------------------------
    try:
        payload = verify_jwt(
            token=token,
            public_key=settings.get_public_key(),
            issuer=settings.jwt_issuer,
            audience=settings.jwt_audience,
            algorithm=settings.jwt_algorithm,
        )
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)

    # --------------------------------------------------
    # 3. Validate required claims
    # --------------------------------------------------
    user_id = payload.get("sub")
    jti = payload.get("jti")
    app_key = payload.get("app_key", "web")

    if not user_id or not jti:
        logger.warning("Missing required JWT claims")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)

    # --------------------------------------------------
    # 4. Introspect token
    # --------------------------------------------------
    # (Check the server-side token registry and tell me whether this token is still active.)
    introspection = await introspect_token(jti)
    if not introspection.active:
        logger.warning(f"Token revoked jti={jti}")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)

    # --------------------------------------------------
    # 5. Validate session
    # --------------------------------------------------
    session = await UserSessionRepository.get_active_session(
        user_id=user_id,
        app_key=app_key,
        access_token_jti=jti,
    )

    if not session:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)

    # --------------------------------------------------
    # 6. Load user
    # --------------------------------------------------
    user = await UserRepository.get_by_id(user_id)
    if not user or not user.active or user.is_deleted:
        logger.warning(f"Inactive or deleted user id={user_id}")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)

    # --------------------------------------------------
    # 7. Trusted identity
    # --------------------------------------------------
    logger.debug(f"Authenticated user id={user_id}")
    return user
