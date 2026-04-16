import uuid
from contextvars import ContextVar

from fastapi import Request
from loguru import logger
from starlette.middleware.base import BaseHTTPMiddleware

# Context variables for request-scoped logging (shared with services)
correlation_id_var: ContextVar[str] = ContextVar("correlation_id", default="")
user_id_var: ContextVar[str] = ContextVar("user_id", default="")


class CorrelationIdMiddleware(BaseHTTPMiddleware):
    """Middleware that adds a correlation ID to each request.

    The correlation ID is:
    - Extracted from X-Correlation-ID header if present
    - Otherwise generated as req_<12-char-hex>

    It's added to:
    - Context variable (available to all logging in that request)
    - Response header X-Correlation-ID
    """

    async def dispatch(self, request: Request, call_next):
        # Generate or extract correlation ID
        correlation_id = request.headers.get(
            "X-Correlation-ID",
            f"req_{uuid.uuid4().hex[:12]}"
        )

        # Set in context var (all logs in this request will include it)
        correlation_id_var.set(correlation_id)

        logger.debug(
            "Request started",
            correlation_id=correlation_id,
            method=request.method,
            path=request.url.path
        )

        # Process request
        response = await call_next(request)

        # Add to response headers so clients can trace their requests
        response.headers["X-Correlation-ID"] = correlation_id

        logger.debug(
            "Request completed",
            correlation_id=correlation_id,
            status_code=response.status_code
        )

        return response
