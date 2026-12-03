# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

<!--
## [major.minor.patch] - yyyy-mm-dd
### Added
### Changed
### Deprecated
### Removed
### Fixed
### Security
-->

## 0.16.7 - 2026-12-03

### Added

- `NoindexQueryStringMiddleware`: responses for URLs with a query string get `X-Robots-Tag: noindex, follow`, so search engines don't index endless filter/sort/tracking variants of a page (e.g. "Duplicate without user-selected canonical" in Search Console). Plain URLs stay indexable; a view can set its own `X-Robots-Tag` to opt out

## 0.16.6 - 2026-12-03

### Security

- `/admin/login/` redirects to allauth's login page (`secure_admin_login` in `src/urls.py`). Django's admin login has no rate limiting, so it allowed unlimited password guesses; now admin logins get allauth's limits (5 failed attempts per 5 minutes per account, 10 per minute per IP). Logged-in non-staff users get 403 on `/admin/` instead of the admin login form

## 0.16.5 - 2026-12-03

### Changed

- Docker: static files are collected at image build time (`Dockerfile.prod`) instead of on every container start, saving several seconds of startup (and of downtime on each deploy). `STATIC_ROOT` in production settings moves out of the `/app/var` volume to `/app/staticfiles`; the old `/app/var/static` in existing volumes is no longer used and can be deleted

### Fixed

- Docker images now include compiled translations: `Dockerfile.prod` installs `gettext` and runs `compilemessages` at build time (skipped when the project has no `.po` files). `.mo` files are gitignored and were only compiled on PythonAnywhere (`scripts/update.sh`), so Docker deployments showed English instead of Turkish

## 0.16.4 - 2026-12-03

### Added

- `gunicorn.conf.py`: gunicorn settings in one file (bind, `GUNICORN_WORKERS`/`GUNICORN_THREADS`, access log); `scripts/entrypoint.sh` now runs just `gunicorn src.wsgi:application`
- `DJANGO_TRUSTED_CLIENT_IP_HEADER` (production settings): header with the real client IP, e.g. `CF-Connecting-IP` behind Cloudflare Tunnel. Sets `ALLAUTH_TRUSTED_CLIENT_IP_HEADER`, so allauth rate limits count per visitor instead of per proxy

### Changed

- Gunicorn access log shows the real client IP (and Cloudflare country), host and duration in ms; drops the always-empty ident/user fields; `/health/` requests are no longer logged

## 0.16.3 - 2026-12-03

### Fixed

- Prod and staging compose healthchecks probe every 2s during startup (`start_interval: 2s`, `start_period: 60s`); with `interval: 30s` the first probe ran 30s after start, so Traefik (Dokploy) kept the container out of rotation and served 404 for about a minute on every deploy. Requires Docker Engine 25+

## 0.16.2 - 2026-11-25

### Changed

- AGENTS.md: run commands with `uv run` (never bare `python` or `manage.py`), and finish release/hotfix branches with `uv run scripts/push`
- `scripts/backupdb_docker.sh` keeps only the newest 3 snapshots in `/app/backups` (configurable with `BACKUP_KEEP`)

### Fixed

- `/app/backups` created in `Dockerfile.prod` and owned by `appuser`; a new `backup_data` volume was owned by root, so `backupdb_docker.sh` failed with `SQLITE_CANTOPEN`

## 0.16.1 - 2026-11-24

### Added

- Gunicorn workers and threads configurable via `GUNICORN_WORKERS` (default 2) and `GUNICORN_THREADS` (default 1) in `scripts/entrypoint.sh`

## 0.16.0 - 2026-09-21

### Added

- Anymail support: `DJANGO_MAIL_BACKEND=anymail` with `ANYMAIL_PROVIDER` and `ANYMAIL_OPTIONS`; `django-anymail` added to `pa` and `production` dependency groups
- Anymail docs in AGENTS.md and `.production.env.example`

### Changed

- Email backend selected via `DJANGO_MAIL_BACKEND` (`smtp` or `anymail`); invalid values fail fast with `ImproperlyConfigured`
- PWA install button moved from footer to navbar

### Fixed

- PWA install button visible even when hidden: Bootstrap `d-flex` on the button overrode the `hidden` attribute; flex layout moved to an inner `<span>`

## 0.15.2 - 2026-09-09

### Changed

- Footer design

## 0.15.1 - 2026-09-09

### Fixed

- Lack of full width container below 992px

## 0.15.0 - 2026-09-09

### Added

- Breadcrumb action toolbar with copy link, share, and copy-as-markdown buttons
- Inline navbar search replacing modal search, with keyboard navigation (arrow keys, Tab, Enter) and transliteration support
- `EmailTemplate` model for reusable email templates in subscriptions
- `crumb_tags` template library: `admin_edit_link` and `admin_changelist_link` tags for superuser admin links in breadcrumbs
- `language_tags` template library: `lang_flag` and `flag` filters for flag-icons CSS integration
- YAML frontmatter template and `MarkdownMiddleware` frontmatter prepending for `.md` responses
- Page title, description, and image support in meta tags via `view.page_title`, `view.page_description`, `view.page_image`
- Flag-icons CSS library for language selector

