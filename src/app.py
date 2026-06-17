from fastapi import FastAPI, APIRouter
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from loguru import logger

from src.common.config.settings import get_settings
from src.database.db_client import MongoClientManager
from src.redis_service.redis_client import RedisClientManager

# Routers (only health for Phase 1)
from src.domains.health_check.routes import router as health_check_router

from src.domains.clients_management.clients.routes import router as clients_router
from src.domains.authentication.routes import router as auth_router

settings = get_settings()

API_V1_PREFIX = "/api/v1"


# ---------------------------------------------------------
# Lifespan: startup & shutdown orchestration
# ---------------------------------------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"Starting Sentinel | env={settings.environment}")

    try:
        MongoClientManager.connect()
        logger.success("✓ MongoDB connection established")
    except Exception as e:
        logger.exception(f"Failed to connect to MongoDB: {e}")
        raise

    # Placeholder for future background jobs
    background_tasks = []

    try:
        yield
    finally:
        logger.info("Shutting down Sentinel")

        try:
            MongoClientManager.close()
            logger.success("✓ MongoDB connection closed")
        except Exception as e:
            logger.exception(f"Failed to close MongoDB connection: {e}")

        try:
            await RedisClientManager.close()
            logger.success("✓ Redis connection closed")
        except Exception as e:
            logger.exception(f"Failed to close Redis connection: {e}")


        # Placeholder for future background job shutdown
        if background_tasks:
            logger.warning("Background tasks cleanup not implemented yet")


# ---------------------------------------------------------
# FastAPI application
# ---------------------------------------------------------
app = FastAPI(
    title="Sentinel Authorization Service",
    description="Sentinel – Policy-driven, multi-tenant authorization platform",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
    swagger_ui_parameters={
        "defaultModelsExpandDepth": -1,
        "docExpansion": "list",
        "persistAuthorization": True,
        "displayRequestDuration": True,
    },
)


# ---------------------------------------------------------
# CORS middleware
# ---------------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------
# Routers
# ---------------------------------------------------------

# Versioned API router
api_v1_router = APIRouter()

api_v1_router.include_router(health_check_router)
api_v1_router.include_router(clients_router)
api_v1_router.include_router(auth_router)

app.include_router(api_v1_router, prefix=API_V1_PREFIX)



# ---------------------------------------------------------
# Local development entrypoint
# ---------------------------------------------------------
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "src.app:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level=settings.log_level.lower(),
    )
