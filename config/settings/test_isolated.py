"""Isolated settings for synthetic SQLite tests.

This module intentionally does not import base.py. It requires an explicit
OPSAI_ISOLATED_ROOT outside the repository and never reads dotenv files.
"""

import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured


BASE_DIR = Path(__file__).resolve().parents[2]
_isolated_root_value = os.environ.get("OPSAI_ISOLATED_ROOT", "").strip()
if not _isolated_root_value:
    raise ImproperlyConfigured(
        "OPSAI_ISOLATED_ROOT must point to a dedicated synthetic test directory"
    )

ISOLATED_ROOT = Path(_isolated_root_value).resolve()
if ISOLATED_ROOT == BASE_DIR or BASE_DIR in ISOLATED_ROOT.parents:
    raise ImproperlyConfigured("OPSAI_ISOLATED_ROOT must be outside the project root")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "apps.core.apps.CoreConfig",
    "apps.accounts.apps.AccountsConfig",
    "apps.knowledge.apps.KnowledgeConfig",
    "apps.search.apps.SearchConfig",
    "apps.workflow.apps.WorkflowConfig",
    "apps.dingtalk.apps.DingtalkConfig",
    "apps.service_desk.apps.ServiceDeskConfig",
    "apps.audit.apps.AuditConfig",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    }
]
WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

AUTH_PASSWORD_VALIDATORS = []
LOGIN_URL = "employee-login"
LOGIN_REDIRECT_URL = "knowledge:home"
LANGUAGE_CODE = "zh-hans"
TIME_ZONE = "Asia/Shanghai"
USE_I18N = True
USE_TZ = True

DEBUG = False
SECRET_KEY = "opsai-isolated-test-only-key"
ALLOWED_HOSTS = ["testserver", "localhost"]
CSRF_COOKIE_SECURE = False
SESSION_COOKIE_SECURE = False
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
X_FRAME_OPTIONS = "DENY"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": ":memory:",
    }
}
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": "opsai-isolated-test-cache",
    }
}

STATIC_URL = "static/"
STATIC_ROOT = ISOLATED_ROOT / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]
MEDIA_URL = "/media/"
MEDIA_ROOT = ISOLATED_ROOT / "media"
ISOLATED_LOG_ROOT = ISOLATED_ROOT / "logs"

EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
AUTH_USER_MODEL = "accounts.User"
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]

# External integrations are disabled by default.
DEV_LOGIN_ENABLED = False
DINGTALK_SSO_STATE_TTL_SECONDS = 300
SERVICE_DESK_REQUEST_URL = ""
KNOWLEDGE_IT_USER_GROUP_ID = None
KNOWLEDGE_MEDIA_MAX_IMAGE_BYTES = 5 * 1024 * 1024
KNOWLEDGE_MEDIA_MAX_DOCUMENT_BYTES = 10 * 1024 * 1024
KNOWLEDGE_MEDIA_CLAMD_HOST = ""
KNOWLEDGE_MEDIA_CLAMD_PORT = 3310
KNOWLEDGE_MEDIA_CLAMD_TIMEOUT_SECONDS = 1

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "root": {"handlers": ["console"], "level": "WARNING"},
}
