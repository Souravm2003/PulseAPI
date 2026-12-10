# PulseAPI

[![CI](https://github.com/Souravm2003/PulseAPI/actions/workflows/ci.yml/badge.svg)](https://github.com/Souravm2003/PulseAPI/actions/workflows/ci.yml)

PulseAPI is a Django and Django REST Framework service for monitoring HTTP endpoints, recording availability results, detecting incidents, and viewing response-time analytics.

## Features

- JWT registration, login, token refresh, and authenticated users
- Per-user monitor management
- Configurable HTTP method, expected status, timeout, and check interval
- Celery and Redis background checks
- Check history, uptime, failure rate, P95, and P99 analytics
- Incident detection and recovery, with development notifications printed to the worker console
- Django-rendered dashboard pages

## Stack

- Python 3.13
- Django 6 and Django REST Framework
- PostgreSQL
- Celery, Celery Beat, and Redis
- HTML, CSS, and JavaScript

## Local setup

### Prerequisites

- Python 3.13
- PostgreSQL
- Redis

### Installation

```powershell
git clone https://github.com/Souravm2003/PulseAPI.git
cd PulseAPI
py -3.13 -m venv env
.\env\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Create PostgreSQL databases for development and testing. Copy `.env.example` to `.env`, then replace the example values:

```dotenv
SECRET_KEY=replace-with-a-long-random-secret
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost

DB_NAME=pulseapi
DB_USER=postgres
DB_PASSWORD=replace-with-your-database-password
DB_HOST=127.0.0.1
DB_PORT=5432

CELERY_BROKER_URL=redis://127.0.0.1:6379/0
CELERY_RESULT_BACKEND=redis://127.0.0.1:6379/0
```

Keep `.env` out of Git. Do not use development credentials in production.

### Run the application

```powershell
python manage.py migrate
python manage.py runserver 127.0.0.1:8000
```

Start the background worker in another terminal:

```powershell
celery -A config worker --loglevel=info --pool=solo
```

Start the scheduler in another terminal. It runs `monitoring.tasks.schedule_monitor_checks` every minute. Each monitor is checked when its interval, in minutes, has elapsed.

```powershell
celery -A config beat --loglevel=info
```

The project uses Redis for the Celery broker and result backend.

Incident notifications use Django's console email backend in development, so messages appear in the worker terminal.

## API

Authenticated API routes require:

```http
Authorization: Bearer <access-token>
```

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `POST` | `/api/auth/register/` | Register a user |
| `POST` | `/api/auth/login/` | Log in and receive tokens |
| `POST` | `/api/auth/refresh/` | Refresh an access token |
| `GET` | `/api/auth/me/` | Return the authenticated user |
| `GET`, `POST` | `/api/monitors/` | List or create the user's monitors |
| `GET`, `PUT`, `PATCH`, `DELETE` | `/api/monitors/{id}/` | Retrieve or modify a monitor |
| `GET` | `/api/monitoring/monitors/{id}/checks/` | List check history |
| `GET` | `/api/monitoring/monitors/{id}/incidents/` | List incidents |
| `GET` | `/api/monitoring/monitors/{id}/analytics/` | Retrieve analytics |
| `GET` | `/api/monitoring/health/` | Check API health |

Analytics support `range=24h`, `range=7d`, and `range=30d`. The default is `24h`.

## Pages

- `/` - landing page
- `/register/` - registration
- `/login/` - login
- `/dashboard/` - monitor dashboard
- `/dashboard/monitors/{id}/` - monitor details
- `/dashboard/settings/` - settings

## Tests

```powershell
python manage.py test
python manage.py check
```

The suite covers registration and login, rejection of a refresh token used as an access token, monitor validation, ownership, the three-failure incident rule, recovery, and analytics ranges.

## Project layout

```text
accounts/    User model, authentication, JWT, and account API
config/      Django settings, URL routing, and Celery app
monitors/    Monitor model, serializers, API, and migrations
monitoring/  Check execution, incidents, analytics, tasks, and email
templates/   Django-rendered HTML pages
```
