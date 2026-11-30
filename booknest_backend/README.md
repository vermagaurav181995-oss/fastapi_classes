# BookNest Backend

The FastAPI backend for the BookNest React app in `class8/frontend`, built over 5 classes.
Each class folder is the complete backend at the end of that class.

| Class | Folder | Builds | Endpoints |
|---|---|---|---|
| 1 | `class_01_setup_auth` | Project setup, SQLite, CORS, register, login, current user | 1–3 |
| 2 | `class_02_books` | Books catalog, search, filters, admin create, edit, delete | 6–11 |
| 3 | `class_03_reviews_profile` | Reviews, ratings, profile, change password | 4, 5, 12, 13 |
| 4 | `class_04_orders_dashboard` | Orders, stock, cancel, status, dashboard stats | 14–19 |
| 5 | `class_05_tests_deploy` | Full test suite, Docker, Render, live frontend | all |

The endpoint numbers match the API spec: https://claude.ai/artifact/BUyVsy27qZkWuth4X9ihNx

## One-time setup (from this folder)

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run a class

```bash
cd class_01_setup_auth
cp .env.example .env
fastapi dev app/main.py
```

- API docs: http://localhost:8000/docs
- Tests: `pytest -v`
- The database file `booknest.db` is created and seeded on first start. Delete it to start fresh.

## Connect the React app

In a second terminal:

```bash
cd class8/frontend
VITE_USE_MOCK=false VITE_API_URL=http://localhost:8000 npm run dev
```

Open http://localhost:5173. Pages whose endpoints are not built yet show "Not Found".

| Email | Password | Role |
|---|---|---|
| admin@booknest.dev | admin123 | admin |
| reader@booknest.dev | reader123 | user |
| sam@booknest.dev | sam12345 | user |
