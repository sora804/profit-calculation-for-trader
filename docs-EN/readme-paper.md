# Cross-Border E-Commerce Profit Calculator

A web app for importers and exporters: enter purchase and sales information, and it converts foreign currencies to yen and calculates the **profit (sales price − purchase price − expenses)**. This is a personal portfolio project.

In short: all calculation logic lives in the backend API, and the screens only handle input and display. The reason is so that the calculation can be reused even if the UI is replaced.

## Screen Flow

```
[Log in / Sign up] Gmail address + password (login is required to calculate profit)
                 ↓
[Input screen]   Purchase (product name, unit price, quantity, country, currency, shipping, etc.)
                 Sale     (unit price, quantity, country, currency, shipping, etc.)
                 ↓ "利益計算する" (Calculate profit)
[Result screen]  Profit (shown large)
                 Breakdown: sales price (JPY) − purchase price (JPY) − expenses (JPY) / "戻る" (Back)
```

## Main Features

| Feature | Description | Reason / approach |
|---|---|---|
| Profit calculation | Sales price − purchase price − expenses | Expenses are shipping, customs duty, platform fee, payment fee, and exchange fee |
| Currency conversion | Converts foreign currencies to yen using rates from an external API | Yen is used as is. Rates are cached for a short time |
| Auto-fill currency from country | Supports 16 countries; the user can change the currency | To reduce typing |
| Monetary precision | Calculates with `Decimal` | `float` has rounding errors and is unsuitable for money |
| Error handling | 503 if the exchange rate cannot be fetched, 422 for an unsupported currency | So the frontend can tell the causes apart |
| Sign up / log in | Gmail address and password. Session cookie (HttpOnly, 7 days) managed in PostgreSQL | The server can revoke it at any time, and JavaScript cannot steal the cookie |
| Login protection | Passwords are hashed with scrypt (10–128 characters). Five failures for the same email within 15 minutes returns 429 | A slow hash and attempt limits stop brute-force attacks |
| Login required | `POST /profit-calculations` returns 401 when not logged in | The design document decided that profit calculation is for members only |

Supported countries: United States, Japan, United Kingdom, Australia, China, Taiwan, Thailand, Vietnam, Indonesia, Malaysia, Singapore, Philippines, Germany, France, Italy, Spain

## Tech Stack and Reasons

| Area | Technology | Reason |
|---|---|---|
| Backend | Python / FastAPI | Little code, fast development. No admin panel needed. Easy to test with dependency injection |
| Frontend | TypeScript / React / Next.js | Types catch bugs early. Built-in routing makes development fast |
| Testing | pytest / Vitest | Unit tests cover both success and failure cases |
| Quality | Ruff / ESLint / GitHub Actions | CI automatically runs formatting, static analysis, tests, and dependency vulnerability audits |
| Dependency management | uv / npm | Reproducible builds with lock files |
| DB | PostgreSQL | Stores users and sessions; handles concurrent writes and is common in production |

See [tech.md](tech.md) for details.

## Architecture

```
Browser ──▶ Next.js(:3000) ──fetch+Cookie──▶ FastAPI(:8000) ──▶ Exchange rate API
             login, input, results            auth, profit calc,  PostgreSQL (users, sessions)
                                              currency conversion
```

The backend is split into three layers by responsibility.

| Layer | Directory | Role |
|---|---|---|
| api | `backend/app/api/` | Request validation, conversion to HTTP errors |
| domain | `backend/app/domain/` | Profit, expense, and currency conversion logic (no external dependencies) |
| infra | `backend/app/infra/` | Exchange rate API calls and caching, PostgreSQL storage of users and sessions |

- Dependency direction: domain does not import other layers. Exchange rates are fetched through an interface in domain (`ExchangeRateProvider`, a Protocol), which infra implements. `api/dependencies.py` wires them together with dependency injection.
- Why this structure: the exchange rate API can be swapped for a fake in tests, so the logic can be verified without any external communication.
- Design details are in [designDocument.md](designDocument.md) and [architecture.md](architecture.md).

