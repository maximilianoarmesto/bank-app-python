"""
GetAccountTransactions Use Case — Application Layer

Returns a paginated list of transactions for a given account.
"""

from __future__ import annotations

from src.domain.exceptions import EntityNotFoundError
from src.domain.repositories.account_repository import AccountRepository
from src.domain.repositories.transaction_repository import TransactionRepository

from src.application.dtos.transaction_dtos import (
    GetAccountTransactionsDTO,
    TransactionListResponseDTO,
    TransactionResponseDTO,
)
from src.application.mappers.transaction_mapper import TransactionMapper


class GetAccountTransactions:
    """
    Use Case: Retrieve paginated transactions for an account.

    Pre-conditions:
    - The account must exist.

    Post-conditions:
    - Returns a TransactionListResponseDTO.
    """

    def __init__(
        self,
        account_repository: AccountRepository,
        transaction_repository: TransactionRepository,
    ) -> None:
        self._account_repo = account_repository
        self._transaction_repo = transaction_repository

    async def execute(self, dto: GetAccountTransactionsDTO) -> TransactionListResponseDTO:
        # 1. Verify account exists.
        if not await self._account_repo.exists(dto.account_id):
            raise EntityNotFoundError("Account", dto.account_id)

        # 2. Fetch paginated transactions.
        transactions = await self._transaction_repo.find_by_account(
            account_id=dto.account_id,
            limit=dto.limit,
            offset=dto.offset,
        )
        total = await self._transaction_repo.count_by_account(dto.account_id)

        items = tuple(TransactionMapper.to_response_dto(tx) for tx in transactions)

        return TransactionListResponseDTO(
            items=items,
            total=total,
            limit=dto.limit,
            offset=dto.offset,
        )
