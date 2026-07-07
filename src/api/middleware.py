"""FastAPI Middleware for logging and error handling"""

import logging
import time
import uuid
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger(__name__)


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Middleware for logging all requests and responses"""

    async def dispatch(self, request: Request, call_next):
        """Process request and response

        Args:
            request: HTTP request
            call_next: Next middleware

        Returns:
            HTTP response
        """
        # Generate request ID
        request_id = str(uuid.uuid4())[:8]
        request.state.request_id = request_id

        # Log request
        start_time = time.time()
        logger.info(
            f"[{request_id}] {request.method} {request.url.path} - "
            f"Client: {request.client.host if request.client else 'unknown'}"
        )

        try:
            response = await call_next(request)
            process_time = time.time() - start_time

            # Log response
            logger.info(
                f"[{request_id}] Response: {response.status_code} - "
                f"Duration: {process_time:.2f}s"
            )

            # Add request ID to response headers
            response.headers["X-Request-ID"] = request_id
            response.headers["X-Process-Time"] = str(process_time)

            return response

        except Exception as e:
            process_time = time.time() - start_time
            logger.error(
                f"[{request_id}] Error: {str(e)} - "
                f"Duration: {process_time:.2f}s",
                exc_info=True
            )
            raise


class ErrorHandlingMiddleware(BaseHTTPMiddleware):
    """Middleware for consistent error handling"""

    async def dispatch(self, request: Request, call_next):
        """Handle errors gracefully

        Args:
            request: HTTP request
            call_next: Next middleware

        Returns:
            HTTP response
        """
        try:
            response = await call_next(request)
            return response

        except Exception as e:
            request_id = getattr(request.state, "request_id", "unknown")
            logger.error(f"[{request_id}] Unhandled exception: {str(e)}", exc_info=True)

            return JSONResponse(
                status_code=500,
                content={
                    "error": "Internal Server Error",
                    "message": str(e),
                    "request_id": request_id
                },
                headers={"X-Request-ID": request_id}
            )


def setup_middleware(app: FastAPI):
    """Set up all middleware for the FastAPI app

    Args:
        app: FastAPI application instance
    """
    # Add middleware (in reverse order of execution)
    app.add_middleware(ErrorHandlingMiddleware)
    app.add_middleware(RequestLoggingMiddleware)

    logger.info("Middleware setup completed")
