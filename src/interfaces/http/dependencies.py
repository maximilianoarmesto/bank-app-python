"""
FastAPI Dependency Injection — Interfaces Layer

Wires together infrastructure implementations with application use cases.
This is the only place in the codebase where infrastructure and application
layers are joined together. Controllers call these to get ready-to-use
use case instances.
"""

from __future__ import annotations

from typing import Annotated

import asyncpg
from fastapi import Depends

from src.infrastructure.database.connection import get_pool
from src.infrastructure.repositories.postgres_account_repository import (
    PostgresAccountRepository,
)
from src.infrastructure.repositories.postgres_customer_repository import (
    PostgresCustomerRepository,
)
from src.infrastructure.repositories.postgres_transaction_repository import (
    PostgresTransactionRepository,
)
from src.domain.services.transfer_service import TransferService

from src.application.use_cases.open_account import OpenAccount
from src.application.use_cases.deposit_funds import DepositFunds
from src.application.use_cases.withdraw_funds import WithdrawFunds
from src.application.use_cases.transfer_funds import TransferFunds
from src.application.use_cases.get_account import GetAccount
from src.application.use_cases.get_account_transactions import GetAccountTransactions
from src.application.use_cases.register_customer import RegisterCustomer
from src.application.use_cases.get_customer import GetCustomer
from src.application.use_cases.verify_customer_kyc import VerifyCustomerKYC


# ---------------------------------------------------------------------------
# Repository providers
# ---------------------------------------------------------------------------


async def get_db_pool() -> asyncpg.Pool:
    return await get_pool()


async def get_account_repository(
    pool: Annotated[asyncpg.Pool, Depends(get_db_pool)],
) -> PostgresAccountRepository:
    return PostgresAccountRepository(pool)


async def get_customer_repository(
    pool: Annotated[asyncpg.Pool, Depends(get_db_pool)],
) -> PostgresCustomerRepository:
    return PostgresCustomerRepository(pool)


async def get_transaction_repository(
    pool: Annotated[asyncpg.Pool, Depends(get_db_pool)],
) -> PostgresTransactionRepository:
    return PostgresTransactionRepository(pool)


# ---------------------------------------------------------------------------
# Use case providers
# ---------------------------------------------------------------------------


async def get_open_account_use_case(
    account_repo: Annotated[PostgresAccountRepository, Depends(get_account_repository)],
    customer_repo: Annotated[PostgresCustomerRepository, Depends(get_customer_repository)],
) -> OpenAccount:
    return OpenAccount(account_repo, customer_repo)


async def get_deposit_funds_use_case(
    account_repo: Annotated[PostgresAccountRepository, Depends(get_account_repository)],
    tx_repo: Annotated[PostgresTransactionRepository, Depends(get_transaction_repository)],
) -> DepositFunds:
    return DepositFunds(account_repo, tx_repo)


async def get_withdraw_funds_use_case(
    account_repo: Annotated[PostgresAccountRepository, Depends(get_account_repository)],
    tx_repo: Annotated[PostgresTransactionRepository, Depends(get_transaction_repository)],
) -> WithdrawFunds:
    return WithdrawFunds(account_repo, tx_repo)


async def get_transfer_funds_use_case(
    account_repo: Annotated[PostgresAccountRepository, Depends(get_account_repository)],
    tx_repo: Annotated[PostgresTransactionRepository, Depends(get_transaction_repository)],
) -> TransferFunds:
    return TransferFunds(account_repo, tx_repo, TransferService())


async def get_get_account_use_case(
    account_repo: Annotated[PostgresAccountRepository, Depends(get_account_repository)],
) -> GetAccount:
    return GetAccount(account_repo)


async def get_get_account_transactions_use_case(
    account_repo: Annotated[PostgresAccountRepository, Depends(get_account_repository)],
    tx_repo: Annotated[PostgresTransactionRepository, Depends(get_transaction_repository)],
) -> GetAccountTransactions:
    return GetAccountTransactions(account_repo, tx_repo)


async def get_register_customer_use_case(
    customer_repo: Annotated[PostgresCustomerRepository, Depends(get_customer_repository)],
) -> RegisterCustomer:
    return RegisterCustomer(customer_repo)


async def get_get_customer_use_case(
    customer_repo: Annotated[PostgresCustomerRepository, Depends(get_customer_repository)],
) -> GetCustomer:
    return GetCustomer(customer_repo)


async def get_verify_kyc_use_case(
    customer_repo: Annotated[PostgresCustomerRepository, Depends(get_customer_repository)],
) -> VerifyCustomerKYC:
    return VerifyCustomerKYC(customer_repo)
