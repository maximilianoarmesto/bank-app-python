"use client";

import { useMutation, useQueryClient } from "@tanstack/react-query";
import type { Customer } from "@/types/api";
import { verifyCustomerKyc } from "@/services/customerService";
import { clsx } from "clsx";

interface Props {
  customer: Customer;
}

const kycBadgeClass: Record<Customer["kyc_status"], string> = {
  pending: "bg-yellow-100 text-yellow-700",
  verified: "bg-success-100 text-success-600",
  rejected: "bg-danger-100 text-danger-600",
};

export function CustomerCard({ customer }: Props) {
  const queryClient = useQueryClient();

  const verifyMutation = useMutation({
    mutationFn: () => verifyCustomerKyc(customer.customer_id),
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: ["customer", customer.customer_id] });
    },
  });

  return (
    <div className="card">
      <div className="mb-4 flex items-start justify-between">
        <div>
          <h2 className="text-lg font-semibold text-gray-900">
            {customer.first_name} {customer.last_name}
          </h2>
          <p className="text-sm text-gray-500">{customer.email}</p>
        </div>
        <span
          className={clsx(
            "rounded-full px-2.5 py-0.5 text-xs font-medium",
            kycBadgeClass[customer.kyc_status],
          )}
        >
          KYC: {customer.kyc_status}
        </span>
      </div>

      <dl className="grid grid-cols-2 gap-x-4 gap-y-3 text-sm">
        <div>
          <dt className="text-gray-500">Customer ID</dt>
          <dd className="truncate font-mono text-xs text-gray-800">{customer.customer_id}</dd>
        </div>
        <div>
          <dt className="text-gray-500">Date of birth</dt>
          <dd className="text-gray-800">{customer.date_of_birth}</dd>
        </div>
        <div>
          <dt className="text-gray-500">National ID</dt>
          <dd className="text-gray-800">•••••••••</dd>
        </div>
        <div>
          <dt className="text-gray-500">Phone</dt>
          <dd className="text-gray-800">{customer.phone_number ?? "—"}</dd>
        </div>
      </dl>

      {customer.kyc_status === "pending" && (
        <div className="mt-5 border-t border-gray-100 pt-4">
          <button
            className="btn-primary"
            onClick={() => verifyMutation.mutate()}
            disabled={verifyMutation.isPending}
          >
            {verifyMutation.isPending ? "Processing…" : "Verify KYC"}
          </button>
          {verifyMutation.isError && (
            <p className="mt-2 text-xs text-danger-600">
              {(verifyMutation.error as Error).message}
            </p>
          )}
        </div>
      )}
    </div>
  );
}
