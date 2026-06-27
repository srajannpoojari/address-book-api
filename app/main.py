"""FastAPI application entrypoint for Address Book API.

Sets up logging (file + console), registers routers, and ensures the
SQLite database is created on startup. Adds a middleware that logs each
incoming request with method, path, status code and processing time.
"""
from __future__ import annotations

import os
import logging
import time
from logging.handlers import RotatingFileHandler
from typing import Callable

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.status import HTTP_500_INTERNAL_SERVER_ERROR

from app.database import Base, engine
from app.routers import router as addresses_router


LOG_DIR = os.path.join(os.getcwd(), "logs")
LOG_FILE = os.path.join(LOG_DIR, "app.log")


def setup_logging() -> None:
    """Configure logging with a rotating file handler and console handler.

    Logs include timestamp, level, logger name and message. File logs rotate
    when reaching 5MB with 5 backups kept.
    """
    os.makedirs(LOG_DIR, exist_ok=True)

    logger = logging.getLogger()
    logger.setLevel(logging.INFO)

    file_handler = RotatingFileHandler(LOG_FILE, maxBytes=5 * 1024 * 1024, backupCount=5)
    file_formatter = logging.Formatter("%(asctime)s %(levelname)s %(name)s - %(message)s")
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)

    console_handler = logging.StreamHandler()
    console_formatter = logging.Formatter("%(levelname)s - %(message)s")
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)


setup_logging()
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Address Book API",
    description="A production-quality Address Book API using FastAPI, SQLAlchemy and SQLite",
    version="1.0.0",
)
app.include_router(addresses_router)


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Middleware that logs each request and its processing time.

    We implement it as BaseHTTPMiddleware to ensure access to response
    status code after request processing. Logs method, path, processing
    time in milliseconds and status code.
    """

    async def dispatch(self, request: Request, call_next: Callable):
        start_time = time.time()
        try:
            response = await call_next(request)
        except Exception as exc:  # pragma: no cover - generic handler
            logger.exception("Unhandled exception during request processing")
            return JSONResponse(status_code=HTTP_500_INTERNAL_SERVER_ERROR, content={"detail": "Internal server error"})
        process_time = (time.time() - start_time) * 1000
        logger.info(
            "%s %s completed_in=%.2fms status_code=%s",
            request.method,
            request.url.path,
            process_time,
            getattr(response, "status_code", "-"),
        )
        return response


app.add_middleware(RequestLoggingMiddleware)


@app.on_event("startup")
def on_startup() -> None:
    """Create database tables when the application starts.

    This ensures the SQLite file and tables are created automatically on
    first run. Subsequent runs will use existing tables.
    """
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables ensured on startup")


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle Pydantic validation errors with proper logging and response."""
    logger.warning("Validation error for request %s: %s", request.url.path, exc)
    return JSONResponse(status_code=422, content={"detail": exc.errors()})


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    """Handle unhandled exceptions with logging and generic HTTP 500 response."""
    logger.exception("Unhandled exception for request %s", request.url.path)
    return JSONResponse(status_code=HTTP_500_INTERNAL_SERVER_ERROR, content={"detail": "Internal server error"})


@app.get("/health")
def health_check() -> dict:
    """Simple health check endpoint for monitoring."""
    return {"status": "ok"}
