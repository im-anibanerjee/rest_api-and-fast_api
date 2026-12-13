# Shared Wallet

A shared expense and budget tracker: people share wallets, add expenses, split them, see who owes whom,
set monthly budgets with live alerts, add recurring bills, and import bank statements.
What the app does is explained in `../01 app overview.md`.

- `backend/` — FastAPI + PostgreSQL + Alembic + pytest (Python 3.13)
- `frontend/` — React + TypeScript, built with Vite (Node 22)

## Run it on Windows

You need PostgreSQL (16 or newer), Python 3.13 and Node.js 22.

### 1. The databases

Create two databases: one for the app, one only for the tests (the tests empty it before every test).

```powershell
psql -U postgres -c "CREATE DATABASE shared_wallet"
psql -U postgres -c "CREATE DATABASE shared_wallet_test"
```

### 2. The backend (first terminal)

```powershell
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env        # then edit .env: your postgres password and a long SECRET_KEY
alembic upgrade head          # creates the 14 tables
uvicorn app.main:app --reload # http://localhost:8000, API docs at http://localhost:8000/docs
```

### 3. The frontend (second terminal)

```powershell
cd frontend
npm install
npm run dev                   # http://localhost:5173
```

Open http://localhost:5173, register two or three accounts (use a private browser window for each extra person),
create a wallet and invite the others.

## Tests

```powershell
cd backend
.venv\Scripts\activate
pytest                        # 54 tests against shared_wallet_test
```

The tests read `postgres:postgres@localhost`; if your postgres password is different, change `DATABASE_URL`
at the top of `backend/tests/conftest.py`.

```powershell
cd frontend
npm run typecheck             # TypeScript checks every file
npm run build                 # the production build in frontend/dist
```