### Changed

- Navbar: inline search input, logo image, language dropdown with flag icons instead of select
- Search: replaced modal with inline dropdown, full keyboard navigation, transliteration for Turkish characters
- Breadcrumb area layout: flex row with action buttons alongside breadcrumb items
- Container width from `container-lg` to `container`
- Base templates: `page_title` support in `<title>` and allauth layouts
- Removed old modal search and unused list-group-horizontal CSS

### Removed

- Modal search template (`includes/modal.html`)

## 0.14.2 - 2026-08-08

### Removed

- Non-existing static file references

## 0.14.1 - 2026-08-08

### Fixed

- ManifestStaticFilesStorage 500 error
## 0.14.0 - 2026-08-08

### Added

- Django 6.1 support
- uv.lock file

## 0.13.0 - 2026-08-06

### Added

- LLM integration: `/llms.txt` endpoint aggregating markdown content from each app's optional `llm.py` module
- `MarkdownMiddleware` to serve `.md` variants of pages (swaps `.html` template for `.md`, serves `text/markdown`, 404 if no `.md` template)
- `md_link` template filter to link to `.md` versions of pages

## 0.12.12 - 2026-08-06

### Added

- Template setup and sync script

## 0.12.11 - 2026-08-06

### Fixed

- Broken `icons/apple-touch-icon.png` and `icons/site.webmanifest` references in `base.html`, which caused a `Missing staticfiles manifest entry` error under `ManifestStaticFilesStorage`
- Broken social preview image references in `meta.html` (`/static/icons/meta_image.jpg` did not exist); now resolve `logo.png` through the `{% static %}` tag so they survive hashed static files storage

## 0.12.10 - 2026-08-06

### Added

- django-upgrade and django-removals to development dependencies in pyproject.toml

### Changed

- Static files storage to ManifestStaticFilesStorage in PythonAnywhere

### Removed

- STATICFILES_STORAGE setting, since it is deprecated in Django 6.0
- fail_silently parameters in mail sending functions, since it's deprecated in Django 6.0

## 0.12.9 - 2026-08-05

### Added

- Ruff tool to pyproject.toml

## 0.12.8 - 2026-08-04

### Changed

- Unify the runtime data dir across PythonAnywhere, Docker and dev: `VAR_DIR = BASE_DIR / "var"` defined once in `_base.py` replaces `/var/www/` (PA) and the `/app/data` override (production.py, now inherited from pa.py). DATABASES (sqlite in `var/`) now lives in `_base.py`
- PythonAnywhere static/media mappings and `backupdb.sh` point to `PROJECT_PATH/var`

## 0.12.7 - 2026-08-01

### Added
- Migrate dependency management from `requirements/*.txt` to `pyproject.toml`; install with pip using dependency groups (PEP 735): `pip install --group development`, `pip install --group pa`, `pip install --group production`

## 0.12.6 - 2026-07-31

### Fixed

- Type error in PythonAnywhere deployment script

## 0.12.5 - 2026-07-31

### Added

- Copy to clipboard button on all `<pre>` code blocks

### Changed

- Rename `production` environment to `pa` (PythonAnywhere): `settings/production.py` → `settings/pa.py`, `requirements/production.txt` → `requirements/pa.txt`; updated scripts, Docker prod import, and documentation accordingly
- Rename `docker_prod` environment to `production` (Docker): `settings/docker_prod.py` → `settings/production.py`, `requirements/docker_prod.txt` → `requirements/production.txt`; updated Dockerfile.prod, wsgi.py, and documentation accordingly

## 0.12.3 - 2026-07-23

### Changed

- Breadcrumbs style

## 0.12.2 - 2026-07-17

### Fixed

- Mdeditor disable flowcharts and sequence diagrams to fix JS errors.

## 0.12.1 - 2026-07-13

### Changed

- Upgrade to Python 3.14 and Django 6.0

### Fixed

- Container healthcheck to use curl instead of python so that it uses less CPU

## 0.12.0 - 2026-07-12

### Added

- Healthcheck endpoint at `/health/` for monitoring and uptime checks

## 0.11.1 - 2026-06-05

### Changed
- Add `--upgrade` flag to `pip install` in `scripts/update.sh` so dependencies are refreshed on every deploy

### Fixed
- CSRF 403 on the mdeditor upload endpoint: applying `@method_decorator(csrf_exempt, name='dispatch')` as a class decorator on `SecureMDEditorUploadView` ensures the `csrf_exempt` attribute is set on the class's own `__dict__` instead of being MRO-shadowed by `UserPassesTestMixin.dispatch`, so `as_view()` returns a view function that propagates CSRF exemption correctly

