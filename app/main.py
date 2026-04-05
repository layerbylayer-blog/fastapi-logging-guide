import os

from fastapi import FastAPI

from app.core.logging import setup_logging, setup_sentry
from app.middleware.correlation_id import CorrelationIdMiddleware
from app.routers import quests

# Setup logging first
environment = os.getenv("ENVIRONMENT", "development")
log_level = os.getenv("LOG_LEVEL", "INFO")
setup_logging(level=log_level, environment=environment)

# Setup Sentry (optional)
sentry_dsn = os.getenv("SENTRY_DSN")
if sentry_dsn:
    setup_sentry(dsn=sentry_dsn, environment=environment)

app = FastAPI(
    title="FastAPI Logging Guide",
    description="Logging strutturato con Loguru, Correlation IDs e Sentry",
    version="1.0.0"
)

# Add correlation ID middleware
app.add_middleware(CorrelationIdMiddleware)

# Include routers
app.include_router(quests.router, prefix="/api/v1")


@app.get("/health")
async def health():
    return {"status": "ok"}
