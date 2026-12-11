# Design Document: Cross-Border E-Commerce Profit Calculation API

Sources: `definingRequirements.md` (requirements), `tech.md` (technology choices)

## 1. Purpose
Importers and exporters can calculate profit from purchase and sale information.
The results are compiled into CSV.

## 2. Structure
- Frontend: TypeScript / React / Next.js (input and result display)
- Backend: Python / FastAPI (profit calculation and currency conversion)
- External API: exchange rate API (provisionally `open.er-api.com`, because it is free and needs no key)
- Configuration: environment variables. Each app reads `.env` in its folder at startup, and variables already set take priority (so production settings are not overwritten). `.env` is not committed to Git (to avoid committing secrets)

[WHY] Reason for putting the calculation in the backend
- The calculation logic can be reused even if the UI is replaced (the requirement is an "API").

## 3. Process flow
1. Enter purchase and sale information on the input screen.
2. The "Calculate profit" button sends it to the backend.
3. The backend converts the currencies of the purchase and sales countries to yen.
4. It calculates profit = sales − purchase cost − expenses.
5. The result screen shows the profit and its breakdown. "Back" returns to the input screen.

## 4. Input items
| Block | Items |
|---|---|
| Purchase | Product name, purchase unit price, purchase quantity, purchase country, currency, platform, payment method at purchase, shipping fee at purchase |
| Sale | Sale unit price, sale quantity, sales country, currency, platform, customer's payment method, shipping fee at sale |

- Entering a country name fills in that country's currency automatically. The user can change it.
- For the supported countries, see `definingRequirements.md`.

## 5. Calculation
- Sales = sale unit price × sale quantity (after conversion to yen)
- Purchase cost = purchase unit price × purchase quantity (after conversion to yen)
- Expenses = total of shipping fees, customs duties, platform fees, payment fees, and currency exchange fees
- Amounts are handled with `Decimal`, not `float`.

Expense rates (placeholders with no source; `backend/app/domain/expense_calculator.py`)

| Expense | Rate | Applied to |
|---|---|---|
| Customs duty | 5% | Purchase cost |
| Platform fee | 10% | Sales |
| Payment fee | 3.6% | Sales |
| Currency exchange fee | 2% | Amounts traded in currencies other than yen |

- Shipping fees are added as entered.

Fetching exchange rates
- Rates are cached per currency for 1 hour (to limit API calls and stay within the free tier).
- A fetch failure returns 503 and an unsupported currency returns 422 (to tell the causes apart). Failures are not cached.
- No API call is made for Japanese yen.

[WHY] Reason for using `Decimal`
- `float` has decimal rounding errors, so it is unsuitable for money.

## 6. Open items
| Item | Details |
|---|---|
| Expense rates | The current rates are placeholders (section 5). How to decide the real values, and user overrides (not implemented) |
| Exchange rate API | `open.er-api.com` is provisional. It needs a final decision, and support for the New Taiwan dollar and Chinese yuan needs to be confirmed |
| Storage | Whether to save results and show history (the DB currently holds only users and sessions). If so, a DB design is needed |
| Use of AI | Proposal: not used at runtime (cost). Default values are researched and fixed during development |
| Data items | The screen has no input field for "link" |
| Password reset | Means of sending email (SMTP, SendGrid, etc.), method (code entry or link), code length and expiry |
| Verification at sign up | Whether to verify email ownership at registration |
| Spreadsheet integration | Whether Google OAuth is needed (may conflict with the requirement of no social login) |

## 7. Login (registration and login are implemented in backend and frontend; password reset is not started)

### Process flow
1. `POST /auth/register`: check for Gmail → hash the password with scrypt → save → log the user in.
2. `POST /auth/login`: check the failure count → verify the password → create a session ID and return it in a cookie.
3. `GET /auth/me`: return the user from the session in the cookie. 401 if not logged in.
4. `POST /auth/logout`: delete the session and clear the cookie.
- `POST /profit-calculations` is protected with `Depends(get_current_user)`. Other APIs are protected the same way.

### Decisions and reasons
| Item | Decision | Reason |
|---|---|---|
| Email storage | Lowercased and stored as plain text | The original address is needed to send reset emails. The "hashing" in the requirements applies only to passwords |
| Password | scrypt (standard library), 10–128 characters | A slow hash with no extra dependency. The upper limit prevents huge input from making the computation heavy |
| Session | A random 256-bit ID in an HttpOnly cookie. Only its SHA-256 is stored in the DB. Expires in 7 days | The original ID stays unknown even if the DB leaks. JavaScript cannot steal it |
| Storage location | PostgreSQL (`DATABASE_URL`) | Handles concurrent writes and is common in production. Changed from SQLite on 2026-12-10. `UserRepository`/`SessionStore` are Protocols, so they can later be replaced with Redis or others |
| Cookie attributes | SameSite=Lax; `SESSION_COOKIE_SECURE=true` in production | The cookie is not attached to POSTs from other sites, which prevents CSRF. The default is false so that local http works |
| Domain setup | Frontend and backend are different origins but treated as the same site (localhost) | Lax is enough. Using different sites in production would require SameSite=None + Secure (undecided) |
| Attempt limit | 5 failures for the same email in 15 minutes returns 429 (in memory) | Against brute force. Being cleared on restart and not supporting multiple servers is acceptable before release |
| Login failure | Return only "wrong email or password", and run hash verification even for unknown emails | So that nobody can guess whether an email is registered |
| Scope requiring login | Profit calculation also requires login (the API returns 401 and the screen moves to `/login` when not logged in) | To know who the users are and to keep unregistered people from using calls to the external exchange rate API. Changed from "not required" on 2026-12-06 |

### Frontend
- The top page (profit calculation) is wrapped in `RequireLogin` and moves to `/login` if not logged in (nothing is shown while checking).
- Pages `/login` and `/register`. The top bar (`AuthStatusBar`) shows the email and logout when logged in, and links when not.
- `AuthProvider` checks the login state with `GET /auth/me` at startup and shares it. It sits in the layout so that the state survives page navigation.
- Requests send and receive cookies with `credentials: "include"`. Input is first validated with the same rules as the server (to save a round trip). Server detail messages are not shown; a fixed message per status is shown instead.

### Known limitations (not addressed)
- Registration does not verify email ownership (someone can register with another person's Gmail). To be addressed after the means of sending email is decided.
- A registered email returns 409, which reveals whether it is registered. To be reviewed when ownership verification is added.
- The attempt limit is per email. Someone can deliberately fail with another person's email and block their login.
- Password reset and spreadsheet integration (whether Google OAuth is needed) are undecided.
