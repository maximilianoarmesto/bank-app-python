"""
PostgreSQL Account Repository — Infrastructure Layer

Implements AccountRepository using asyncpg.
Maps asyncpg Record objects → Account domain entities.
All SQL is here; no SQL leaks into domain or application layers.
"""

from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional, Sequence

import asyncpg

from src.domain.entities.account import Account, AccountStatus, AccountType
from src.domain.repositories.account_repository import AccountRepository


class PostgresAccountRepository(AccountRepository):
    """asyncpg-backed implementation of AccountRepository."""

    def __init__(self, pool: asyncpg.Pool) -> None:
        self._pool = pool

    # ------------------------------------------------------------------
    # Mapping helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _row_to_entity(row: asyncpg.Record) -> Account:
        """Map a DB row to an Account domain entity."""
        return Account(
            account_id=row["account_id"],
            owner_id=row["owner_id"],
            account_type=AccountType(row["account_type"]),
            currency=row["currency"],
            balance=Decimal(str(row["balance"])),
            status=AccountStatus(row["status"]),
            iban=row["iban"],
            created_at=row["created_at"].replace(tzinfo=timezone.utc),
            updated_at=row["updated_at"].replace(tzinfo=timezone.utc),
            credit_limit=(
                Decimal(str(row["credit_limit"])) if row["credit_limit"] is not None else None
            ),
        )

    # ------------------------------------------------------------------
    # Write operations
    # ------------------------------------------------------------------

    async def save(self, account: Account) -> None:
        async with self._pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO accounts (
                    account_id, owner_id, account_type, currency,
                    balance, status, iban, created_at, updated_at, credit_limit
                ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10)
                """,
                account.account_id,
                account.owner_id,
                account.account_type.value,
                account.currency,
                account.balance,
                account.status.value,
                account.iban,
                account.created_at,
                account.updated_at,
                account.credit_limit,
            )

    async def update(self, account: Account) -> None:
        async with self._pool.acquire() as conn:
            await conn.execute(
                """
                UPDATE accounts
                SET balance      = $1,
                    status       = $2,
                    updated_at   = $3,
                    credit_limit = $4
                WHERE account_id = $5
                """,
                account.balance,
                account.status.value,
                account.updated_at,
                account.credit_limit,
                account.account_id,
            )

    async def delete(self, account_id: str) -> None:
        async with self._pool.acquire() as conn:
            await conn.execute(
                "DELETE FROM accounts WHERE account_id = $1",
                account_id,
            )

    # ------------------------------------------------------------------
    # Read operations
    # ------------------------------------------------------------------

    async def find_by_id(self, account_id: str) -> Optional[Account]:
        async with self._pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT * FROM accounts WHERE account_id = $1",
                account_id,
            )
        return self._row_to_entity(row) if row else None

    async def find_by_iban(self, iban: str) -> Optional[Account]:
        async with self._pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT * FROM accounts WHERE iban = $1",
                iban,
            )
        return self._row_to_entity(row) if row else None

    async def find_by_owner(self, owner_id: str) -> Sequence[Account]:
        async with self._pool.acquire() as conn:
            rows = await conn.fetch(
                "SELECT * FROM accounts WHERE owner_id = $1 ORDER BY created_at DESC",
                owner_id,
            )
        return [self._row_to_entity(row) for row in rows]

    async def find_by_status(self, status: AccountStatus) -> Sequence[Account]:
        async with self._pool.acquire() as conn:
            rows = await conn.fetch(
                "SELECT * FROM accounts WHERE status = $1 ORDER BY created_at DESC",
                status.value,
            )
        return [self._row_to_entity(row) for row in rows]

    async def exists(self, account_id: str) -> bool:
        async with self._pool.acquire() as conn:
            result = await conn.fetchval(
                "SELECT EXISTS(SELECT 1 FROM accounts WHERE account_id = $1)",
                account_id,
            )
        return bool(result)
