"""
Django settings for the Saleysan website.

Environment variables (all optional in development):
  DJANGO_SECRET_KEY, DJANGO_DEBUG ("1"/"0"), DJANGO_ALLOWED_HOSTS (comma separated),
  DJANGO_CSRF_TRUSTED_ORIGINS (comma separated, with scheme), DJANGO_EMAIL_BACKEND,
  EMAIL_HOST, EMAIL_PORT, EMAIL_HOST_USER, EMAIL_HOST_PASSWORD, EMAIL_USE_TLS, DEFAULT_FROM_EMAIL
"""

import os
from pathlib import Path

from django.templatetags.static import static
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _

BASE_DIR = Path(__file__).resolve().parent.parent


def load_env_file(path):
    """Read KEY=value lines from a .env file (used on the server). Real env vars win."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


load_env_file(BASE_DIR / ".env")


def env_list(name, default=""):
    return [v.strip() for v in os.environ.get(name, default).split(",") if v.strip()]


DEBUG = os.environ.get("DJANGO_DEBUG", "1") == "1"
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "")
if not SECRET_KEY:
    if not DEBUG:
        raise RuntimeError("DJANGO_SECRET_KEY must be set when DJANGO_DEBUG=0 (see .env.example).")
    SECRET_KEY = "django-insecure-dev-only-change-me-)l8l!x8u0&@h3e$pmxj6of+nk0lyca4b0"
ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1,[::1]")
CSRF_TRUSTED_ORIGINS = env_list("DJANGO_CSRF_TRUSTED_ORIGINS")

INSTALLED_APPS = [
    # Unfold must come before django.contrib.admin
    "unfold",
    "unfold.contrib.forms",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sitemaps",
    "django.contrib.humanize",
    "core",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.gzip.GZipMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "saleysan.urls"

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
                "core.context_processors.site_context",
            ],
        },
    },
]

WSGI_APPLICATION = "saleysan.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

CACHES = {
    "default": {
        # File cache is shared by all server workers, so admin edits clear it everywhere at once.
        "BACKEND": "django.core.cache.backends.filebased.FileBasedCache",
        "LOCATION": BASE_DIR / ".cache",
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": (
            "django.contrib.staticfiles.storage.StaticFilesStorage"
            if DEBUG
            else "whitenoise.storage.CompressedManifestStaticFilesStorage"
        )
    },
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Email (contact-form notifications). Console backend in development.
EMAIL_BACKEND = os.environ.get(
    "DJANGO_EMAIL_BACKEND", "django.core.mail.backends.console.EmailBackend"
)
EMAIL_HOST = os.environ.get("EMAIL_HOST", "localhost")
EMAIL_PORT = int(os.environ.get("EMAIL_PORT", "587"))
EMAIL_HOST_USER = os.environ.get("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.environ.get("EMAIL_HOST_PASSWORD", "")
EMAIL_USE_TLS = os.environ.get("EMAIL_USE_TLS", "1") == "1"
DEFAULT_FROM_EMAIL = os.environ.get("DEFAULT_FROM_EMAIL", "Saleysan Website <no-reply@saleysan.example>")

if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
    # Turn on once HTTPS works (the setup script does this after the certificate is issued).
    if os.environ.get("DJANGO_HTTPS", "0") == "1":
        SECURE_SSL_REDIRECT = True
        SECURE_HSTS_SECONDS = 60 * 60 * 24 * 30
        SECURE_HSTS_INCLUDE_SUBDOMAINS = False

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "root": {"handlers": ["console"], "level": "WARNING"},
}

# ---------------------------------------------------------------------------
# Unfold admin theme
# ---------------------------------------------------------------------------
UNFOLD = {
    "SITE_TITLE": "Saleysan Admin",
    "SITE_HEADER": "Saleysan",
    "SITE_SUBHEADER": "Website control panel",
    "SITE_URL": "/",
    "SITE_ICON": lambda request: static("img/favicon.png"),
    "SITE_FAVICONS": [
        {"rel": "icon", "type": "image/png", "sizes": "256x256", "href": lambda request: static("img/favicon.png")},
    ],
    "SHOW_HISTORY": True,
    "SHOW_VIEW_ON_SITE": True,
    "SHOW_BACK_BUTTON": True,
    "ENVIRONMENT": "core.admin_dashboard.environment_callback",
    "DASHBOARD_CALLBACK": "core.admin_dashboard.dashboard_callback",
    "LOGIN": {"image": lambda request: static("img/admin-login.jpg")},
    "COLORS": {
        "primary": {
            "50": "#eef5ff",
            "100": "#d9e8ff",
            "200": "#bcd7ff",
            "300": "#8ebeff",
            "400": "#5899fd",
            "500": "#3274f6",
            "600": "#1c56eb",
            "700": "#1543c4",
            "800": "#0f4f9e",
            "900": "#123d7a",
            "950": "#0d2550",
        },
    },
    "COMMAND": {"search_models": True, "show_history": True},
    "SIDEBAR": {
        "show_search": True,
        "show_all_applications": False,
        "navigation": [
            {
                "title": _("Overview"),
                "separator": False,
                "items": [
                    {"title": _("Dashboard"), "icon": "dashboard", "link": reverse_lazy("admin:index")},
                    {
                        "title": _("Contact messages"),
                        "icon": "mail",
                        "link": reverse_lazy("admin:core_contactmessage_changelist"),
                        "badge": "core.admin_dashboard.unread_messages_badge",
                    },
                    {"title": _("Newsletter subscribers"), "icon": "group_add", "link": reverse_lazy("admin:core_subscriber_changelist")},
                ],
            },
            {
                "title": _("Site setup"),
                "separator": True,
                "collapsible": False,
                "items": [
                    {"title": _("Site settings & contacts"), "icon": "settings", "link": reverse_lazy("admin:core_sitesettings_changelist")},
                    {"title": _("Pages & SEO"), "icon": "web", "link": reverse_lazy("admin:core_page_changelist")},
                    {"title": _("Custom / legal pages"), "icon": "description", "link": reverse_lazy("admin:core_custompage_changelist")},
                ],
            },
            {
                "title": _("Page content"),
                "separator": True,
                "collapsible": False,
                "items": [
                    {"title": _("Hero stats"), "icon": "monitoring", "link": reverse_lazy("admin:core_stat_changelist")},
                    {"title": _("Strategic pillars"), "icon": "account_balance", "link": reverse_lazy("admin:core_pillar_changelist")},
                    {"title": _("How it works steps"), "icon": "format_list_numbered", "link": reverse_lazy("admin:core_step_changelist")},
                    {"title": _("Services"), "icon": "widgets", "link": reverse_lazy("admin:core_service_changelist")},
                    {"title": _("Roadmap phases"), "icon": "route", "link": reverse_lazy("admin:core_phase_changelist")},
                    {"title": _("Markets"), "icon": "public", "link": reverse_lazy("admin:core_market_changelist")},
                    {"title": _("Partners"), "icon": "handshake", "link": reverse_lazy("admin:core_partner_changelist")},
                    {"title": _("Team members"), "icon": "badge", "link": reverse_lazy("admin:core_teammember_changelist")},
                    {"title": _("Testimonials"), "icon": "format_quote", "link": reverse_lazy("admin:core_testimonial_changelist")},
                    {"title": _("FAQs"), "icon": "help", "link": reverse_lazy("admin:core_faq_changelist")},
                ],
            },
            {
                "title": _("News & insights"),
                "separator": True,
                "collapsible": False,
                "items": [
                    {"title": _("Articles"), "icon": "article", "link": reverse_lazy("admin:core_post_changelist")},
                    {"title": _("Categories"), "icon": "label", "link": reverse_lazy("admin:core_category_changelist")},
                ],
            },
            {
                "title": _("Users & access"),
                "separator": True,
                "collapsible": True,
                "items": [
                    {"title": _("Users"), "icon": "person", "link": reverse_lazy("admin:auth_user_changelist")},
                    {"title": _("Groups"), "icon": "groups", "link": reverse_lazy("admin:auth_group_changelist")},
                ],
            },
        ],
    },
}
