"""
PostgreSQL Customer Repository — Infrastructure Layer

Implements CustomerRepository using asyncpg.
"""

from __future__ import annotations

from datetime import timezone
from typing import Optional, Sequence

import asyncpg

from src.domain.entities.customer import Customer, KYCStatus
from src.domain.repositories.customer_repository import CustomerRepository
from src.domain.value_objects.email import Email


class PostgresCustomerRepository(CustomerRepository):
    """asyncpg-backed implementation of CustomerRepository."""

    def __init__(self, pool: asyncpg.Pool) -> None:
        self._pool = pool

    @staticmethod
    def _row_to_entity(row: asyncpg.Record) -> Customer:
        return Customer(
            customer_id=row["customer_id"],
            first_name=row["first_name"],
            last_name=row["last_name"],
            email=Email(row["email"]),
            date_of_birth=row["date_of_birth"],
            national_id=row["national_id"],
            kyc_status=KYCStatus(row["kyc_status"]),
            created_at=row["created_at"].replace(tzinfo=timezone.utc),
            updated_at=row["updated_at"].replace(tzinfo=timezone.utc),
            phone_number=row["phone_number"],
        )

    async def save(self, customer: Customer) -> None:
        async with self._pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO customers (
                    customer_id, first_name, last_name, email,
                    date_of_birth, national_id, kyc_status,
                    created_at, updated_at, phone_number
                ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10)
                """,
                customer.customer_id,
                customer.first_name,
                customer.last_name,
                customer.email.address,
                customer.date_of_birth,
                customer.national_id,
                customer.kyc_status.value,
                customer.created_at,
                customer.updated_at,
                customer.phone_number,
            )

    async def update(self, customer: Customer) -> None:
        async with self._pool.acquire() as conn:
            await conn.execute(
                """
                UPDATE customers
                SET email        = $1,
                    kyc_status   = $2,
                    updated_at   = $3,
                    phone_number = $4
                WHERE customer_id = $5
                """,
                customer.email.address,
                customer.kyc_status.value,
                customer.updated_at,
                customer.phone_number,
                customer.customer_id,
            )

    async def find_by_id(self, customer_id: str) -> Optional[Customer]:
        async with self._pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT * FROM customers WHERE customer_id = $1",
                customer_id,
            )
        return self._row_to_entity(row) if row else None

    async def find_by_email(self, email: str) -> Optional[Customer]:
        async with self._pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT * FROM customers WHERE email = $1",
                email.lower(),
            )
        return self._row_to_entity(row) if row else None

    async def find_by_national_id(self, national_id: str) -> Optional[Customer]:
        async with self._pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT * FROM customers WHERE national_id = $1",
                national_id,
            )
        return self._row_to_entity(row) if row else None

    async def find_by_kyc_status(self, status: KYCStatus) -> Sequence[Customer]:
        async with self._pool.acquire() as conn:
            rows = await conn.fetch(
                "SELECT * FROM customers WHERE kyc_status = $1 ORDER BY created_at DESC",
                status.value,
            )
        return [self._row_to_entity(row) for row in rows]

    async def exists_by_email(self, email: str) -> bool:
        async with self._pool.acquire() as conn:
            result = await conn.fetchval(
                "SELECT EXISTS(SELECT 1 FROM customers WHERE email = $1)",
                email.lower(),
            )
        return bool(result)

    async def exists_by_national_id(self, national_id: str) -> bool:
        async with self._pool.acquire() as conn:
            result = await conn.fetchval(
                "SELECT EXISTS(SELECT 1 FROM customers WHERE national_id = $1)",
                national_id,
            )
        return bool(result)
