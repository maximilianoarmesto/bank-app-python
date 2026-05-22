"""
TransferFunds Use Case — Application Layer

Orchestrates a peer-to-peer fund transfer between two accounts,
delegating the core transfer logic to the TransferService domain service.
"""

from __future__ import annotations

from src.domain.exceptions import EntityNotFoundError
from src.domain.repositories.account_repository import AccountRepository
from src.domain.repositories.transaction_repository import TransactionRepository
from src.domain.services.transfer_service import TransferService
from src.domain.value_objects.money import Money

from src.application.dtos.account_dtos import TransferFundsDTO, TransferResponseDTO


class TransferFunds:
    """
    Use Case: Transfer funds between two accounts.

    Pre-conditions:
    - Both accounts must exist and be ACTIVE.
    - Accounts must share the same currency.
    - Source must have sufficient balance.

    Post-conditions:
    - Source balance reduced; destination balance increased.
    - Two COMPLETED transactions recorded (debit + credit).
    """

    def __init__(
        self,
        account_repository: AccountRepository,
        transaction_repository: TransactionRepository,
        transfer_service: TransferService,
    ) -> None:
        self._account_repo = account_repository
        self._transaction_repo = transaction_repository
        self._transfer_service = transfer_service

    async def execute(self, dto: TransferFundsDTO) -> TransferResponseDTO:
        # 1. Load both accounts.
        source = await self._account_repo.find_by_id(dto.source_account_id)
        if source is None:
            raise EntityNotFoundError("Account", dto.source_account_id)

        destination = await self._account_repo.find_by_id(dto.destination_account_id)
        if destination is None:
            raise EntityNotFoundError("Account", dto.destination_account_id)

        # 2. Build Money value object.
        amount = Money(dto.amount, dto.currency)

        # 3. Delegate transfer logic to the domain service.
        #    All business invariants (balance, status, currency) are enforced there.
        result = self._transfer_service.execute(
            source=source,
            destination=destination,
            amount=amount,
            reference=dto.reference,
            description=dto.description,
        )

        # 4. Mark both transactions as completed.
        completed_debit = result.debit_transaction.complete()
        completed_credit = result.credit_transaction.complete()

        # 5. Persist all changes (infrastructure handles transactional scope).
        await self._account_repo.update(source)
        await self._account_repo.update(destination)
        await self._transaction_repo.save(completed_debit)
        await self._transaction_repo.save(completed_credit)

        return TransferResponseDTO(
            debit_transaction_id=completed_debit.transaction_id,
            credit_transaction_id=completed_credit.transaction_id,
            source_account_id=source.account_id,
            destination_account_id=destination.account_id,
            amount=dto.amount,
            currency=dto.currency,
            reference=dto.reference,
        )
