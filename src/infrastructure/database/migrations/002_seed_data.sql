-- =============================================================================
-- Migration 002 — Seed Data (Development / Testing Only)
-- DO NOT RUN IN PRODUCTION
-- =============================================================================

-- Insert a sample verified customer
INSERT INTO customers (
    customer_id, first_name, last_name, email,
    date_of_birth, national_id, kyc_status, phone_number,
    created_at, updated_at
) VALUES (
    'cust-0000-0000-0000-000000000001',
    'Alice',
    'Marchetti',
    'alice.marchetti@example.com',
    '1985-07-14',
    'IT-RM-85L14H501Z',
    'verified',
    '+39 06 1234567',
    NOW(),
    NOW()
) ON CONFLICT DO NOTHING;

-- Insert a sample checking account for Alice
INSERT INTO accounts (
    account_id, owner_id, account_type, currency,
    balance, status, iban, created_at, updated_at
) VALUES (
    'acct-0000-0000-0000-000000000001',
    'cust-0000-0000-0000-000000000001',
    'checking',
    'EUR',
    1000.00,
    'active',
    'GB82WEST12345698765432',
    NOW(),
    NOW()
) ON CONFLICT DO NOTHING;
