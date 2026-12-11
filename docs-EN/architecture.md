# Overview
Browser → Next.js (:3000, screens). The browser calls FastAPI (:8000) with cookies, and FastAPI uses the exchange rate API and PostgreSQL.

# frontend
| Directory | Role |
|---|---|
| `app/` | Pages (profit calculation, `/login`, `/register`) |
| `components/` | Screen parts and sharing of the login state |
| `lib/` | API calls, input validation, logic independent of the screen |

Reason: screens and logic are separated so that the logic can be unit tested on its own.

# backend
| Directory | Role |
|---|---|
| `app/api/` | Input validation, wiring dependencies, turning exceptions into HTTP responses, loading configuration |
| `app/domain/` | Logic for profit, expenses, currency conversion, and authentication |
| `app/infra/` | Calling and caching the exchange rate API, storing data in PostgreSQL |

- `domain` imports no other layer and calls exchange rate fetching and storage through Protocols. Reason: implementations can be swapped, and tests need no network access.

# Shared
- `shared/auth_rules.json`: acceptance rules for email and password. Reason: tests detect differences between frontend and backend validation.
