from decouple import config

from .pa import *


CSRF_TRUSTED_ORIGINS = [f"https://{h}" for h in ALLOWED_HOSTS]
CSRF_COOKIE_SECURE = True
SESSION_COOKIE_SECURE = True
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

# Header carrying the real client IP, set by a trusted proxy in front of the app
# (e.g. CF-Connecting-IP behind Cloudflare). Unset: allauth rate limits use REMOTE_ADDR.
ALLAUTH_TRUSTED_CLIENT_IP_HEADER = config('DJANGO_TRUSTED_CLIENT_IP_HEADER', default=None)
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True

# Static files are part of the image (collected at build time in Dockerfile.prod), not the /app/var volume:
# the volume would hide anything the image puts under /app/var.
STATIC_ROOT = BASE_DIR / "staticfiles"

WHITENOISE_MANIFEST_STRICT = False
STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": 'whitenoise.storage.CompressedManifestStaticFilesStorage',
    },
}

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
] + [m for m in MIDDLEWARE if m != 'django.middleware.security.SecurityMiddleware']
