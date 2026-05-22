"""
FastAPI Application Factory — Interfaces Layer

Creates and configures the FastAPI application instance.
Registers routers, exception handlers, and lifecycle hooks.
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.infrastructure.database.connection import close_pool, create_pool
from src.interfaces.http.controllers.account_controller import router as account_router
from src.interfaces.http.controllers.customer_controller import router as customer_router
from src.interfaces.http.exception_handlers import register_exception_handlers


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Manage application startup and shutdown."""
    # Startup: initialise the DB connection pool.
    await create_pool()
    yield
    # Shutdown: gracefully close the pool.
    await close_pool()


def create_app() -> FastAPI:
    """Application factory — returns a fully configured FastAPI instance."""
    app = FastAPI(
        title="Bank Application Migration API",
        description=(
            "A production-ready banking microservice built with FastAPI, PostgreSQL, "
            "and Clean Architecture. Provides customer management, account operations, "
            "and fund transfers."
        ),
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )

    # ---------------------------------------------------------------------------
    # CORS
    # ---------------------------------------------------------------------------
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:3000"],   # Next.js dev server
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ---------------------------------------------------------------------------
    # Exception handlers
    # ---------------------------------------------------------------------------
    register_exception_handlers(app)

    # ---------------------------------------------------------------------------
    # Routers
    # ---------------------------------------------------------------------------
    API_PREFIX = "/api/v1"
    app.include_router(customer_router, prefix=API_PREFIX)
    app.include_router(account_router, prefix=API_PREFIX)

    # ---------------------------------------------------------------------------
    # Health check
    # ---------------------------------------------------------------------------
    @app.get("/health", tags=["Health"])
    async def health_check() -> dict:
        return {"status": "ok", "service": "bank-api"}

    return app


# Module-level app instance for Uvicorn / Gunicorn:
#   uvicorn src.interfaces.http.app:app --reload
app = create_app()