## 0.11.0 - 2026-06-04

### Added
- SuperUserRequiredMixin in `src/mixins.py` for reusable superuser-gated views

### Security
- Restrict the django-mdeditor upload endpoint to superusers (CVE-2025-13030)
- Upgrade `requests` library

## 0.10.10 - 2026-06-03

### Fixed

- Infinite 301 loop in Docker production when behind a proxy that does not preserve `X-Forwarded-Proto` (e.g. Cloudflare Tunnel) by dropping the Django-level `SECURE_SSL_REDIRECT`; HTTPS enforcement belongs at the proxy/CDN edge

## 0.10.9 - 2026-06-03

### Changed

- Docker production security https hsts

## 0.10.1 - 2026-05-12

### Fixed

- Volume issue in production docker

## 0.10.0 - 2026-05-11

### Added

- Production docker

## 0.9.6 - 2026-04-15

### Changed

- Navbar menus not showing dropdown when there is only one item

## 0.9.5 - 2026-04-11

### Changed

- chmod +x for all scripts

## 0.9.2 - 2026-04-11

### Added

- PythonAnywhere setup script

### Deleted

- Old PythonAnywhere commands like create_wsgi and create_secret_key

## 0.9.1 - 2026-04-06

### Changed

- Example app renamed to docs
- container to container-lg

## 0.9.0 - 2026-04-05

### Added

- General SearchView for modal fuzzy search

### Changed

- Example app endpoint to docs/

## 0.8.0 - 2026-04-04

### Added

- django_htmx

## 0.7.0 - 2026-04-01

### Added

- Template documentation
- ReCAPTCHA support for signup form
- Generate script for Django secret key
- AGENTS.md

### Changed

- Default port for docker-compose.yml

## 0.6.4 - 2026-03-29

### Changed

- Remove subscriptions when a user is marked as inactive

## 0.6.3 - 2026-03-29

### Added

- Custom signup form with first name and last name fields

## 0.6.2 - 2026-03-29

### Added

- Translations

## 0.6.1 - 2026-03-29

### Changed

- Upgrade DataTables to v2.3.7

## 0.6.0 - 2026-03-28

### Changed

- Dockerfile and scripts

### Removed

- mobiledetect dependency

## 0.5.0 - 2026-03-27

### Added

- Accounts app
- Subscriptions app
- Dark mode
- Modal with fuzzy search
- compilemessages support for update script

### Changed

- Language selection menu in navbar
- User dropdown menu
- Allauth profile menus on the top

### Fixed

- Mobiledetect error in tests

## 0.4.4 - 2026-03-10

### Added

- Export DJANGO_SETTINGS_MODULE in update script

## 0.4.3 - 2026-03-06

### Changed

- Allauth settings

## 0.4.2 - 2026-03-06

### Security

- Upgrade libraries

## [0.4.1] - 2026-02-23

### Changed

- Navbar menu horizontal align
- Readjust accounts page layout

### Removed

- Allauth usersessions

## [0.4.0] - 2026-02-22

### Added

- Allauth honeypot field
- PWA install button
- Flatpage edit button for admins

### Changed

- Session cookie age to 1 year
- Don't send email to password reset users if email is not registered
- Locale to en_US

### Removed

- python-dotenv library
- LocaleMiddleware

## [0.3.1] - 2026-02-15

### Added

- Push script

### Changed

- Test script
- SelectRelatedModelAdmin to utils
- Dockerfile --no-cache-dir flag for pip
- Upgrade docker python to 3.13
- Library upgrades

### Removed

- urlresolvers
- Unused form tags

## [0.3.0] - 2025-10-17
### Added
- Social links in footer
### Changed
- ALLOWED_HOSTS to accept all hosts in development
- Template text to English

## [0.2.7] - 2025-09-18
### Changed
- Deprecated allauth fields

## [0.2.6] - 2025-09-17
### Fixed
- Database backup script bug

## [0.2.5] - 2025-06-20
### Changed
- docker-compose change restart policy

## [0.2.4] - 2025-06-18
### Changed
- Simplified PWA logo logic

## [0.2.3] - 2025-06-17
### Added
- .local urls to ALLOWED_HOSTS

## [0.2.2] - 2025-06-03
### Added
- PROJECT_PORT_NUMBER environment variable
### Changed
- Docker service name to `django_app`
### Removed
- site.webmanifest
### Security
- Upgrade libraries

## [0.2.1] - 2025-06-01
### Fixed
- .env.example file

## [0.2.0] - 2025-06-01
### Added
- EMAIL_ENABLED environment variable
- Optional signup
### Changed
- Recaptcha made optional
- Database file name
### Fixed
- Internalization of contact form
- PWA errors
- HTML meta tag urls
- HTML lang attribute made dynamic
- Allauth pages layout

## [0.1.0] - 2025-05-25
### Added
- Navbar and footer link menus
