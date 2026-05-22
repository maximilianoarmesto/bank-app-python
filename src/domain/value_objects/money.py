"""
Money Value Object — Domain Layer

Represents a monetary amount with its currency.
Immutable — equality is determined by value, not identity.
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal


class MoneyError(Exception):
    """Raised when an invalid Money value object is constructed."""


class Money:
    """
    Immutable value object combining a decimal amount with an ISO 4217
    currency code.

    Arithmetic operations always return a new Money instance.
    Cross-currency operations raise MoneyError to prevent silent bugs.
    """

    _DECIMAL_PLACES = Decimal("0.01")

    def __init__(self, amount: Decimal | int | str, currency: str) -> None:
        if isinstance(amount, (int, str)):
            amount = Decimal(str(amount))
        if not isinstance(amount, Decimal):
            raise MoneyError(f"amount must be Decimal, int, or str; got {type(amount)}.")
        if len(currency) != 3 or not currency.isalpha():
            raise MoneyError(f"currency must be a 3-letter ISO 4217 code; got {currency!r}.")

        self._amount = amount.quantize(self._DECIMAL_PLACES, rounding=ROUND_HALF_UP)
        self._currency = currency.upper()

    # ------------------------------------------------------------------
    # Properties
    # ------------------------------------------------------------------

    @property
    def amount(self) -> Decimal:
        return self._amount

    @property
    def currency(self) -> str:
        return self._currency

    # ------------------------------------------------------------------
    # Arithmetic
    # ------------------------------------------------------------------

    def _assert_same_currency(self, other: "Money") -> None:
        if self._currency != other._currency:
            raise MoneyError(
                f"Currency mismatch: {self._currency} vs {other._currency}. "
                "Convert before performing arithmetic."
            )

    def __add__(self, other: "Money") -> "Money":
        self._assert_same_currency(other)
        return Money(self._amount + other._amount, self._currency)

    def __sub__(self, other: "Money") -> "Money":
        self._assert_same_currency(other)
        return Money(self._amount - other._amount, self._currency)

    def __mul__(self, factor: Decimal | int) -> "Money":
        return Money(self._amount * Decimal(str(factor)), self._currency)

    def __truediv__(self, divisor: Decimal | int) -> "Money":
        return Money(self._amount / Decimal(str(divisor)), self._currency)

    # ------------------------------------------------------------------
    # Comparison
    # ------------------------------------------------------------------

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Money):
            return NotImplemented
        return self._amount == other._amount and self._currency == other._currency

    def __lt__(self, other: "Money") -> bool:
        self._assert_same_currency(other)
        return self._amount < other._amount

    def __le__(self, other: "Money") -> bool:
        self._assert_same_currency(other)
        return self._amount <= other._amount

    def __gt__(self, other: "Money") -> bool:
        self._assert_same_currency(other)
        return self._amount > other._amount

    def __ge__(self, other: "Money") -> bool:
        self._assert_same_currency(other)
        return self._amount >= other._amount

    def __hash__(self) -> int:
        return hash((self._amount, self._currency))

    def __repr__(self) -> str:
        return f"Money(amount={self._amount}, currency={self._currency!r})"

    def __str__(self) -> str:
        return f"{self._amount} {self._currency}"
