"""
IBAN Value Object — Domain Layer

Represents an International Bank Account Number.
Performs structural validation (length, character set, checksum).
"""

from __future__ import annotations

import re


class IBANError(Exception):
    """Raised when the IBAN format or checksum is invalid."""


# Country → expected total IBAN length
_IBAN_LENGTHS: dict[str, int] = {
    "AL": 28, "AD": 24, "AT": 20, "AZ": 28, "BH": 22, "BE": 16, "BA": 20,
    "BR": 29, "BG": 22, "CR": 22, "HR": 21, "CY": 28, "CZ": 24, "DK": 18,
    "DO": 28, "EE": 20, "FO": 18, "FI": 18, "FR": 27, "GE": 22, "DE": 22,
    "GI": 23, "GR": 27, "GL": 18, "GT": 28, "HU": 28, "IS": 26, "IE": 22,
    "IL": 23, "IT": 27, "JO": 30, "KZ": 20, "KW": 30, "LV": 21, "LB": 28,
    "LI": 21, "LT": 20, "LU": 20, "MK": 19, "MT": 31, "MR": 27, "MU": 30,
    "MD": 24, "MC": 27, "ME": 22, "NL": 18, "NO": 15, "PK": 24, "PS": 29,
    "PL": 28, "PT": 25, "QA": 29, "RO": 24, "SM": 27, "SA": 24, "RS": 22,
    "SK": 24, "SI": 19, "ES": 24, "SE": 24, "CH": 21, "TN": 24, "TR": 26,
    "AE": 23, "GB": 22, "VG": 24,
}


def _mod97(iban_rearranged: str) -> int:
    """Compute MOD-97 on the rearranged IBAN string."""
    numeric = "".join(
        str(ord(ch) - 55) if ch.isalpha() else ch for ch in iban_rearranged
    )
    return int(numeric) % 97


class IBAN:
    """
    Immutable IBAN value object.

    Validates country code, length, character set, and MOD-97 checksum.
    """

    _IBAN_RE = re.compile(r"^[A-Z]{2}\d{2}[A-Z0-9]{1,30}$")

    def __init__(self, value: str) -> None:
        if not value:
            raise IBANError("IBAN must not be empty.")

        cleaned = value.replace(" ", "").upper()

        if not self._IBAN_RE.match(cleaned):
            raise IBANError(f"IBAN contains invalid characters: {value!r}")

        country = cleaned[:2]
        expected_length = _IBAN_LENGTHS.get(country)
        if expected_length is None:
            raise IBANError(f"Unknown IBAN country code: {country!r}")
        if len(cleaned) != expected_length:
            raise IBANError(
                f"IBAN for {country} must be {expected_length} chars; got {len(cleaned)}."
            )

        rearranged = cleaned[4:] + cleaned[:4]
        if _mod97(rearranged) != 1:
            raise IBANError(f"IBAN checksum validation failed for: {value!r}")

        self._value = cleaned

    @property
    def value(self) -> str:
        return self._value

    @property
    def country_code(self) -> str:
        return self._value[:2]

    def formatted(self) -> str:
        """Return IBAN formatted in groups of 4 (human-readable)."""
        return " ".join(self._value[i : i + 4] for i in range(0, len(self._value), 4))

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, IBAN):
            return NotImplemented
        return self._value == other._value

    def __hash__(self) -> int:
        return hash(self._value)

    def __repr__(self) -> str:
        return f"IBAN({self._value!r})"

    def __str__(self) -> str:
        return self._value
