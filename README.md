# 🏦 Bank Application Migration

A **production-ready banking microservice platform** built with a clean, layered architecture. Provides customer registration, KYC verification, account management, fund transfers, and transaction history through a REST API and a Next.js frontend.

---

## Tech Stack

| Layer | Technology |
|---|---|
| **Backend API** | Python 3.11, FastAPI, Uvicorn |
| **Frontend** | Next.js 14 (App Router), TypeScript, Tailwind CSS |
| **Database** | PostgreSQL 16 (via asyncpg) |
| **Containerisation** | Docker, Docker Compose |
| **Testing** | pytest, pytest-asyncio, httpx |
| **Linting** | Ruff (Python), ESLint + TypeScript strict |
| **Formatting** | Ruff format (Python), Prettier (TypeScript) |

---

## Project Structure

```
bank-application-migration/
│
├── src/                              ← Python Clean Architecture layers
│   ├── domain/                       ← Business rules (no dependencies)
│   │   ├── entities/                 ← Account, Customer, Transaction
│   │   ├── value_objects/            ← Money, Email, IBAN
│   │   ├── repositories/             ← Abstract repository interfaces
│   │   ├── services/                 ← TransferService, InterestService
│   │   └── exceptions.py             ← Domain-level exceptions
│   │
│   ├── application/                  ← Use cases & orchestration
│   │   ├── use_cases/                ← OpenAccount, RegisterCustomer, …
│   │   ├── dtos/                     ← Input/output data contracts
│   │   └── mappers/                  ← Entity → DTO converters
│   │
│   ├── infrastructure/               ← Database & external adapters
│   │   ├── database/
│   │   │   ├── connection.py         ← asyncpg connection pool
│   │   │   ├── models.py             ← DB row dataclasses
│   │   │   └── migrations/           ← SQL migration scripts
│   │   └── repositories/             ← PostgresAccountRepository, …
│   │
│   └── interfaces/                   ← HTTP entry points
│       └── http/
│           ├── app.py                ← FastAPI application factory
│           ├── dependencies.py       ← Dependency injection wiring
│           ├── exception_handlers.py ← Domain error → HTTP response
│           ├── controllers/          ← account_controller, customer_controller
│           └── schemas/              ← Pydantic request/response models
│
├── frontend/                         ← Next.js 14 TypeScript application
│   └── src/
│       ├── app/                      ← App Router pages
│       ├── components/               ← CustomerCard, AccountCard, forms, …
│       ├── services/                 ← API client functions
│       ├── types/                    ← Shared TypeScript types
│       └── providers/                ← React Query provider
│
├── tests/                            ← Pytest test suite
│   ├── domain/                       ← Entity & value object unit tests
│   ├── application/                  ← Use case unit tests (in-memory repos)
│   └── interfaces/                   ← HTTP controller integration tests
│
├── Dockerfile.api                    ← Multi-stage Python image
├── Dockerfile.frontend               ← Multi-stage Node.js image
├── docker-compose.yml                ← Orchestrates db + api + frontend
├── pyproject.toml                    ← Python dependencies, Ruff, mypy, pytest
├── main.py                           ← Python entry point
└── .env.example                      ← Environment variable template
```

---

## Clean Architecture Layers

This project strictly follows **Clean Architecture** (Robert C. Martin). The dependency rule is absolute:

```
interfaces → application → domain
infrastructure → application → domain
domain imports NOTHING from outside itself
```

### 🔵 Domain (`src/domain/`)
The heart of the application. Contains all business rules with **zero external dependencies**.

- **Entities** — `Account`, `Customer`, `Transaction`: objects with identity and lifecycle. They enforce their own invariants (e.g. an Account refuses to be withdrawn from if frozen).
- **Value Objects** — `Money`, `Email`, `IBAN`: immutable, compared by value, validated on construction.
- **Domain Services** — `TransferService`, `InterestService`: logic that spans multiple entities.
- **Repository Interfaces** — abstract contracts defining *what* persistence looks like, with no *how*.
- **Domain Exceptions** — typed exceptions that bubble up through layers.

### 🟡 Application (`src/application/`)
Orchestrates domain objects to fulfil use cases. Knows **what** to do, not **how**.

- **Use Cases** — one class per use case, each with a single `execute(dto)` method: `OpenAccount`, `RegisterCustomer`, `TransferFunds`, `DepositFunds`, `WithdrawFunds`, `GetCustomer`, `VerifyCustomerKYC`, `GetAccountTransactions`.
- **DTOs** — plain data classes for use case inputs and outputs.
- **Mappers** — convert domain entities → output DTOs (entities never leave the application boundary).

### 🟠 Infrastructure (`src/infrastructure/`)
Implements interfaces defined in domain/application. **All I/O lives here**.

