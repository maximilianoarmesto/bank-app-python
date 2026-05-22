"""
WithdrawFunds Use Case — Application Layer

Debits funds from an existing, active account.
"""

from __future__ import annotations

import uuid

from src.domain.entities.transaction import Transaction, TransactionType
from src.domain.exceptions import EntityNotFoundError
from src.domain.repositories.account_repository import AccountRepository
from src.domain.repositories.transaction_repository import TransactionRepository
from src.domain.value_objects.money import Money

from src.application.dtos.account_dtos import WithdrawFundsDTO, AccountResponseDTO
from src.application.mappers.account_mapper import AccountMapper


class WithdrawFunds:
    """
    Use Case: Withdraw funds from an account.

    Pre-conditions:
    - Account must exist, be ACTIVE, and have sufficient balance.
    - Amount must be positive (enforced by domain).

    Post-conditions:
    - Account balance is reduced by the withdrawal amount.
    - A COMPLETED WITHDRAWAL transaction is recorded.
    """

    def __init__(
        self,
        account_repository: AccountRepository,
        transaction_repository: TransactionRepository,
    ) -> None:
        self._account_repo = account_repository
        self._transaction_repo = transaction_repository

    async def execute(self, dto: WithdrawFundsDTO) -> AccountResponseDTO:
        # 1. Load account.
        account = await self._account_repo.find_by_id(dto.account_id)
        if account is None:
            raise EntityNotFoundError("Account", dto.account_id)

        # 2. Build Money value object.
        amount = Money(dto.amount, dto.currency)

        # 3. Apply withdrawal — InsufficientFundsError raised by Account entity
        #    if balance is too low; AccountFrozenError if frozen; etc.
        account.withdraw(amount.amount)

        # 4. Record the transaction.
        reference = dto.reference or str(uuid.uuid4())
        transaction = Transaction.create(
            account_id=account.account_id,
            transaction_type=TransactionType.WITHDRAWAL,
            amount=amount,
            reference=reference,
            description=dto.description,
        )
        completed_tx = transaction.complete()

        # 5. Persist.
        await self._account_repo.update(account)
        await self._transaction_repo.save(completed_tx)

        return AccountMapper.to_response_dto(account)
