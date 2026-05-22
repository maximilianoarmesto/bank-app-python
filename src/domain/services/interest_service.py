"""
Interest Domain Service — Domain Layer

Calculates interest for savings accounts using compound interest logic.
Pure domain logic — no I/O, no infrastructure.
"""

from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP

from src.domain.entities.account import Account, AccountType
from src.domain.entities.transaction import Transaction, TransactionType
from src.domain.value_objects.money import Money


class InterestError(Exception):
    """Raised when interest cannot be calculated."""


class InterestService:
    """
    Calculates and applies interest to eligible accounts.

    Only SAVINGS accounts are eligible for interest credit.
    """

    def __init__(self, annual_rate: Decimal) -> None:
        if annual_rate < Decimal("0"):
            raise InterestError("Annual interest rate cannot be negative.")
        self._annual_rate = annual_rate

    def calculate_monthly_interest(self, account: Account) -> Money:
        """
        Calculate one month's simple interest for the given account.

        formula: interest = balance × (annual_rate / 12)
        """
        if account.account_type != AccountType.SAVINGS:
            raise InterestError(
                f"Interest can only be calculated for SAVINGS accounts; "
                f"got {account.account_type.value!r}."
            )
        monthly_rate = self._annual_rate / Decimal("12")
        interest_amount = (account.balance * monthly_rate).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
        return Money(interest_amount, account.currency)

    def apply_monthly_interest(
        self, account: Account, reference: str
    ) -> Transaction:
        """
        Apply one month's interest to the account and return the transaction.

        Mutates the account balance in memory.
        Persistence is the responsibility of the calling use case.
        """
        interest = self.calculate_monthly_interest(account)
        account.deposit(interest.amount)
        return Transaction.create(
            account_id=account.account_id,
            transaction_type=TransactionType.INTEREST,
            amount=interest,
            reference=reference,
            description=f"Monthly interest at {self._annual_rate * 100:.2f}% p.a.",
        )
