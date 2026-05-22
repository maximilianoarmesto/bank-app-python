"""
DepositFunds Use Case — Application Layer

Credits funds to an existing, active account.
"""

from __future__ import annotations

import uuid

from src.domain.entities.transaction import Transaction, TransactionType
from src.domain.exceptions import EntityNotFoundError
from src.domain.repositories.account_repository import AccountRepository
from src.domain.repositories.transaction_repository import TransactionRepository
from src.domain.value_objects.money import Money

from src.application.dtos.account_dtos import DepositFundsDTO, AccountResponseDTO
from src.application.mappers.account_mapper import AccountMapper


class DepositFunds:
    """
    Use Case: Deposit funds into an account.

    Pre-conditions:
    - Account must exist and be ACTIVE.
    - Amount must be positive (enforced by domain).

    Post-conditions:
    - Account balance is increased by the deposit amount.
    - A COMPLETED DEPOSIT transaction is recorded.
    """

    def __init__(
        self,
        account_repository: AccountRepository,
        transaction_repository: TransactionRepository,
    ) -> None:
        self._account_repo = account_repository
        self._transaction_repo = transaction_repository

    async def execute(self, dto: DepositFundsDTO) -> AccountResponseDTO:
        # 1. Load account.
        account = await self._account_repo.find_by_id(dto.account_id)
        if account is None:
            raise EntityNotFoundError("Account", dto.account_id)

        # 2. Build Money value object (currency validation via domain VO).
        amount = Money(dto.amount, dto.currency)

        # 3. Apply deposit (domain enforces ACTIVE status and positive amount).
        account.deposit(amount.amount)

        # 4. Record the transaction.
        reference = dto.reference or str(uuid.uuid4())
        transaction = Transaction.create(
            account_id=account.account_id,
            transaction_type=TransactionType.DEPOSIT,
            amount=amount,
            reference=reference,
            description=dto.description,
        )
        completed_tx = transaction.complete()

        # 5. Persist changes atomically (infrastructure handles transaction scope).
        await self._account_repo.update(account)
        await self._transaction_repo.save(completed_tx)

        return AccountMapper.to_response_dto(account)
