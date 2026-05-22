/**
 * API Type Definitions
 *
 * Mirror the FastAPI response schemas. These types are used throughout
 * the frontend to ensure type-safe API consumption.
 */

export interface Customer {
  customer_id: string;
  first_name: string;
  last_name: string;
  email: string;
  date_of_birth: string;        // ISO 8601 date string
  kyc_status: "pending" | "verified" | "rejected";
  created_at: string;           // ISO 8601 datetime
  updated_at: string;
  phone_number: string | null;
}

export interface Account {
  account_id: string;
  owner_id: string;
  account_type: "checking" | "savings" | "credit";
  currency: string;             // ISO 4217
  balance: string;              // Decimal as string to preserve precision
  status: "active" | "frozen" | "closed";
  iban: string;
  created_at: string;
  updated_at: string;
  credit_limit: string | null;
}

export interface Transaction {
  transaction_id: string;
  account_id: string;
  transaction_type:
    | "deposit"
    | "withdrawal"
    | "transfer_debit"
    | "transfer_credit"
    | "fee"
    | "interest";
  amount: string;               // Decimal as string
  currency: string;
  status: "pending" | "completed" | "failed" | "reversed";
  reference: string;
  created_at: string;
  counterpart_account_id: string | null;
  description: string | null;
}

export interface TransactionList {
  items: Transaction[];
  total: number;
  limit: number;
  offset: number;
}

export interface TransferResult {
  debit_transaction_id: string;
  credit_transaction_id: string;
  source_account_id: string;
  destination_account_id: string;
  amount: string;
  currency: string;
  reference: string;
}

// ---------------------------------------------------------------------------
// Request payloads
// ---------------------------------------------------------------------------

export interface RegisterCustomerPayload {
  first_name: string;
  last_name: string;
  email: string;
  date_of_birth: string;        // "YYYY-MM-DD"
  national_id: string;
  phone_number?: string;
}

export interface OpenAccountPayload {
  owner_id: string;
  account_type: string;
  currency: string;
  iban: string;
  credit_limit?: number;
}

export interface DepositPayload {
  amount: number;
  currency: string;
  reference?: string;
  description?: string;
}

export interface WithdrawPayload {
  amount: number;
  currency: string;
  reference?: string;
  description?: string;
}

export interface TransferPayload {
  source_account_id: string;
  destination_account_id: string;
  amount: number;
  currency: string;
  reference: string;
  description?: string;
}

// ---------------------------------------------------------------------------
// API error shape
// ---------------------------------------------------------------------------

export interface ApiError {
  error: {
    code: string;
    message: string;
  };
}
