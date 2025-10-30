# Repository Guidelines

## Project Structure & Module Organization
- `backend/app/` holds the FastAPI code: `api/v1` routers, `services` for business logic, `models` for SQLAlchemy entities, and `core` for configuration helpers.
- `backend/alembic/` tracks migrations—always add new revisions instead of editing generated files.
- `frontend/src/` contains the Vite client (`pages`, `components`, `utils`, `styles/main.css`).
- `scripts/` stores operational helpers (`create_database.py`, `start_server.py`, `test_database.py`); use `docs/` for architecture notes.

## Build, Test, and Development Commands
- `python3.11 -m venv venv && source venv/bin/activate` creates the Python environment.
- `pip install -r requirements.txt` installs backend dependencies.
- `python scripts/create_database.py` followed by `python -m alembic upgrade head` provisions PostgreSQL.
- `python scripts/start_server.py` or `uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000` runs the API locally.
- `pytest` (tests live in `backend/tests/`), `python scripts/test_database.py`, `cd frontend && npm install && npm run dev`, and `npm run build` cover the common validation loop.

## Coding Style & Naming Conventions
- Stick to Python 3.11 + PEP 8: 4-space indents, `snake_case` functions, `PascalCase` models/schemas, and type hints for public APIs.
- Keep services small and async-friendly, keeping request/response models next to their routers.
- JavaScript uses ES modules; components stay `PascalCase.jsx`, utilities `camelCase.js`, and Tailwind handles styling. Run `python -m black backend/app scripts` and `npx prettier --write frontend/src` before opening a PR.

## Testing Guidelines
- Use `pytest` with `pytest-asyncio`; structure suites as `test_*.py` under `backend/tests/`, mocking external HTTP calls via `httpx.MockTransport` or similar helpers.
- Exercise migrations in CI with `alembic upgrade head`, and add regression checks when models or scripts change.
- Document manual QA for frontend updates until a Vitest or Playwright harness exists, and rerun `python scripts/test_database.py` after touching DB settings.

## Commit & Pull Request Guidelines
- Write imperative, single-purpose commit subjects (e.g. `Add competitor ranking endpoint`) and expand in the body for schema, dependency, or config changes.
- Branch from `main` with descriptive names like `feature/competitor-search`.
- Pull requests should explain intent, link tickets, flag migrations or env vars, and attach screenshots or clips for UI changes.
- Confirm `pytest`, `python scripts/test_database.py`, and `npm run build` succeed before requesting review.

## Security & Configuration Tips
- Store keys in `.env`, extending `backend/app/core/config.py` rather than reading environment variables ad hoc.
- Sanitize and log carefully around OpenAI or search payloads, and never commit secrets or raw prompts.
- For background work or webhooks, enforce rate limiting, timeouts, and validation to shield upstream services.
