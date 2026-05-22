"""
PostgreSQL Transaction Repository — Infrastructure Layer

Implements TransactionRepository using asyncpg.
Transactions are append-only; there is intentionally no UPDATE method.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Optional, Sequence

import asyncpg

from src.domain.entities.transaction import Transaction, TransactionStatus, TransactionType
from src.domain.repositories.transaction_repository import TransactionRepository
from src.domain.value_objects.money import Money


class PostgresTransactionRepository(TransactionRepository):
    """asyncpg-backed implementation of TransactionRepository."""

    def __init__(self, pool: asyncpg.Pool) -> None:
        self._pool = pool

    @staticmethod
    def _row_to_entity(row: asyncpg.Record) -> Transaction:
        metadata = row["metadata"]
        if isinstance(metadata, str):
            metadata = json.loads(metadata)
        return Transaction(
            transaction_id=row["transaction_id"],
            account_id=row["account_id"],
            transaction_type=TransactionType(row["transaction_type"]),
            amount=Money(row["amount"], row["currency"]),
            status=TransactionStatus(row["status"]),
            created_at=row["created_at"].replace(tzinfo=timezone.utc),
            reference=row["reference"],
            counterpart_account_id=row["counterpart_account_id"],
            description=row["description"],
            metadata=metadata or {},
        )

    async def save(self, transaction: Transaction) -> None:
        async with self._pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO transactions (
                    transaction_id, account_id, transaction_type,
                    amount, currency, status, reference,
                    created_at, counterpart_account_id, description, metadata
                ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11)
                """,
                transaction.transaction_id,
                transaction.account_id,
                transaction.transaction_type.value,
                transaction.amount.amount,
                transaction.amount.currency,
                transaction.status.value,
                transaction.reference,
                transaction.created_at,
                transaction.counterpart_account_id,
                transaction.description,
                json.dumps(transaction.metadata) if transaction.metadata else None,
            )

    async def find_by_id(self, transaction_id: str) -> Optional[Transaction]:
        async with self._pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT * FROM transactions WHERE transaction_id = $1",
                transaction_id,
            )
        return self._row_to_entity(row) if row else None

    async def find_by_account(
        self,
        account_id: str,
        limit: int = 50,
        offset: int = 0,
    ) -> Sequence[Transaction]:
        async with self._pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT * FROM transactions
                WHERE account_id = $1
                ORDER BY created_at DESC
                LIMIT $2 OFFSET $3
                """,
                account_id,
                limit,
                offset,
            )
        return [self._row_to_entity(row) for row in rows]

    async def find_by_reference(self, reference: str) -> Optional[Transaction]:
        async with self._pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT * FROM transactions WHERE reference = $1",
                reference,
            )
        return self._row_to_entity(row) if row else None

    async def find_by_status(
        self,
        status: TransactionStatus,
        limit: int = 100,
    ) -> Sequence[Transaction]:
        async with self._pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT * FROM transactions
                WHERE status = $1
                ORDER BY created_at ASC
                LIMIT $2
                """,
                status.value,
                limit,
            )
        return [self._row_to_entity(row) for row in rows]

    async def find_by_account_and_date_range(
        self,
        account_id: str,
        from_date: datetime,
        to_date: datetime,
    ) -> Sequence[Transaction]:
        async with self._pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT * FROM transactions
                WHERE account_id = $1
                  AND created_at >= $2
                  AND created_at <= $3
                ORDER BY created_at DESC
                """,
                account_id,
                from_date,
                to_date,
            )
        return [self._row_to_entity(row) for row in rows]

    async def count_by_account(self, account_id: str) -> int:
        async with self._pool.acquire() as conn:
            result = await conn.fetchval(
                "SELECT COUNT(*) FROM transactions WHERE account_id = $1",
                account_id,
            )
        return int(result or 0)
