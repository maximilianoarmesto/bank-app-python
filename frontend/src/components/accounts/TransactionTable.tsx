"use client";

import type { Transaction } from "@/types/api";
import { clsx } from "clsx";

interface Props {
  transactions: Transaction[];
}

const typeLabel: Record<Transaction["transaction_type"], string> = {
  deposit: "Deposit",
  withdrawal: "Withdrawal",
  transfer_debit: "Transfer Out",
  transfer_credit: "Transfer In",
  fee: "Fee",
  interest: "Interest",
};

const amountClass = (type: Transaction["transaction_type"]) =>
  ["deposit", "transfer_credit", "interest"].includes(type)
    ? "text-success-600 font-semibold"
    : "text-danger-600 font-semibold";

export function TransactionTable({ transactions }: Props) {
  if (transactions.length === 0) {
    return <p className="py-8 text-center text-sm text-gray-400">No transactions yet.</p>;
  }

  return (
    <div className="overflow-x-auto rounded-lg border border-gray-200">
      <table className="min-w-full divide-y divide-gray-200 text-sm">
        <thead className="bg-gray-50">
          <tr>
            {["Date", "Type", "Amount", "Status", "Reference"].map((h) => (
              <th
                key={h}
                className="px-4 py-3 text-left text-xs font-semibold uppercase tracking-wider text-gray-500"
              >
                {h}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-100 bg-white">
          {transactions.map((tx) => (
            <tr key={tx.transaction_id} className="hover:bg-gray-50">
              <td className="whitespace-nowrap px-4 py-3 text-gray-500">
                {new Date(tx.created_at).toLocaleDateString()}
              </td>
              <td className="px-4 py-3 text-gray-900">{typeLabel[tx.transaction_type]}</td>
              <td className={clsx("whitespace-nowrap px-4 py-3", amountClass(tx.transaction_type))}>
                {["deposit", "transfer_credit", "interest"].includes(tx.transaction_type)
                  ? "+"
                  : "−"}
                {parseFloat(tx.amount).toLocaleString("en-US", {
                  style: "currency",
                  currency: tx.currency,
                })}
              </td>
              <td className="px-4 py-3">
                <span className="rounded-full bg-gray-100 px-2 py-0.5 text-xs font-medium text-gray-600">
                  {tx.status}
                </span>
              </td>
              <td className="max-w-[120px] truncate px-4 py-3 font-mono text-xs text-gray-400">
                {tx.reference}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
