# AGENTS.md

Guidelines for AI agents working with this Django template.

## Purpose

This is a **reusable Django template** designed for users to bootstrap new projects. When someone uses this template, they should be able to quickly set up a production-ready Django application with authentication, PWA support, internationalization, and PythonAnywhere deployment compatibility.

## Running Commands

- **Use `uv run` whenever possible.** Don't run `python` or `manage.py` on their own: use `uv run manage.py <command>`, `uv run python <script>` and `uv run scripts/test`, so commands use the project's virtual environment and locked dependencies.
- **To finish a release or hotfix branch and push, use `uv run scripts/push`.** It runs the tests, finishes the branch with git flow (merging into `main` and the develop branch and tagging it) and pushes both branches and the tag. Don't run `git flow ... finish` or `git push` by hand for this.

## Project Structure

This is **not** a traditional Django project. Key differences:

- **`src/` is the project root**, not the repository root
- Django settings, URLs, and WSGI/ASGI configs live in `src/settings/`
- Apps are in `src/apps/`, not in the repository root
- Static files exist both at project level (`src/static/`) and within apps (`src/apps/<app>/static/`)
- Templates exist both at project level (`src/templates/`) and within apps (`src/apps/<app>/templates/`)
- Apps should be created under `src/apps/`, not at root level

## Deployment Scripts

The `scripts/` folder contains deployment scripts optimized for **PythonAnywhere** compatibility:

| Script | Purpose |
|--------|---------|
| `scripts/test` | Run tests with test settings |
| `scripts/update.sh` | Full deployment update (backup, pull, install, migrate, collectstatic, reload) |
| `scripts/reload.sh` | Touch WSGI file to reload server |
| `scripts/backupdb.sh` | Database backup |
| `scripts/push` | Run the tests, then finish the current `hotfix/*` or `release/*` branch with git flow and push `main`, `develop` and the tag |
| `scripts/setup_pythonanywhere.py` | Full PythonAnywhere setup from scratch (webapp, HTTPS, static mappings, .env, migrate, collectstatic, superuser, WSGI) |

## Git Workflow

This template uses **git flow** branching strategy:

- `main` - stable releases
- `develop` - integration branch
- `feature/*` - new features
- `hotfix/*` - urgent production fixes
- `release/*` - release preparation

