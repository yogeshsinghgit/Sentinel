from loguru import logger
from src.database.token.lib import TokenRepository


class IntrospectionResult:
    def __init__(self, active: bool):
        self.active = active


async def introspect_token(token_jti: str) -> IntrospectionResult:
    try:
        active = await TokenRepository.is_active(token_jti)
        logger.debug(f"Token introspection jti={token_jti} active={active}")
        return IntrospectionResult(active=active)
    except Exception as e:
        logger.exception("Token introspection service failed")
        raise
