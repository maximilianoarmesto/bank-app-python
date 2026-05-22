/**
 * Axios API Client
 *
 * Centralised HTTP client. All API calls go through this instance
 * so base URL and error handling are consistent.
 */

import axios, { type AxiosError } from "axios";
import type { ApiError } from "@/types/api";

export const apiClient = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000",
  headers: {
    "Content-Type": "application/json",
  },
  timeout: 10_000,
});

// ---------------------------------------------------------------------------
// Response error interceptor — normalise error shape
// ---------------------------------------------------------------------------

apiClient.interceptors.response.use(
  (response) => response,
  (error: AxiosError<ApiError>) => {
    const message =
      error.response?.data?.error?.message ??
      error.message ??
      "An unexpected error occurred.";
    const code = error.response?.data?.error?.code ?? "UNKNOWN_ERROR";
    return Promise.reject(new ApiClientError(code, message, error.response?.status));
  },
);

export class ApiClientError extends Error {
  constructor(
    public readonly code: string,
    message: string,
    public readonly status?: number,
  ) {
    super(message);
    this.name = "ApiClientError";
  }
}
