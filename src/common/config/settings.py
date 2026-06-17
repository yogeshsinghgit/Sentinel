from pydantic_settings import BaseSettings
from functools import lru_cache
from loguru import logger


class Settings(BaseSettings):
    # App
    app_name: str = "sentinel"
    environment: str = "local"

    # Mongo
    mongo_uri: str
    mongo_db: str = "sentinel"

    # Redis
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0

    host: str
    port: int
    debug: bool
    log_level: str


    # JWT
    jwt_issuer: str = "sentinel-auth"
    jwt_audience: str = "sentinel-services"
    jwt_algorithm: str = "RS256"
    jwt_access_token_exp_minutes: int = 15
    jwt_refresh_token_exp_days: int = 30

    jwt_private_key: str
    jwt_public_key: str

    class Config:
        env_file = ".env"
        extra = "ignore"

    def get_public_key(self) -> str:
        logger.debug("Fetching JWT public key")
        return self.jwt_public_key

    def get_private_key(self) -> str:
        logger.debug("Fetching JWT private key")
        return self.jwt_private_key


@lru_cache
def get_settings() -> Settings:
    logger.info("Loading application settings")
    return Settings()
