-- =============================================================================
-- Migration 001 — Initial Schema
-- Bank Application Migration — PostgreSQL
-- =============================================================================

-- Enable UUID extension (if not already present)
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- ---------------------------------------------------------------------------
-- customers
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS customers (
    customer_id  VARCHAR(36)  PRIMARY KEY,
    first_name   VARCHAR(100) NOT NULL,
    last_name    VARCHAR(100) NOT NULL,
    email        VARCHAR(254) NOT NULL UNIQUE,
    date_of_birth DATE        NOT NULL,
    national_id  VARCHAR(50)  NOT NULL UNIQUE,
    kyc_status   VARCHAR(20)  NOT NULL DEFAULT 'pending'
                              CHECK (kyc_status IN ('pending', 'verified', 'rejected')),
    phone_number VARCHAR(30),
    created_at   TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    updated_at   TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_customers_email       ON customers (email);
CREATE INDEX IF NOT EXISTS idx_customers_national_id ON customers (national_id);
CREATE INDEX IF NOT EXISTS idx_customers_kyc_status  ON customers (kyc_status);

-- ---------------------------------------------------------------------------
-- accounts
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS accounts (
    account_id   VARCHAR(36)     PRIMARY KEY,
    owner_id     VARCHAR(36)     NOT NULL REFERENCES customers (customer_id),
    account_type VARCHAR(20)     NOT NULL
                                 CHECK (account_type IN ('checking', 'savings', 'credit')),
    currency     CHAR(3)         NOT NULL,
    balance      NUMERIC(19, 4)  NOT NULL DEFAULT 0,
    status       VARCHAR(20)     NOT NULL DEFAULT 'active'
                                 CHECK (status IN ('active', 'frozen', 'closed')),
    iban         VARCHAR(34)     NOT NULL UNIQUE,
    credit_limit NUMERIC(19, 4),
    created_at   TIMESTAMPTZ     NOT NULL DEFAULT NOW(),
    updated_at   TIMESTAMPTZ     NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_accounts_owner_id ON accounts (owner_id);
CREATE INDEX IF NOT EXISTS idx_accounts_iban     ON accounts (iban);
CREATE INDEX IF NOT EXISTS idx_accounts_status   ON accounts (status);

-- ---------------------------------------------------------------------------
-- transactions  (append-only ledger)
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS transactions (
    transaction_id         VARCHAR(36)    PRIMARY KEY,
    account_id             VARCHAR(36)    NOT NULL REFERENCES accounts (account_id),
    transaction_type       VARCHAR(30)    NOT NULL
                                          CHECK (transaction_type IN (
                                              'deposit', 'withdrawal',
                                              'transfer_debit', 'transfer_credit',
                                              'fee', 'interest'
                                          )),
    amount                 NUMERIC(19, 4) NOT NULL CHECK (amount > 0),
    currency               CHAR(3)        NOT NULL,
    status                 VARCHAR(20)    NOT NULL DEFAULT 'pending'
                                          CHECK (status IN ('pending', 'completed', 'failed', 'reversed')),
    reference              VARCHAR(100)   NOT NULL UNIQUE,
    counterpart_account_id VARCHAR(36)    REFERENCES accounts (account_id),
    description            TEXT,
    metadata               JSONB,
    created_at             TIMESTAMPTZ    NOT NULL DEFAULT NOW()
);

-- transactions are immutable — no updated_at column intentionally
CREATE INDEX IF NOT EXISTS idx_transactions_account_id   ON transactions (account_id);
CREATE INDEX IF NOT EXISTS idx_transactions_reference    ON transactions (reference);
CREATE INDEX IF NOT EXISTS idx_transactions_status       ON transactions (status);
CREATE INDEX IF NOT EXISTS idx_transactions_created_at   ON transactions (created_at DESC);
CREATE INDEX IF NOT EXISTS idx_transactions_account_date ON transactions (account_id, created_at DESC);

-- ---------------------------------------------------------------------------
-- audit_log  (immutable audit trail for compliance)
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS audit_log (
    audit_id    BIGSERIAL    PRIMARY KEY,
    entity_type VARCHAR(50)  NOT NULL,
    entity_id   VARCHAR(36)  NOT NULL,
    action      VARCHAR(50)  NOT NULL,
    actor_id    VARCHAR(36),
    payload     JSONB,
    occurred_at TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_audit_log_entity ON audit_log (entity_type, entity_id);
CREATE INDEX IF NOT EXISTS idx_audit_log_time   ON audit_log (occurred_at DESC);
