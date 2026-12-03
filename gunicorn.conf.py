"""Gunicorn settings for the Docker image.

Gunicorn loads this file automatically from its working directory (/app).
Command-line flags still override anything set here.
"""

import logging
import os

bind = "0.0.0.0:8000"

# Each worker is a separate process (~200 MB RAM). Threads > 1 switches to the gthread worker class.
workers = int(os.environ.get("GUNICORN_WORKERS", 2))
threads = int(os.environ.get("GUNICORN_THREADS", 1))

# Access log to stdout, so it shows up in `docker logs` and Dokploy.
accesslog = "-"

# Behind a proxy, REMOTE_ADDR is the proxy (e.g. Traefik). When a trusted header with the
# real client IP is configured (e.g. CF-Connecting-IP behind Cloudflare), log that instead.
_ip_header = os.environ.get("DJANGO_TRUSTED_CLIENT_IP_HEADER", "").strip().lower()
_client = "%({" + _ip_header + "}i)s" if _ip_header else "%(h)s"
# Cloudflare also sends the visitor's country.
if _ip_header == "cf-connecting-ip":
    _client += " %({cf-ipcountry}i)s"

# e.g. 203.0.113.7 NL [03/Dec/2026:11:55:31 +0300] example.com "GET / HTTP/1.1" 200 74972 41ms "https://example.com/" "Mozilla/5.0 ..."
access_log_format = _client + ' %(t)s %({host}i)s "%(r)s" %(s)s %(b)s %(M)sms "%(f)s" "%(a)s"'


class _SkipHealthChecks(logging.Filter):
    """Drop access log lines for the container healthcheck endpoint."""

    def filter(self, record):
        atoms = record.args if isinstance(record.args, dict) else {}
        return atoms.get("U") != "/health/"


def on_starting(server):
    logging.getLogger("gunicorn.access").addFilter(_SkipHealthChecks())
