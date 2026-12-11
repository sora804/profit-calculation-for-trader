# Profit Calculator for Cross-Border Trade

A web app for traders who buy and sell abroad. Enter purchase and sale details. The app converts foreign currency to yen and shows your **profit = sales − purchase cost − expenses**. This is a personal portfolio project.

Japanese version: [docs-JA/readme-paper.md](docs-JA/readme-paper.md)

The calculation lives in a backend API, and the screen only handles input and display. Reason: the UI can change, and the calculation can still be reused.

## Screens

```
[Login / Sign up] Gmail address + password (profit calculation requires login)
      |
[Input screen]   Purchase (name, unit price, quantity, country, currency, shipping, ...)
                 Sale     (unit price, quantity, country, currency, shipping, ...)
                      | "Calculate profit" button
[Result screen]  Profit (large)
                 Sales (yen) - Purchase (yen) - Expenses (yen) / "Back" button
```

## Features

| Feature | Description | Reason |
|---|---|---|
| Profit calculation | sales − purchase − expenses | Expenses: shipping, customs, platform fee, payment fee, exchange fee |
| Currency conversion | Uses an exchange rate API to convert to yen | Yen amounts are used as they are |
| Country to currency | Auto-fills currency for 16 countries; user can change it | Less typing |
| Exact money math | Uses `Decimal`, not `float` | `float` has rounding errors |
| Error handling | Rate fetch failure returns 503, unsupported currency returns 422 | The screen can tell the causes apart |
| Sign up / login | Gmail address and password. Session cookie (HttpOnly, 7 days), stored in PostgreSQL | The server can end a session at any time; JavaScript cannot steal the cookie |
| Login protection | Passwords hashed with scrypt (10-128 chars). 5 failures per email in 15 minutes returns 429 | Slow hash and attempt limit stop brute force |
| Login required | `POST /profit-calculations` returns 401 when not logged in | Decided in the design doc: calculation is for members only |

## Tech Stack

| Area | Technology | Reason |
|---|---|---|
| Backend | Python, FastAPI | Short code, fast development, dependency injection makes testing easy |
| Frontend | TypeScript, React, Next.js | Types catch bugs early, routing is built in |
| Tests | pytest, Vitest | Unit tests for both normal and error cases |
| Quality | Ruff, ESLint, GitHub Actions | CI runs format check, lint, tests, and dependency audit |
| Packages | uv, npm | Lock files keep installs reproducible |
| Database | PostgreSQL | Stores users and sessions; handles concurrent writes and runs as a managed service in production |

## Architecture

```
Browser --> Next.js (:3000) --fetch + cookie--> FastAPI (:8000) --> Exchange rate API
            login / input / result              auth, profit calculation   PostgreSQL (users, sessions)
```

The backend has three layers.

| Layer | Directory | Role |
|---|---|---|
| api | `backend/app/api/` | Validate requests, turn errors into HTTP status codes |
| domain | `backend/app/domain/` | Profit, expense, and currency logic |
| infra | `backend/app/infra/` | Call the exchange rate API, cache the rates, store users and sessions in PostgreSQL |

- Dependency direction: `domain` imports no other layer. It calls the exchange rate API through an interface (`ExchangeRateProvider`, a Protocol). `infra` implements it. `api/dependencies.py` connects them with dependency injection.
- Reason: tests can replace the real API with a fake, so the logic is tested without network access.

## Design Decisions

I wrote requirements and a design document before coding, and recorded the reason for each choice.

| Decision | Choice | Reason |
|---|---|---|
| Where to calculate | In the API, not in the frontend | Reusable and easy to test |
| Exchange rate API | Swappable provider, with caching in a separate class | Test without the network, fewer API calls |
| Money type | `Decimal` (rates are parsed from strings) | Avoid `float` errors |
| Failures | Separate exceptions, mapped to 503 and 422 | The screen can react to each cause |
| Open questions | Listed with options in the design doc | Unknowns are visible and can be decided later |
| Login | Session cookie, not JWT. Email stored as plain text, not hashed | A session can be revoked on the server. A hashed email could not receive password reset mail. Open issues are in the [design doc](docs-EN/designDocument.md) |
| CORS | `ALLOWED_ORIGINS` rejects `*` | Cookie auth with a wildcard origin lets other sites act as the user |

Docs: [requirements](docs-EN/definingRequirements.md), [design](docs-EN/designDocument.md), [architecture](docs-EN/architecture.md), [tech choices](docs-EN/tech.md). Japanese originals are in [docs-JA](docs-JA/).

## API

| Endpoint | Role |
|---|---|
| `POST /auth/register` | Sign up and log in (409 if already registered) |
| `POST /auth/login` | Log in (401 on mismatch, 429 on too many failures) |
| `POST /auth/logout` | Delete the session |
| `GET /auth/me` | Current user (401 if not logged in) |
| `POST /profit-calculations` | Calculate profit (login required) |

`POST /profit-calculations`

- Input: `purchase` and `sale`. Each has country, currency, platform, payment method, unit price, quantity, and shipping fee.
- Output: `profit_yen`, `sales_yen`, `purchase_yen`, `expense_yen`, `sale_country`
- After starting the backend, see the generated API docs at http://localhost:8000/docs.

## Run Locally

Requirements: Python 3.13+, [uv](https://docs.astral.sh/uv/), Node.js, internet access (for exchange rates)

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

Open http://localhost:3000 and sign up. Profit calculation needs login.

Both apps load `.env` in their own folder at startup, so no extra command option is needed. Variables already set in the environment take priority, so production settings are not overwritten.

| Environment variable | Where | Default |
|---|---|---|
| `ALLOWED_ORIGINS` | Backend | `http://localhost:3000` (CORS) |
| `DATABASE_URL` | Backend | None (required). PostgreSQL connection URL; contains a password, so keep it in `.env` |
| `SESSION_COOKIE_SECURE` | Backend | `false`. Set `true` in production (HTTPS only) |
| `SESSION_COOKIE_SAMESITE` | Backend | `lax` |
| `NEXT_PUBLIC_API_BASE_URL` | Frontend | `http://localhost:8000` |

## Tests

```bash
cd backend && TEST_DATABASE_URL=<test PostgreSQL URL> uv run python -m pytest
cd frontend && npm test
```

## Coding Rules I Follow

- One function, one purpose. At most three arguments. Early returns instead of nested `if`.
- Numbers go into named constants. Names describe their purpose.
- Write down why, in design docs and code comments.
- CI actions are pinned to commit SHAs, with minimal permissions (supply chain safety).

## Not Built Yet

See [docs-EN/definingRequirements.md](docs-EN/definingRequirements.md) and [docs-EN/designDocument.md](docs-EN/designDocument.md).

- Password reset (needs a mail sender; see the [design doc](docs-EN/designDocument.md))
- Email ownership check at sign up
- Saving results to a spreadsheet (CSV)
- Saving and viewing history
- Default expense rates (customs, fees) that the user can override
- Production deployment (only a CD template exists)
