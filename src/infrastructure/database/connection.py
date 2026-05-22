"""
Database Connection — Infrastructure Layer

Manages the asyncpg connection pool for PostgreSQL.
All configuration is sourced from environment variables — no hardcoded values.
"""

from __future__ import annotations

import os
from typing import Optional

import asyncpg


_pool: Optional[asyncpg.Pool] = None


def _get_dsn() -> str:
    return (
        f"postgresql://{os.environ['DB_USER']}:{os.environ['DB_PASSWORD']}"
        f"@{os.environ['DB_HOST']}:{os.environ.get('DB_PORT', '5432')}"
        f"/{os.environ['DB_NAME']}"
    )


async def create_pool() -> asyncpg.Pool:
    """Create and cache the global connection pool."""
    global _pool
    if _pool is None:
        _pool = await asyncpg.create_pool(
            dsn=_get_dsn(),
            min_size=int(os.environ.get("DB_POOL_MIN", "2")),
            max_size=int(os.environ.get("DB_POOL_MAX", "10")),
            command_timeout=float(os.environ.get("DB_COMMAND_TIMEOUT", "60")),
        )
    return _pool


async def close_pool() -> None:
    """Gracefully close the connection pool."""
    global _pool
    if _pool is not None:
        await _pool.close()
        _pool = None


async def get_pool() -> asyncpg.Pool:
    """Return the existing pool (must call create_pool() first)."""
    if _pool is None:
        raise RuntimeError(
            "Database pool has not been initialised. Call create_pool() on startup."
        )
    return _pool
