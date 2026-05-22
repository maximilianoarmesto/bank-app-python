import type { ReactNode } from "react";
import Link from "next/link";

export default function CustomersLayout({ children }: { children: ReactNode }) {
  return (
    <div>
      <nav className="border-b border-gray-200 bg-white px-6 py-3">
        <div className="mx-auto flex max-w-3xl items-center gap-6">
          <Link href="/" className="text-sm font-semibold text-primary-600">
            ← Home
          </Link>
          <Link href="/customers" className="text-sm font-medium text-gray-900">
            Customers
          </Link>
          <Link href="/accounts" className="text-sm text-gray-500 hover:text-gray-700">
            Accounts
          </Link>
        </div>
      </nav>
      {children}
    </div>
  );
}
