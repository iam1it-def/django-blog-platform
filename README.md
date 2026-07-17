# Blog Platform API

A modern backend for a blogging platform, built with Django 5 and Django REST
Framework. It provides JWT authentication, Markdown articles with a full
taxonomy, threaded comments, likes and bookmarks, background email delivery via
Celery, and Redis-backed caching — all wired up to run under Docker Compose.

## Features

- **Authentication** — email-based registration, login, email confirmation and
  password reset, backed by SimpleJWT access/refresh tokens with rotation and
  blacklisting.
- **Roles** — `User`, `Author` and `Admin`, enforced through DRF permissions.
- **Articles** — authored in Markdown (rendered and sanitised on save),
  organised by categories and tags, with `draft` / `published` workflow and
  SEO metadata (slugs, meta title/description).
- **Engagement** — nested comments (django-mptt), likes and bookmarks.
- **Background work** — Celery workers and beat for transactional email and
  notifications.
- **Caching** — Redis via `django-redis`.
- **Tooling** — OpenAPI schema and Swagger UI through drf-spectacular.

## Tech stack

| Layer      | Choice                                    |
|------------|-------------------------------------------|
| Framework  | Django 5.1, Django REST Framework         |
| Auth       | djangorestframework-simplejwt             |
| Database   | PostgreSQL 16                             |
| Cache/broker | Redis 7                                 |
| Tasks      | Celery (worker + beat)                     |
| Content    | Markdown + bleach sanitisation            |
| Comments   | django-mptt                               |
| Packaging  | Docker / Docker Compose                    |

## Project layout

```
django-blog-platform/
├── config/                  # Project configuration
│   ├── settings/            # base / local / production split
│   ├── celery.py            # Celery application
│   ├── urls.py              # Root URL conf
│   ├── wsgi.py / asgi.py
├── apps/
│   ├── core/                # Shared abstractions (base models, pagination, permissions)
│   ├── accounts/            # Custom user, roles, profiles, auth, email tasks
│   ├── blog/                # Categories, articles, likes, bookmarks, Markdown
│   ├── comments/            # Threaded comments (MPTT) + notifications
│   └── tags/                # Tags
├── compose/                 # Container entrypoints
├── requirements/            # base / local / production dependency sets
├── Dockerfile
├── docker-compose.yml
└── manage.py
```

Each app follows a thin-view layout: HTTP concerns live under `api/`
(serializers, views, urls), while models and reusable domain logic sit at the
app root. This keeps the request/response layer decoupled from the domain
model.

## Getting started

### With Docker (recommended)

```bash
cp .env.example .env
docker compose build
docker compose up
```

The web container applies migrations and collects static files on start. Once
it's up:

```bash
# Create an administrator
docker compose exec web python manage.py createsuperuser
```

- API root: `http://localhost:8000/api/v1/`
- Swagger UI: `http://localhost:8000/api/docs/`
- Admin: `http://localhost:8000/admin/`

### Local (without Docker)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements/local.txt
cp .env.example .env          # point DATABASE_URL / REDIS_URL at local services
python manage.py migrate
python manage.py runserver
```

You'll need PostgreSQL and Redis running locally, and Celery started
separately:

```bash
celery -A config worker --loglevel=info
celery -A config beat --loglevel=info
```

## Services

`docker compose` starts five services:

| Service         | Description                              |
|-----------------|------------------------------------------|
| `web`           | Django application (runserver / gunicorn)|
| `db`            | PostgreSQL                               |
| `redis`         | Cache and Celery broker/result backend   |
| `celery_worker` | Executes background tasks                 |
| `celery_beat`   | Schedules periodic tasks                  |

## Configuration

All configuration is read from the environment (see `.env.example`). Settings
are split into `config/settings/{base,local,production}.py`; select one with
`DJANGO_SETTINGS_MODULE`. Production settings enforce TLS-related security
headers and require secrets to be present.

## Testing

```bash
docker compose exec web pytest
```

## License

Released under the MIT License. See [LICENSE](LICENSE).
