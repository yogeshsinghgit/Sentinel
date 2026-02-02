from passlib.context import CryptContext
from loguru import logger

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
)


def hash_password(password: str) -> str:
    try:
        password_hash = pwd_context.hash(password)
        logger.debug("Password hashed successfully")
        return password_hash
    except Exception as e:
        logger.exception("Failed to hash password")
        raise RuntimeError("Password hashing failed") from e


def verify_password(password: str, password_hash: str) -> bool:
    try:
        is_valid = pwd_context.verify(password, password_hash)
        logger.debug(f"Password verification result={is_valid}")
        return is_valid
    except Exception as e:
        logger.exception("Password verification failed")
        return False
