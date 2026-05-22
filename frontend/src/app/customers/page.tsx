"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { getCustomer } from "@/services/customerService";
import type { Customer } from "@/types/api";
import { RegisterCustomerForm } from "@/components/customers/RegisterCustomerForm";
import { CustomerCard } from "@/components/customers/CustomerCard";

export default function CustomersPage() {
  const [lookupId, setLookupId] = useState("");
  const [activeId, setActiveId] = useState<string | null>(null);
  const [showRegister, setShowRegister] = useState(false);

  const { data: customer, isLoading, error } = useQuery<Customer>({
    queryKey: ["customer", activeId],
    queryFn: () => getCustomer(activeId!),
    enabled: !!activeId,
  });

  return (
    <div className="mx-auto max-w-3xl px-6 py-12">
      <div className="mb-8 flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Customers</h1>
          <p className="text-sm text-gray-500">Search or register bank customers.</p>
        </div>
        <button className="btn-primary" onClick={() => setShowRegister(!showRegister)}>
          {showRegister ? "Cancel" : "+ Register Customer"}
        </button>
      </div>

      {showRegister && (
        <div className="mb-8">
          <RegisterCustomerForm onSuccess={() => setShowRegister(false)} />
        </div>
      )}

      {/* Customer lookup */}
      <div className="card mb-6">
        <h2 className="mb-4 text-sm font-semibold uppercase tracking-wider text-gray-500">
          Look up customer by ID
        </h2>
        <div className="flex gap-3">
          <input
            type="text"
            className="input-field flex-1"
            placeholder="Enter customer ID…"
            value={lookupId}
            onChange={(e) => setLookupId(e.target.value)}
          />
          <button
            className="btn-primary"
            onClick={() => setActiveId(lookupId)}
            disabled={!lookupId.trim()}
          >
            Search
          </button>
        </div>
      </div>

      {isLoading && <p className="text-sm text-gray-400">Loading…</p>}
      {error && (
        <p className="text-sm text-danger-600">
          Customer not found or an error occurred.
        </p>
      )}
      {customer && <CustomerCard customer={customer} />}
    </div>
  );
}
