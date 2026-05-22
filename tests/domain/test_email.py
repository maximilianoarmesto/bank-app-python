"""
Unit tests for the Email value object.
"""

import pytest
from src.domain.value_objects.email import Email, EmailError


class TestEmail:
    def test_valid_email_accepted(self):
        e = Email("alice@example.com")
        assert e.address == "alice@example.com"

    def test_email_is_normalised_to_lowercase(self):
        e = Email("ALICE@EXAMPLE.COM")
        assert e.address == "alice@example.com"

    def test_whitespace_is_stripped(self):
        e = Email("  alice@example.com  ")
        assert e.address == "alice@example.com"

    def test_equality_is_value_based(self):
        assert Email("alice@example.com") == Email("ALICE@EXAMPLE.COM")

    def test_hashable(self):
        s = {Email("alice@example.com"), Email("ALICE@EXAMPLE.COM")}
        assert len(s) == 1

    def test_empty_address_raises(self):
        with pytest.raises(EmailError):
            Email("")

    def test_whitespace_only_raises(self):
        with pytest.raises(EmailError):
            Email("   ")

    def test_missing_at_symbol_raises(self):
        with pytest.raises(EmailError):
            Email("notanemail.com")

    def test_missing_domain_raises(self):
        with pytest.raises(EmailError):
            Email("user@")

    def test_subdomains_accepted(self):
        e = Email("user@mail.example.co.uk")
        assert e.address == "user@mail.example.co.uk"
