/**
 * Account Service
 *
 * Functions that map to the FastAPI /api/v1/accounts endpoints.
 */

import { apiClient } from "./apiClient";
import type {
  Account,
  DepositPayload,
  OpenAccountPayload,
  TransactionList,
  TransferPayload,
  TransferResult,
  WithdrawPayload,
} from "@/types/api";

const BASE = "/api/v1/accounts";

export async function openAccount(payload: OpenAccountPayload): Promise<Account> {
  const { data } = await apiClient.post<Account>(BASE, payload);
  return data;
}

export async function getAccount(accountId: string): Promise<Account> {
  const { data } = await apiClient.get<Account>(`${BASE}/${accountId}`);
  return data;
}

export async function depositFunds(
  accountId: string,
  payload: DepositPayload,
): Promise<Account> {
  const { data } = await apiClient.post<Account>(`${BASE}/${accountId}/deposit`, payload);
  return data;
}

export async function withdrawFunds(
  accountId: string,
  payload: WithdrawPayload,
): Promise<Account> {
  const { data } = await apiClient.post<Account>(`${BASE}/${accountId}/withdraw`, payload);
  return data;
}

export async function transferFunds(payload: TransferPayload): Promise<TransferResult> {
  const { data } = await apiClient.post<TransferResult>(`${BASE}/transfer`, payload);
  return data;
}

export async function getAccountTransactions(
  accountId: string,
  limit = 50,
  offset = 0,
): Promise<TransactionList> {
  const { data } = await apiClient.get<TransactionList>(
    `${BASE}/${accountId}/transactions`,
    { params: { limit, offset } },
  );
  return data;
}