## Design Decisions

The project proceeded from requirements to design document to implementation, with the reason for each decision written down.

| Decision | Chosen approach | Reason |
|---|---|---|
| Where to calculate | In the API, not the frontend | Reusable if the UI changes, and easy to test |
| Exchange rate API | Make fetching swappable (dependency injection) and wrap it with a separate caching class | Testable without the external API, and fewer API calls |
| Money type | `Decimal` (exchange rates are also converted from strings) | To avoid `float` errors |
| Failure handling | Separate exceptions for fetch failure and unsupported currency, converted to 503/422 | The frontend can respond differently to each cause |
| Open questions | Listed with options under the undecided items in the [design document](designDocument.md) | To be open about what is undecided and decide later |
| Authentication | Session cookie instead of JWT. Email is stored without hashing | The server can revoke sessions. A hashed email could not receive a reset message. Remaining issues are in the [design document](designDocument.md) |
| CORS | `*` is not allowed in `ALLOWED_ORIGINS` | Allowing a wildcard with cookie authentication would let other sites act as the user |

## API

| Endpoint | Role |
|---|---|
| `POST /auth/register` | Sign up and log in immediately (409 if already registered) |
| `POST /auth/login` | Log in (401 on mismatch, 429 after too many failures) |
| `POST /auth/logout` | Delete the session |
| `GET /auth/me` | The logged-in user (401 if not logged in) |
| `POST /profit-calculations` | Calculate profit (login required) |

`POST /profit-calculations`

- Input: purchase (`purchase`) and sale (`sale`), each with country, currency, platform, payment method, unit price, quantity, and shipping fee
- Output: `profit_yen` / `sales_yen` / `purchase_yen` / `expense_yen` / `sale_country`
- After starting the server, the auto-generated API docs are at http://localhost:8000/docs.

## Running Locally

Requirements: Python 3.13+, [uv](https://docs.astral.sh/uv/), Node.js, and an internet connection (to fetch exchange rates)

```bash
# Terminal 1: backend (:8000)
cd backend
cp .env.example .env   # first time only
uv run python -m uvicorn app.main:app --reload

# Terminal 2: frontend (:3000)
cd frontend
cp .env.example .env   # first time only
npm install
npm run dev
```

Open http://localhost:3000, sign up, and then enter your data. Login is required to calculate profit.

Each folder's `.env` is loaded automatically at startup, so no extra command options are needed. Environment variables that are already set take priority, so production settings are not overwritten.

| Environment variable | Used by | Default |
|---|---|---|
| `ALLOWED_ORIGINS` | Backend | `http://localhost:3000` (allowed by CORS) |
| `DATABASE_URL` | Backend | None (required). PostgreSQL connection URL; contains a password, so keep it in `.env` |
| `SESSION_COOKIE_SECURE` | Backend | `false`. Must be `true` in production (HTTPS only) |
| `SESSION_COOKIE_SAMESITE` | Backend | `lax` |
| `NEXT_PUBLIC_API_BASE_URL` | Frontend | `http://localhost:8000` |

## Tests

```bash
cd backend && TEST_DATABASE_URL=<test PostgreSQL URL> uv run python -m pytest
cd frontend && npm test
```

## Development Principles

- Each function and class has a single responsibility. At most three arguments; use early returns to avoid nesting.
- Numbers are defined as constants, and variables and functions are named after their purpose (self-documenting).
- The reasons behind choices are recorded in the design document and code comments.
- CI actions are pinned to commit SHAs with minimal permissions (supply chain protection).

## Roadmap

These are in the requirements but not yet implemented. The plans are in [definingRequirements.md](definingRequirements.md) and [designDocument.md](designDocument.md).

- Password reset (requires choosing how to send email; see the [design document](designDocument.md))
- Email ownership verification at sign-up
- Recording results to a spreadsheet (CSV)
- Saving results and history
- Default expense rates (customs duty, fees) with user overrides
- Production deployment (only a CD template exists so far)
