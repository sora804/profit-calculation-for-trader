# Technology Choices and Reasons

## Backend
- Python
[WHY]
- I wanted a Python project in my portfolio
- Less code to write than Go, so development is faster

- FastAPI
  Routing corresponds to API URLs
[WHY]
- Fast
- No admin screen needed (compared with Django)
- Has dependency injection (around the DB, and for tests)
- Simple, minimal setup

## Frontend
- TypeScript
[WHY]
Its typing is stricter than JavaScript, which helps find type errors early

- React
[WHY]
- Plenty of information available

- Next.js
  Routing corresponds to screen URLs
[WHY]
- Fast rendering and execution
- Routing is built in, so development is faster

# Authentication
- Password hashing: scrypt (Python standard library)
[WHY]
- Slows down brute force with no extra library
- SQLite (standard library sqlite3)
[WHY]
- No extra service needed on a zero budget. The storage is hidden behind a Protocol, so it can be replaced later

# Exchange rate API
- `open.er-api.com` (provisional)
[WHY]
- Free and needs no API key

# Loading configuration
- python-dotenv
[WHY]
- Reads `.env` without adding an option to the start command, and avoids writing our own loader
