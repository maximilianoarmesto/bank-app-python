"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { getAccount, getAccountTransactions } from "@/services/accountService";
import type { Account, TransactionList } from "@/types/api";
import { AccountCard } from "@/components/accounts/AccountCard";
import { TransactionTable } from "@/components/accounts/TransactionTable";
import { DepositForm } from "@/components/accounts/DepositForm";
import { WithdrawForm } from "@/components/accounts/WithdrawForm";

export default function AccountsPage() {
  const [lookupId, setLookupId] = useState("");
  const [activeId, setActiveId] = useState<string | null>(null);
  const [tab, setTab] = useState<"deposit" | "withdraw" | "history">("history");

  const { data: account, isLoading, error } = useQuery<Account>({
    queryKey: ["account", activeId],
    queryFn: () => getAccount(activeId!),
    enabled: !!activeId,
  });

  const { data: txList } = useQuery<TransactionList>({
    queryKey: ["transactions", activeId],
    queryFn: () => getAccountTransactions(activeId!, 50, 0),
    enabled: !!activeId,
  });

  return (
    <div className="mx-auto max-w-3xl px-6 py-12">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Accounts</h1>
        <p className="text-sm text-gray-500">Look up an account to manage it.</p>
      </div>

      {/* Account lookup */}
      <div className="card mb-6">
        <h2 className="mb-4 text-sm font-semibold uppercase tracking-wider text-gray-500">
          Look up account by ID
        </h2>
        <div className="flex gap-3">
          <input
            type="text"
            className="input-field flex-1"
            placeholder="Enter account ID…"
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
      {error && <p className="text-sm text-danger-600">Account not found.</p>}

      {account && (
        <>
          <AccountCard account={account} />

          {/* Tab navigation */}
          <div className="mt-6 flex gap-2 border-b border-gray-200">
            {(["history", "deposit", "withdraw"] as const).map((t) => (
              <button
                key={t}
                onClick={() => setTab(t)}
                className={`px-4 py-2 text-sm font-medium capitalize transition ${
                  tab === t
                    ? "border-b-2 border-primary-600 text-primary-600"
                    : "text-gray-500 hover:text-gray-700"
                }`}
              >
                {t}
              </button>
            ))}
          </div>

          <div className="mt-6">
            {tab === "history" && (
              <TransactionTable transactions={txList?.items ?? []} />
            )}
            {tab === "deposit" && (
              <DepositForm accountId={account.account_id} currency={account.currency} />
            )}
            {tab === "withdraw" && (
              <WithdrawForm accountId={account.account_id} currency={account.currency} />
            )}
          </div>
        </>
      )}
    </div>
  );
}