Finish `hotfix/*` and `release/*` branches with `uv run scripts/push` (see [Running Commands](#running-commands)).

## Changelog Strategy

Two changelog files work together:

| File | Purpose |
|------|---------|
| `CHANGELOG.md` | For the user's project (typically starts empty or minimal) |
| `TEMPLATE_CHANGELOG.md` | Documents template-level changes (versioned like `0.6.4`) |

When using this template, users should maintain their own `CHANGELOG.md` for project-specific changes while `TEMPLATE_CHANGELOG.md` tracks template evolution.

## Settings Architecture

Settings use a layered approach:

| File | Purpose |
|------|---------|
| `settings/_base.py` | Shared configuration (installed apps, middleware, templates, etc.) |
| `settings/development.py` | Local dev (DEBUG=True, DummyCache, console email, debug toolbar) |
| `settings/pa.py` | PythonAnywhere (env vars for secrets, file logging, real email). Data dir = `BASE_DIR/var` |
| `settings/production.py` | Docker production (inherits pa + WhiteNoise, HSTS). Data dir = `BASE_DIR/var` (`/app/var`) |
| `settings/tests.py` | Test settings (fast, no migrations, disabled logging) |

**CRITICAL**: Never hardcode secrets in base settings. Use `python-decouple`:
```python
from decouple import config
SECRET_KEY = config('DJANGO_SECRET_KEY')
```

### Development vs PythonAnywhere Settings

**Development** (`manage.py` defaults to `src.settings.development`):
- `DEBUG = True`
- `ALLOWED_HOSTS = ["*"]`
- Dummy cache backend
- Console email backend (prints to terminal)
- Debug toolbar enabled

**PythonAnywhere** (`src.settings.pa`):
- `DEBUG = False`
- `SECRET_KEY` from environment
- `ALLOWED_HOSTS` from environment (comma-separated)
- File-based logging to `var/proj.log` (under `BASE_DIR`)
- Real email when `DJANGO_EMAIL_ENABLED=True`: Gmail SMTP by default, or Anymail ESP when `DJANGO_MAIL_BACKEND=anymail`
- Static/media files served from `var/` (under `BASE_DIR`)

### Test Settings (`src.settings.tests`)

Used for fast test execution:
- `PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]` (fast hashing)
- Migrations disabled via `DisableMigrations` class
- Logging disabled
- Recaptcha silenced

## Configuration

All configuration via `.env` file. See `.env.example` for required variables.

**Required for all environments:**
- `PROJECT_SLUG`, `PROJECT_NAME`, `PROJECT_DESCRIPTION`, `PROJECT_DOMAIN`
- `DJANGO_SECRET_KEY`

**Optional for Docker (read by `gunicorn.conf.py` and `settings/production.py`):**
- `GUNICORN_WORKERS` (default `2`) and `GUNICORN_THREADS` (default `1`); threads > 1 switches gunicorn to the gthread worker class
- `DJANGO_TRUSTED_CLIENT_IP_HEADER`: header carrying the real client IP (`CF-Connecting-IP` behind Cloudflare; leave empty otherwise). Used by allauth rate limits and the gunicorn access log

Gunicorn is configured in `gunicorn.conf.py` at the repository root (loaded automatically from `/app`): bind, workers/threads, the access log format (real IP, country, host, duration in ms) and a filter that hides `/health/` requests.

**Required for PythonAnywhere:**
- `DJANGO_ALLOWED_HOSTS` (comma-separated domain list)
- `DJANGO_EMAIL_ENABLED=True` plus either Gmail SMTP (`DJANGO_MAIL_BACKEND=smtp`, `DJANGO_EMAIL_HOST_USER`, `DJANGO_EMAIL_HOST_PASSWORD`, `DJANGO_SERVER_EMAIL`) or Anymail (`DJANGO_MAIL_BACKEND=anymail`, `ANYMAIL_PROVIDER`, `ANYMAIL_OPTIONS`), and `PROJECT_ADMIN_EMAILS`, to enable real mail

## Dependencies

Dependencies are defined in `pyproject.toml` (PEP 621) and installed with pip using dependency groups (PEP 735):

| Group | Use Case | Includes |
|-------|----------|----------|
| `base` | All environments | Core Django, allauth, PWA, recaptcha, etc. |
| `development` | Local development | base + django-debug-toolbar |
| `pa` | PythonAnywhere deployment | base + pythonanywhere-core + django-anymail |
| `production` | Docker deployment | base + gunicorn + whitenoise + django-anymail |

**Install for development:**
```bash
pip install --group development
```

Note: `pip install --group <name>` installs only that group's packages (requires pip >= 25.1).

## Key Production-Ready Features

### Security
- HTTPS enforcement via `SECURE_PROXY_SSL_HEADER`
- X-Frame-Options set to `SAMEORIGIN`
- CSRF protection enabled
- Secrets managed via environment variables, never committed

### Logging
- Verbose format with timestamps and timezone
- Console handler for development
- File handler (`var/proj.log` under `BASE_DIR`) on PythonAnywhere
- Logger named `proj` under `LOGGING['loggers']`

### Email
- Disabled by default, enable via `DJANGO_EMAIL_ENABLED=True`
- Backend selected via `DJANGO_MAIL_BACKEND`: `smtp` (Gmail, default) or `anymail` (any Anymail ESP via `ANYMAIL_PROVIDER` + `ANYMAIL_OPTIONS`)
- Console backend in development (safe, no accidental sends)
- Invalid `DJANGO_MAIL_BACKEND` values fail fast with `ImproperlyConfigured` (no silent console fallback in production)

### Static/Media Files
- Development: served from `src/static/` and `src/media/`
- PythonAnywhere: collected to `var/static` and `var/media` (under `BASE_DIR`)
- Docker: static files are collected at image build time into `staticfiles/` (`STATIC_ROOT` in `settings/production.py`, outside the `/app/var` volume, which would hide them); media stays in `var/media` on the volume. `scripts/entrypoint.sh` only runs `migrate` and starts gunicorn
- Apps can have their own `static/` folders (Django finds them automatically)

## Allauth Integration

This template uses `django-allauth` for authentication:
- Login via username or email (`ACCOUNT_LOGIN_METHODS`)
- Custom signup form with honeypot field (`src.forms.CustomSignupForm`)
- Custom account adapter: `src.adapters.CustomAccountAdapter`
- Session duration: 1 year by default
- Admin login goes through allauth: `admin.site.login = secure_admin_login(admin.site.login)` in `src/urls.py` redirects `/admin/login/` to `/accounts/login/?next=...`, so admin logins get allauth's rate limits (Django's own admin login has none). Logged-in non-staff users get 403 on `/admin/`

**Do not change AUTHENTICATION_BACKENDS** unless you also update the adapter.

## LLM Integration

The template ships with built-in support for LLM/AI assistants that read the site as plain markdown.

### `llms.txt` endpoint

- Served at `/llms.txt` by `LLMView` (`src/views.py`)
- Scans every installed app under `src.apps.*` and tries to import `<app>.llm`
- Calls `get_markdown_results()` if present; any returned string is appended to the response
- Output is joined with blank lines and served as `text/plain; charset=utf-8`
- Returns 404 when no app provides content
- Response is cached for 30 days (`cache_page`)

To add content, create `<app>/llm.py`:
```python
def get_markdown_results():
    return """# My App

Useful facts about this app for AI assistants.
"""
```

### Markdown page variants

`MarkdownMiddleware` (`src/middleware.py`) lets any page also be served as raw markdown:

- Requesting `/some/page.md` strips `.md`, resolves the normal URL, then swaps the `.html` template for a `.md` sibling in `process_template_response`
- The response is served with `Content-Type: text/markdown; charset=utf-8`
- Returns 404 if no `.md` template exists for the resolved view
- Create `<template>.md` next to an existing `<template>.html` to enable this for a page

### Search engine indexing of query-string URLs

`NoindexQueryStringMiddleware` (`src/middleware.py`) adds `X-Robots-Tag: noindex, follow` to every response whose URL has a query string (filters, sorting, tracking parameters). The plain URLs, which the sitemap lists, stay indexable. To have a query URL indexed (e.g. `?page=2`), set `X-Robots-Tag` in that view; the middleware leaves an existing header alone. Don't block query URLs in `robots.txt` instead: Google can't see a `noindex` on a URL it may not fetch.

### `md_link` filter

`src/tags/markdown_tags.py` provides an `md_link` filter that appends `.md` to a URL, useful for linking between markdown variants:
```django
{% load markdown_tags %}
<a href="{{ url|md_link }}">Raw markdown</a>
```

## Custom Template Tags

Two custom template tag libraries:

| Library | Location | Purpose |
|---------|----------|---------|
| `form_tags` | `src/tags/form_tags.py` | Form rendering utilities |
| `menu_tags` | `src/tags/menu_tags.py` | Menu/navigation utilities |
| `markdown_tags` | `src/tags/markdown_tags.py` | Markdown link utilities (`md_link` filter) |

Register in `TEMPLATES['OPTIONS']['libraries']` in `_base.py`.

## Context Processors

Two context processors automatically available in all templates:

| Name | Location | Purpose |
|------|----------|---------|
| `project_settings` | `src/context_processors/settings_values.py` | Exposes project config to templates |
| `menus` | `src/context_processors/menus.py` | Navigation menu data |

## PWA Support

Django PWA configured with:
- App name, description, theme colors from settings
- Icons expected at `/static/logo.png`
- Service worker at `src/static/js/serviceworker.js`
- Configured in `_base.py` under `PWA_APP_*` settings

## Internationalization

- Languages: English and Turkish
- Locale files in `src/locale/`
- Translation strings use `gettext_lazy`
- `.mo` files are gitignored: `scripts/update.sh` (PythonAnywhere) and `Dockerfile.prod` (at image build time) run `compilemessages`

## Apps Structure

Each app follows this pattern:
```
src/apps/<app_name>/
├── __init__.py
├── admin.py
├── apps.py
├── models.py
├── views.py
├── urls.py
├── forms.py (optional)
├── signals.py (optional)
├── utils.py (optional)
├── search.py (optional, see Search)
├── llm.py (optional, see LLM Integration)
├── tests/
│   ├── __init__.py
│   └── test_*.py
├── static/<app_name>/ (optional)
└── migrations/
    ├── __init__.py
    └── 0*.py
```

## Management Commands

Place custom commands in `<app>/management/commands/`.

## Testing

**Use test settings for faster execution:**
```bash
uv run manage.py test --settings=src.settings.tests
```

Or use the script:
```bash
./scripts/test
./scripts/test src.apps.subscriptions  # run specific app tests
```

## Common Patterns

### Adding a new app
1. Create under `src/apps/<app_name>/`
2. Add to `INSTALLED_APPS` in `settings/_base.py`
3. Include URLs in `src/urls.py` with `include('src.apps.<app_name>.urls')`

### Adding environment-specific settings
1. Define in `_base.py` with a default
2. Override in `development.py` or `pa.py` as needed
3. Use `config()` for values that differ between environments

### Accessing settings in code
```python
from django.conf import settings

if settings.DEBUG:
    # development only code
```

### Project variables available everywhere
```python
from django.conf import settings

settings.PROJECT_NAME
settings.PROJECT_DOMAIN
settings.PROJECT_URL
settings.EMAIL_ENABLED
```
