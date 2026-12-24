# Job Tracker API

A REST API for tracking job applications, built with **FastAPI**, **SQLAlchemy** and **JWT authentication**. I built it to manage my own job search: every application, its status, follow-up dates and response-rate stats in one place.

## Features

- Register / login with JWT bearer tokens and PBKDF2-hashed passwords
- Full CRUD for job applications (company, role, link, location, salary range, status, dates, notes)
- Status pipeline: `applied → screening → interview → offer / rejected / withdrawn`
- Filter by status, search by company or role, pagination
- Stats endpoint: totals by status, response rate, interviews, offers
- Per-user data isolation — users can only access their own applications
- Interactive Swagger docs at `/docs`
- Test suite with pytest (auth, CRUD, isolation, stats)

## Tech stack

| Layer | Choice |
|---|---|
| API framework | FastAPI |
| ORM / database | SQLAlchemy + SQLite (PostgreSQL-ready via `DATABASE_URL`) |
| Validation | Pydantic |
| Auth | JWT (PyJWT), OAuth2 password flow |
| Tests | pytest + FastAPI TestClient |
| Container | Docker |

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs and try it out: register, log in via the **Authorize** button, then create applications.

## Run with Docker

```bash
docker build -t job-tracker-api .
docker run -p 8000:8000 job-tracker-api
```

## Run tests

```bash
pip install -r requirements-dev.txt
pytest
```

## API overview

| Method | Endpoint | Description |
|---|---|---|
| POST | `/auth/register` | Create an account |
| POST | `/auth/login` | Get a JWT access token |
| GET | `/auth/me` | Current user |
| POST | `/applications` | Add an application |
| GET | `/applications` | List applications (`?status=`, `?search=`, `?skip=`, `?limit=`) |
| GET | `/applications/stats` | Totals, response rate, interviews, offers |
| GET | `/applications/{id}` | Get one application |
| PATCH | `/applications/{id}` | Update fields / status |
| DELETE | `/applications/{id}` | Delete an application |

## Project structure

```
app/
  main.py            # FastAPI app, router wiring
  database.py        # engine, session, Base
  models.py          # User, JobApplication, status enum
  schemas.py         # Pydantic request/response models
  security.py        # password hashing, JWT, current-user dependency
  routers/
    auth.py          # register / login / me
    applications.py  # CRUD, filtering, search, stats
tests/
  test_api.py
```

## Environment variables

See `.env.example`. Set a strong `SECRET_KEY` outside local development, and point `DATABASE_URL` at PostgreSQL for production use.

## Roadmap

- [ ] Alembic migrations
- [ ] Follow-up reminders for stale applications
- [ ] CSV export
- [ ] Simple frontend dashboard
