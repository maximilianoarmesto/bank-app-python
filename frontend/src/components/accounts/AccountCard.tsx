"use client";

import type { Account } from "@/types/api";
import { clsx } from "clsx";

interface Props {
  account: Account;
}

const statusBadge: Record<Account["status"], string> = {
  active: "badge-active",
  frozen: "badge-frozen",
  closed: "badge-closed",
};

export function AccountCard({ account }: Props) {
  return (
    <div className="card">
      <div className="mb-4 flex items-start justify-between">
        <div>
          <p className="text-xs uppercase tracking-wider text-gray-400">{account.account_type}</p>
          <p className="mt-1 text-3xl font-bold text-gray-900">
            {parseFloat(account.balance).toLocaleString("en-US", {
              style: "currency",
              currency: account.currency,
            })}
          </p>
        </div>
        <span className={clsx(statusBadge[account.status])}>{account.status}</span>
      </div>

      <dl className="grid grid-cols-2 gap-x-4 gap-y-3 text-sm">
        <div>
          <dt className="text-gray-500">Account ID</dt>
          <dd className="truncate font-mono text-xs text-gray-800">{account.account_id}</dd>
        </div>
        <div>
          <dt className="text-gray-500">IBAN</dt>
          <dd className="font-mono text-xs text-gray-800">{account.iban}</dd>
        </div>
        <div>
          <dt className="text-gray-500">Currency</dt>
          <dd className="text-gray-800">{account.currency}</dd>
        </div>
        {account.credit_limit && (
          <div>
            <dt className="text-gray-500">Credit limit</dt>
            <dd className="text-gray-800">
              {parseFloat(account.credit_limit).toLocaleString("en-US", {
                style: "currency",
                currency: account.currency,
              })}
            </dd>
          </div>
        )}
      </dl>
    </div>
  );
}
