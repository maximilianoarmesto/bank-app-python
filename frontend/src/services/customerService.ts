/**
 * Customer Service
 *
 * Functions that map to the FastAPI /api/v1/customers endpoints.
 */

import { apiClient } from "./apiClient";
import type {
  Customer,
  RegisterCustomerPayload,
} from "@/types/api";

const BASE = "/api/v1/customers";

export async function registerCustomer(payload: RegisterCustomerPayload): Promise<Customer> {
  const { data } = await apiClient.post<Customer>(BASE, payload);
  return data;
}

export async function getCustomer(customerId: string): Promise<Customer> {
  const { data } = await apiClient.get<Customer>(`${BASE}/${customerId}`);
  return data;
}

export async function verifyCustomerKyc(customerId: string): Promise<Customer> {
  const { data } = await apiClient.post<Customer>(`${BASE}/${customerId}/kyc/verify`);
  return data;
}
