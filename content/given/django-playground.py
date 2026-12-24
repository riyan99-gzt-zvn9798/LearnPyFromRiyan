"""A Django project in memory, so that you can try things in a single file.

In a real project, settings.py and manage.py do this work.
"""
import django
from django.apps import AppConfig
from django.conf import settings

templates = {}                      # name of a template: its text


class Club(AppConfig):
    name, label, path = "__main__", "club", "."


settings.configure(
    DEBUG=True,
    SECRET_KEY="only for trying things",
    ALLOWED_HOSTS=["*"],
    ROOT_URLCONF="__main__",        # urlpatterns are in your own program
    LOGIN_URL="/login/",
    INSTALLED_APPS=["django.contrib.auth", "django.contrib.contenttypes", "django.contrib.sessions", "django.contrib.messages", "playground.Club"],
    MIDDLEWARE=[
        "django.contrib.sessions.middleware.SessionMiddleware",
        "django.middleware.common.CommonMiddleware",
        "django.middleware.csrf.CsrfViewMiddleware",
        "django.contrib.auth.middleware.AuthenticationMiddleware",
        "django.contrib.messages.middleware.MessageMiddleware",
    ],
    DATABASES={"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}},
    PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"],      # quick, but not safe: only here
    LOGGING={"version": 1, "disable_existing_loggers": False, "loggers": {"django": {"level": "CRITICAL"}}},
    TEMPLATES=[{
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "OPTIONS": {
            "loaders": [("django.template.loaders.locmem.Loader", templates)],
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    }],
)
django.setup()

from django.core.management import call_command
from django.db import connection
from django.test import Client


def make_tables(*models):
    """What makemigrations and migrate do in a real project."""
    call_command("migrate", verbosity=0)
    with connection.schema_editor() as editor:
        for model in models:
            editor.create_model(model)
