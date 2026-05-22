"""
Email Value Object — Domain Layer

Represents a validated email address. Immutable.
"""

from __future__ import annotations

import re


class EmailError(Exception):
    """Raised when the email address format is invalid."""


_EMAIL_RE = re.compile(
    r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$"
)


class Email:
    """
    Immutable email address value object.

    Validates format on construction; equality is value-based.
    """

    def __init__(self, address: str) -> None:
        if not address or not address.strip():
            raise EmailError("Email address must not be blank.")
        normalised = address.strip().lower()
        if not _EMAIL_RE.match(normalised):
            raise EmailError(f"Invalid email address format: {address!r}")
        self._address = normalised

    @property
    def address(self) -> str:
        return self._address

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Email):
            return NotImplemented
        return self._address == other._address

    def __hash__(self) -> int:
        return hash(self._address)

    def __repr__(self) -> str:
        return f"Email({self._address!r})"

    def __str__(self) -> str:
        return self._address
