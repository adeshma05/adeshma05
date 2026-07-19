"""
Industrial IoT - Asset Service

FastAPI application for managing industrial assets.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
import logging
from structlog import get_logger
from structlog.types import Processor

# Import routers
from app.api import assets, health

# Configure logging
logging.basicConfig(level=logging.INFO)
logger: logging.Logger = get_logger()


def add_logging_processors(logger: logging.Logger) -> None:
    """Add custom processors to structlog logger."""
    shared_processors: list[Processor] = [
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.StackInfoRenderer(),
        structlog.dev.set_exc_info,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer(),
    ]
    logger.configure(processors=shared_processors)


# Create FastAPI app
app = FastAPI(
    title="Industrial IoT - Asset Service",
    description="API for managing industrial assets in the IIoT platform",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)

# Add middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure properly for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(GZipMiddleware, minimum_size=1000)

# Include routers
app.include_router(health.router, prefix="/api/health", tags=["health"])
app.include_router(assets.router, prefix="/api/assets", tags=["assets"])


@app.on_event("startup")
async def startup_event():
    """Startup event handler."""
    logger.info("Asset Service starting up...")
    # Initialize database connection
    from app.db import init_db
    await init_db()
    logger.info("Asset Service started successfully")


@app.on_event("shutdown")
async def shutdown_event():
    """Shutdown event handler."""
    logger.info("Asset Service shutting down...")
    # Close database connection
    from app.db import close_db
    await close_db()
    logger.info("Asset Service stopped")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
