import Link from "next/link";

export default function HomePage() {
  return (
    <main className="flex min-h-screen flex-col items-center justify-center px-6 py-24">
      <div className="mx-auto max-w-2xl text-center">
        {/* Logo / icon */}
        <div className="mb-8 flex justify-center">
          <div className="flex h-20 w-20 items-center justify-center rounded-2xl bg-primary-600 text-4xl shadow-lg">
            🏦
          </div>
        </div>

        <h1 className="mb-4 text-4xl font-bold tracking-tight text-gray-900">
          Bank Application Migration
        </h1>
        <p className="mb-10 text-lg text-gray-500">
          A modern banking portal built with Next.js, FastAPI, and PostgreSQL. Manage customers,
          accounts, and fund transfers with confidence.
        </p>

        <div className="flex flex-col gap-4 sm:flex-row sm:justify-center">
          <Link href="/customers" className="btn-primary text-base">
            Manage Customers
          </Link>
          <Link href="/accounts" className="btn-secondary text-base">
            View Accounts
          </Link>
        </div>

        {/* Feature cards */}
        <div className="mt-16 grid grid-cols-1 gap-6 text-left sm:grid-cols-3">
          {[
            {
              icon: "👤",
              title: "Customer KYC",
              desc: "Register customers and manage KYC verification status.",
            },
            {
              icon: "💳",
              title: "Account Management",
              desc: "Open checking, savings, and credit accounts with real-time balance.",
            },
            {
              icon: "⚡",
              title: "Instant Transfers",
              desc: "Transfer funds between accounts with full transaction history.",
            },
          ].map(({ icon, title, desc }) => (
            <div key={title} className="card">
              <div className="mb-3 text-3xl">{icon}</div>
              <h3 className="mb-1 font-semibold text-gray-900">{title}</h3>
              <p className="text-sm text-gray-500">{desc}</p>
            </div>
          ))}
        </div>
      </div>
    </main>
  );
}
