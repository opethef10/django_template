#!/bin/bash
set -e

python manage.py migrate --noinput

python manage.py collectstatic --noinput

# Gunicorn settings (workers, threads, access log format) live in /app/gunicorn.conf.py.
exec gunicorn src.wsgi:application
