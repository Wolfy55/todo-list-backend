# Todo List API

A FastAPI backend for task management with JWT authentication, SQLAlchemy persistence, and productivity analytics.

## Requirements

- Python 3.11 or later
- pip

## Installation on Windows (PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and set a unique JWT secret (at least 32 characters). Generate a secure value with:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Copy the generated value into `JWT_SECRET` in `.env`. SQLite is used by default, and `todo_list.db` is created automatically.

## Run the API

```powershell
uvicorn app.main:app --reload
```

- API: http://127.0.0.1:8000
- Interactive documentation: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

## Endpoints

### Users

- `POST /users` — register a user
- `POST /users/login` — log in and issue an access token
- `GET /users/me` — get the authenticated user

### Tasks (require `Authorization: Bearer <token>`)

- `POST /tasks` — create a task
- `GET /tasks` — list, filter, and sort tasks
- `GET /tasks/{task_id}` — get a task
- `PATCH /tasks/{task_id}` — partially update, complete, or reopen a task
- `DELETE /tasks/{task_id}` — delete a task

`GET /tasks` filters: `status`, `priority`, `deadlineAt`, `search`, `orderBy`, `order`, `limit`, and `offset`. The `X-Total-Count` response header contains the total number of matching tasks before pagination.

### Analytics (requires authentication)

- `GET /analytics?days=7` — returns task totals, completion rate, completions per day, pending tasks per priority, average completion time in days, completions by weekday, and on-time completion percentage. `days` must be between 1 and 90.

The additional analytics fields are:

- `average_completion_days`: average elapsed days between task creation and completion; `null` when there are no completed tasks.
- `completions_by_weekday`: all-time completions grouped by weekday (`monday` through `sunday`).
- `on_time_percentage`: percentage of completed tasks with a deadline that were completed on or before that deadline; `null` when no completed task has a deadline.

## Security notes

- Do not share or commit the `.env` file.
- Use a different `JWT_SECRET` for each environment.
- Set `CORS_ORIGINS` to the actual frontend origins.
- The database is created automatically for development. For production, use database migrations (for example, Alembic) before changing the schema.
