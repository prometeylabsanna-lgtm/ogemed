"""Production settings (DigitalOcean Droplet or Vercel demo + SQLite)."""
import os

from .base import *  # noqa: F401,F403
from .base import BASE_DIR, env

DEBUG = False

_ON_VERCEL = bool(
    os.environ.get("VERCEL")
    or os.environ.get("VERCEL_ENV")
    or os.environ.get("VERCEL_GIT_COMMIT_SHA")
)
_DEMO_SECRET = "vercel-demo-insecure-key-not-for-real-production"
SECRET_KEY = (env("SECRET_KEY", default=_DEMO_SECRET) or "").strip() or _DEMO_SECRET

ALLOWED_HOSTS = env.list("ALLOWED_HOSTS", default=[])
CSRF_TRUSTED_ORIGINS = env.list("CSRF_TRUSTED_ORIGINS", default=[])

if _ON_VERCEL:
    ALLOWED_HOSTS = list(ALLOWED_HOSTS)
    for host in (".vercel.app", os.environ.get("VERCEL_URL", "")):
        if host and host not in ALLOWED_HOSTS:
            ALLOWED_HOSTS.append(host)
    prod_host = os.environ.get("VERCEL_PROJECT_PRODUCTION_URL", "")
    if prod_host and prod_host not in ALLOWED_HOSTS:
        ALLOWED_HOSTS.append(prod_host)
    if "https://*.vercel.app" not in CSRF_TRUSTED_ORIGINS:
        CSRF_TRUSTED_ORIGINS = list(CSRF_TRUSTED_ORIGINS) + ["https://*.vercel.app"]
    vercel_url = os.environ.get("VERCEL_URL", "")
    if vercel_url:
        origin = f"https://{vercel_url}"
        if origin not in CSRF_TRUSTED_ORIGINS:
            CSRF_TRUSTED_ORIGINS.append(origin)

if not ALLOWED_HOSTS:
    ALLOWED_HOSTS = ["*"]

# Postgres на Vercel — якщо заданий DATABASE_URL (Neon тощо).
# Інакше демо-SQLite у /tmp (зміни адмінки між інстансами не тримаються).
_database_url = (os.environ.get("DATABASE_URL") or "").strip()
if _database_url:
    DATABASES = {"default": env.db("DATABASE_URL")}
    DATABASES["default"]["CONN_MAX_AGE"] = 0 if _ON_VERCEL else 60
    DATABASES["default"]["CONN_HEALTH_CHECKS"] = True
    if _ON_VERCEL or "sslmode" in _database_url or "neon.tech" in _database_url:
        DATABASES["default"].setdefault("OPTIONS", {})
        DATABASES["default"]["OPTIONS"].setdefault("sslmode", "require")
else:
    from config.vercel_sqlite import sqlite_name

    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": sqlite_name(),
        }
    }

SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
USE_X_FORWARDED_HOST = True
SECURE_SSL_REDIRECT = env.bool("SECURE_SSL_REDIRECT", default=True)
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SAMESITE = "Lax"
# Vercel: SQLite у /tmp не спільний між лямбдами — кошик зникав на /oformlennya/.
if _ON_VERCEL:
    SESSION_ENGINE = "django.contrib.sessions.backends.signed_cookies"
    # Адмінка + повідомлення роздувають cookie; без цього сесія «рветься».
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_AGE = 60 * 60 * 12
    SESSION_SAVE_EVERY_REQUEST = False
    MESSAGE_STORAGE = "django.contrib.messages.storage.cookie.CookieStorage"
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"
SECURE_HSTS_SECONDS = env.int("SECURE_HSTS_SECONDS", default=86400)
SECURE_HSTS_INCLUDE_SUBDOMAINS = env.bool("SECURE_HSTS_INCLUDE_SUBDOMAINS", default=True)
SECURE_HSTS_PRELOAD = env.bool("SECURE_HSTS_PRELOAD", default=False)

# Static cache: ?v=STATIC_VERSION busts on deploy
WHITENOISE_MAX_AGE = 31536000

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "apps.core.middleware.ContentSecurityPolicyMiddleware",
    "apps.core.middleware.MediaCacheControlMiddleware",
    "apps.catalog.middleware.SlugRedirectMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "apps.core.middleware.ForceAdminUkrainianMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "django_htmx.middleware.HtmxMiddleware",
]

STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": (
            "whitenoise.storage.CompressedStaticFilesStorage"
            if _ON_VERCEL
            else "django.contrib.staticfiles.storage.ManifestStaticFilesStorage"
        ),
    },
}

STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_ROOT = env("MEDIA_ROOT", default=str(BASE_DIR / "media"))

AWS_STORAGE_BUCKET_NAME = env("AWS_STORAGE_BUCKET_NAME", default="")
AWS_ACCESS_KEY_ID = env("AWS_ACCESS_KEY_ID", default="")
AWS_SECRET_ACCESS_KEY = env("AWS_SECRET_ACCESS_KEY", default="")
AWS_S3_ENDPOINT_URL = env("AWS_S3_ENDPOINT_URL", default="")
AWS_S3_REGION_NAME = env("AWS_S3_REGION_NAME", default="auto")
AWS_S3_CUSTOM_DOMAIN = env("AWS_S3_CUSTOM_DOMAIN", default="")
AWS_S3_SIGNATURE_VERSION = "s3v4"
AWS_QUERYSTRING_AUTH = False
AWS_DEFAULT_ACL = None
AWS_S3_FILE_OVERWRITE = False
AWS_S3_OBJECT_PARAMETERS = {"CacheControl": "max-age=86400"}

_use_s3 = bool(AWS_STORAGE_BUCKET_NAME)

# Vercel без S3: писати в /tmp, читати також seed з білду.
if _ON_VERCEL and not _use_s3:
    from config.vercel_media import media_root

    MEDIA_ROOT = media_root()
    STORAGES["default"] = {
        "BACKEND": "config.vercel_media.VercelMediaStorage",
    }

if _use_s3:
    STORAGES["default"] = {
        "BACKEND": "storages.backends.s3.S3Storage",
    }
    if AWS_S3_CUSTOM_DOMAIN:
        MEDIA_URL = f"https://{AWS_S3_CUSTOM_DOMAIN}/"

# Віддавати /media/ самим Django лише для локального FS (не для S3).
SERVE_MEDIA = STORAGES["default"]["BACKEND"] in (
    "django.core.files.storage.FileSystemStorage",
    "config.vercel_media.VercelMediaStorage",
)
NOTIFY_USE_QUEUE = False if (_ON_VERCEL or not _database_url) else NOTIFY_USE_QUEUE

if _ON_VERCEL:
    _vercel_host = os.environ.get("VERCEL_URL", "")
    if _vercel_host:
        SITE_URL = env("SITE_URL", default=f"https://{_vercel_host}")