- **PostgreSQL repositories** — `PostgresAccountRepository`, `PostgresCustomerRepository`, `PostgresTransactionRepository` using asyncpg.
- **Connection pool** — managed asyncpg pool with startup/shutdown lifecycle.
- **SQL migrations** — schema creation and seed data scripts.

### 🔴 Interfaces (`src/interfaces/`)
HTTP entry points. Translates external requests into use case calls. **Zero business logic**.

- **FastAPI controllers** — thin handlers: validate → call use case → serialise response.
- **Pydantic schemas** — HTTP-specific request/response models, separate from DTOs.
- **Exception handlers** — map domain exceptions to correct HTTP status codes.
- **Dependency injection** — wires infrastructure implementations into use cases.

---

## Setup & Running

### Prerequisites
- Docker & Docker Compose (recommended)
- **Or** locally: Python 3.11+, Node.js 20+, PostgreSQL 16

### Option 1 — Docker Compose (recommended)

```bash
# 1. Clone the repository
git clone <repo-url>
cd bank-application-migration

# 2. Configure environment
cp .env.example .env
# Edit .env — set DB_PASSWORD etc.

# 3. Start all services
docker compose up --build

# Services will be available at:
# API:      http://localhost:8000
# Docs:     http://localhost:8000/docs
# Frontend: http://localhost:3000
```

### Option 2 — Local Development

#### Backend

```bash
# Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# Install dependencies
pip install -e ".[dev]"

# Configure environment
cp .env.example .env
# Fill in your local PostgreSQL credentials

# Run the database migrations
psql -U bank_user -d bank_db -f src/infrastructure/database/migrations/001_initial_schema.sql
psql -U bank_user -d bank_db -f src/infrastructure/database/migrations/002_seed_data.sql

# Start the API server
python main.py
# Or:
uvicorn src.interfaces.http.app:app --reload --port 8000
```

#### Frontend

```bash
cd frontend
npm install
cp .env.example .env.local
# Set NEXT_PUBLIC_API_BASE_URL=http://localhost:8000

npm run dev
# Frontend: http://localhost:3000
```

---

## API Reference

The interactive API documentation is auto-generated at:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Key Endpoints

| Method | Path | Description |
|---|---|---|
| `POST` | `/api/v1/customers/` | Register a new customer |
| `GET` | `/api/v1/customers/{id}` | Get customer by ID |
| `POST` | `/api/v1/customers/{id}/kyc/verify` | Mark customer as KYC-verified |
| `POST` | `/api/v1/accounts/` | Open a new bank account |
| `GET` | `/api/v1/accounts/{id}` | Get account by ID |
| `POST` | `/api/v1/accounts/{id}/deposit` | Deposit funds |
| `POST` | `/api/v1/accounts/{id}/withdraw` | Withdraw funds |
| `POST` | `/api/v1/accounts/transfer` | Transfer between accounts |
| `GET` | `/api/v1/accounts/{id}/transactions` | List transactions (paginated) |
| `GET` | `/health` | Health check |

### Example — Register a Customer

```bash
curl -X POST http://localhost:8000/api/v1/customers/ \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "Alice",
    "last_name": "Marchetti",
    "email": "alice@example.com",
    "date_of_birth": "1985-07-14",
    "national_id": "IT-RM-85L14H501Z"
  }'
```

### Example — Transfer Funds

```bash
curl -X POST http://localhost:8000/api/v1/accounts/transfer \
  -H "Content-Type: application/json" \
  -d '{
    "source_account_id": "<uuid>",
    "destination_account_id": "<uuid>",
    "amount": 150.00,
    "currency": "EUR",
    "reference": "REF-2024-001"
  }'
```

---

## Testing

```bash
# Run the full test suite
pytest

# Run with coverage report
pytest --cov=src --cov-report=term-missing

# Run only domain unit tests (fast, no I/O)
pytest tests/domain/

# Run only application use case tests
pytest tests/application/

# Run controller integration tests
pytest tests/interfaces/
```

---

## Linting & Formatting

```bash
# Python — lint
ruff check src/ tests/

# Python — format
ruff format src/ tests/

# Python — type check
mypy src/

# TypeScript — lint
cd frontend && npm run lint

# TypeScript — type check
cd frontend && npm run type-check

# TypeScript — format
cd frontend && npm run format
```

---

## Business Rules Summary

| Rule | Enforced in |
|---|---|
| Accounts can only be opened by KYC-verified customers | `OpenAccount` use case |
| Deposits and withdrawals require ACTIVE status | `Account` entity |
| Transfers require same-currency accounts | `TransferService` domain service |
| Insufficient funds are rejected | `Account.withdraw()` |
| Account balance must be zero before closing | `Account.close()` |
| Transactions are append-only (no updates) | `TransactionRepository` interface |
| Interest only applies to SAVINGS accounts | `InterestService` domain service |

---

## License

MIT — see [LICENSE](LICENSE) for details.
