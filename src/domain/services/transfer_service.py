"""
Transfer Domain Service — Domain Layer

Orchestrates the business logic of transferring money between two
accounts. This logic does not naturally belong to a single Account
entity (it involves two accounts simultaneously), so it lives in a
Domain Service.

No I/O, no infrastructure dependencies, no application concepts.
"""

from __future__ import annotations

from decimal import Decimal

from src.domain.entities.account import Account, AccountError
from src.domain.entities.transaction import Transaction, TransactionType
from src.domain.value_objects.money import Money


class TransferError(Exception):
    """Raised when a transfer cannot proceed."""


class TransferResult:
    """Value object returned by TransferService.execute()."""

    def __init__(
        self,
        debit_transaction: Transaction,
        credit_transaction: Transaction,
    ) -> None:
        self._debit = debit_transaction
        self._credit = credit_transaction

    @property
    def debit_transaction(self) -> Transaction:
        return self._debit

    @property
    def credit_transaction(self) -> Transaction:
        return self._credit


class TransferService:
    """
    Domain service for peer-to-peer fund transfers.

    Invariants enforced:
    - Both accounts must be ACTIVE.
    - Transfer amount must be positive.
    - Both accounts must share the same currency (no FX in this scope).
    - Source account must have sufficient available balance.
    """

    def execute(
        self,
        source: Account,
        destination: Account,
        amount: Money,
        reference: str,
        description: str | None = None,
    ) -> TransferResult:
        """
        Perform the transfer between ``source`` and ``destination``.

        Mutates both account balances in memory.
        Persistence is the responsibility of the calling use case.

        :raises TransferError: if any invariant is violated.
        """
        if source.account_id == destination.account_id:
            raise TransferError("Source and destination accounts must be different.")

        if source.currency != destination.currency:
            raise TransferError(
                f"Cannot transfer between accounts with different currencies: "
                f"{source.currency} → {destination.currency}."
            )

        if amount.currency != source.currency:
            raise TransferError(
                f"Transfer amount currency ({amount.currency}) does not match "
                f"account currency ({source.currency})."
            )

        # Delegate balance / status invariants to the Account entity itself.
        try:
            source.withdraw(amount.amount)
        except AccountError as exc:
            raise TransferError(str(exc)) from exc

        try:
            destination.deposit(amount.amount)
        except AccountError as exc:
            # Rollback the source debit before re-raising.
            source.deposit(amount.amount)
            raise TransferError(str(exc)) from exc

        debit_tx = Transaction.create(
            account_id=source.account_id,
            transaction_type=TransactionType.TRANSFER_DEBIT,
            amount=amount,
            reference=reference,
            counterpart_account_id=destination.account_id,
            description=description,
        )
        credit_tx = Transaction.create(
            account_id=destination.account_id,
            transaction_type=TransactionType.TRANSFER_CREDIT,
            amount=amount,
            reference=reference,
            counterpart_account_id=source.account_id,
            description=description,
        )

        return TransferResult(
            debit_transaction=debit_tx,
            credit_transaction=credit_tx,
        )
