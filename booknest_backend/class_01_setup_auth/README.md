# Class 1: Project setup and login

```bash
cp .env.example .env
fastapi dev app/main.py
pytest -v
```

## Endpoints

| # | Method | Path | Access |
|---|---|---|---|
| 1 | POST | `/auth/register` | public |
| 2 | POST | `/auth/login` | public, form data |
| 3 | GET | `/auth/me` | logged in |
| – | GET | `/health` | public |

## Check it in the React app

- Login with a wrong password shows "Incorrect email or password".
- Register with an existing email shows "Email already registered".
- Register a new account, and you land on the dashboard with your name in the sidebar.
- Refresh the page, and you stay logged in.
- Dashboard cards show "Not Found" until Classes 2–4.

## Files

```
app/
├── main.py          app, lifespan (create tables + seed), CORS
├── config.py        settings from .env
├── database.py      engine, session, get_db
├── models.py        User
├── schemas.py       UserCreate, UserOut, Token
├── security.py      hashing, JWT, get_current_user
├── seed.py          3 demo accounts
└── routers/auth.py  register, login, me
tests/
├── conftest.py      in-memory database per test
└── test_auth.py
```
