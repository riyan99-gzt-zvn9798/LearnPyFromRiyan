---
id: 10.15
title: Putting a site online
summary: From your own computer to the whole world: settings, secrets, servers and a checklist.
continues: 10-14-django-users-and-tests
before: a finished app with Flask, FastAPI or Django (lessons 10.6, 10.10 or 10.14), environment variables (lesson 4.11) and Git (lesson 7.14)
related: 7.14, 10.5, 10.6, 10.14
source: GE127 | Test-Driven Web Development with Python: Obey the Testing Goat! | Harry J.W. Percival | Making Our App Production-Ready | https://www.obeythetestinggoat.com/book/chapter_10_production_readiness.html
source: DJ018 | Django Web Framework (Python) | MDN contributors | Django Tutorial Part 11: Deploying Django to production | https://developer.mozilla.org/en-US/docs/Learn_web_development/Extensions/Server-side/Django/Deployment
source: FL002 | Flask Documentation | Pallets | Deploy to Production | https://flask.palletsprojects.com/en/stable/tutorial/deploy/
---

## What it is and when to use it

`python manage.py runserver` and `flask run` are for you alone: they're slow, and they show errors with half of your code. For a site that others can reach, you need something else:

- a computer that's always on: a **server**
- a **production server program**, which handles many visitors at the same time
- a database that can take it, and backups
- **https**, so nobody on the way can read along
- your secrets in the settings of the server, and not in your code

People call this *deploying*. It isn't difficult, but it is a list of small things, and each of them matters. That's why the most important part of this lesson is a checklist.

### Where do you put it?

| Kind of host | You take care of | When |
|---|---|---|
| Platform (PaaS), such as PythonAnywhere, Render, Railway or Heroku | your code | a first site, a small team |
| Virtual server (VPS), such as Hetzner or DigitalOcean | your code, the system, updates | more control, a fixed price |
| Containers, in any cloud | your code and an image | several services, a larger team |

Begin with a platform. You connect your Git repository, fill in a few settings, and it does the rest, including https. Prices and free plans change often, so look at those yourself.

A page without a backend, such as the site you're reading now, is even simpler: it's only files. GitHub Pages and others host those for nothing.

## The syntax

### Your app, seen from outside

A server program doesn't know Flask or Django. It wants an object to call, in a standard form: **WSGI** for ordinary Python, and **ASGI** for `async`.

| App | The object | Start it with |
|---|---|---|
| Flask | `shop:create_app()` | `gunicorn "shop:create_app()"` |
| Django | `club.wsgi:application` | `gunicorn club.wsgi:application` |
| FastAPI | `main:app` | `uvicorn main:app --workers 4` |

What's before the colon is the module, and behind it is the object. **Gunicorn** runs on Linux, and that's what nearly all servers are. On Windows you can try things out with **Waitress**: `python -m waitress club.wsgi:application`.

### Settings from outside

```syntax
import os

DEBUG = os.environ.get("DEBUG") == "1"
SECRET_KEY = os.environ["SECRET_KEY"]
ALLOWED_HOSTS = os.environ.get("HOSTS", "localhost").split()
---
os.environ.get("DEBUG") == "1" :: Only on if someone turns it on. If you forget it, you get the safe choice.
os.environ["SECRET_KEY"] :: With square brackets, the program stops if it's missing. That's better than starting with a key that everybody knows.
.split() :: Several names, with spaces between them.
```

## Go on with the project

```download 10-14-django-users-and-tests "Download the project as it was after lesson 10.14"
You need it only if you don't have your own.
```

Django checks for you if your settings are fit for the internet, and explains what's wrong:

```terminal project "Not yet, it says"
$ python manage.py check --deploy
SystemCheckError: System check identified some issues:

ERRORS:
...
System check identified 8 issues (0 silenced).
```

We leave the settings for your own computer as they are, and make a second file for the server. It takes over everything, and changes what's different:

```project club/settings_live.py "The settings for the server"
import os

from .settings import *

DEBUG = False
SECRET_KEY = os.environ["SECRET_KEY"]
ALLOWED_HOSTS = os.environ["HOSTS"].split()
CSRF_TRUSTED_ORIGINS = [f"https://{host}" for host in ALLOWED_HOSTS]

# Only https
SECURE_SSL_REDIRECT = True
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 3600

# Style sheets and pictures
STATIC_ROOT = BASE_DIR / "static_files"
MIDDLEWARE.insert(1, "whitenoise.middleware.WhiteNoiseMiddleware")

# Email, such as a link for a new password
MAILERS = {
    "default": {
        "BACKEND": "django.core.mail.backends.smtp.EmailBackend",
        "OPTIONS": {
            "host": os.environ.get("MAIL_HOST", "localhost"),
            "port": 587,
            "username": os.environ.get("MAIL_USER", ""),
            "password": os.environ.get("MAIL_PASSWORD", ""),
            "use_tls": True,
        },
    },
}
```

- With `DEBUG = False`, visitors see a short message for an error, and not your code.
- `ALLOWED_HOSTS` has the names of your site. For another name, Django gives no answer.
- `SECURE_PROXY_SSL_HEADER`: on most hosts, there's another server in front of yours, which does the https part. In this header it says how the visitor came in. Only use it if there really is such a server, because otherwise visitors could write it themselves.
- `SECURE_HSTS_SECONDS` tells browsers to come only with https from now on. Begin with an hour. When everything works, make it a year.
- During development, `runserver` hands out the style sheets. On a server nobody does, unless you arrange it. The package **WhiteNoise** is the simplest way.
- On your own computer, Django only shows emails in the terminal. To really send them, you need the data of a mail server, from your provider or from a service for it.

```project requirements.txt "What the server has to install"
django~=6.1
gunicorn
whitenoise
psycopg[binary]
```

(`psycopg` is for PostgreSQL. In the documentation of your host, you'll find how to fill in `DATABASES`.) Install them on your own computer, too: `python -m pip install -r requirements.txt`.

Now set the two variables on your own computer, to try it out. Make a key with `python -c "import secrets; print(secrets.token_urlsafe(50))"`. In PowerShell it's `$env:SECRET_KEY = "..."` and `$env:HOSTS = "club.example.com"`, and on a Mac or Linux `export SECRET_KEY="..."`. Then:

```terminal project "Check again"
$ python manage.py check --deploy --settings club.settings_live
System check identified some issues:

WARNINGS:
...
System check identified 2 issues (0 silenced).
$ python manage.py collectstatic --no-input --settings club.settings_live

131 static files copied to 'static_files'.
```

What's left are two choices about HSTS. Read what they mean before you turn them on: they're hard to undo.

On the server, in this order, for each new version:

```still "What the host has to run"
python -m pip install -r requirements.txt
python manage.py migrate --settings club.settings_live
python manage.py collectstatic --no-input --settings club.settings_live
gunicorn club.wsgi:application
```

With these settings, you can't look at the site on your own computer: it sends you to https, which `runserver` can't do. So keep using the normal settings there.

And in the settings of the host: `SECRET_KEY`, `HOSTS`, and `DJANGO_SETTINGS_MODULE` with the value `club.settings_live`.

```download 10-15-putting-a-site-online "The project, ready for the server"
Run the tests before you put anything online: `python manage.py test`.
```

## Examples

### What a server program does

```python "WSGI, by hand"
from wsgiref.util import setup_testing_defaults

def application(environ, start_response):
    """The smallest web app there is. No Flask, no Django."""
    name = environ["PATH_INFO"].strip("/") or "world"
    body = f"hello {name}".encode()
    start_response("200 OK", [("Content-Type", "text/plain"), ("Content-Length", str(len(body)))])
    return [body]

def ask(app, path):
    """What Gunicorn does for each request."""
    environ = {"PATH_INFO": path}
    setup_testing_defaults(environ)
    seen = {}

    def start_response(status, headers):
        seen.update(status=status, headers=dict(headers))

    body = b"".join(app(environ, start_response))
    return seen["status"], seen["headers"], body.decode()

print(ask(application, "/ana"))

from flask import Flask
site = Flask(__name__)
site.add_url_rule("/<name>", view_func=lambda name: f"Flask says hello to {name}")
print(ask(site, "/bo")[::2])
```
```output
('200 OK', {'Content-Type': 'text/plain', 'Content-Length': '9'}, 'hello ana')
('200 OK', 'Flask says hello to bo')
```

A Flask app is such an object, too. That's why every server program can work with every framework.

### Settings, checked at the start

```python "Stop early, with a clear message"
import os
from dataclasses import dataclass

@dataclass(frozen=True)
class Settings:
    database: str
    secret_key: str
    debug: bool = False
    workers: int = 2

    @classmethod
    def load(cls, env=os.environ):
        problems = [f"{name} isn't set" for name in ("DATABASE_URL", "SECRET_KEY") if not env.get(name)]
        if len(env.get("SECRET_KEY", "x" * 32)) < 32:
            problems.append("SECRET_KEY is too short")
        if not env.get("WORKERS", "2").isdecimal():
            problems.append("WORKERS must be a whole number")
        if problems:
            raise SystemExit("Can't start: " + "; ".join(problems))
        return cls(env["DATABASE_URL"], env["SECRET_KEY"], env.get("DEBUG") == "1", int(env.get("WORKERS", 2)))

good = Settings.load({"DATABASE_URL": "postgresql://...", "SECRET_KEY": "k" * 40, "WORKERS": "4"})
print(good.workers, good.debug)
try:
    Settings.load({"SECRET_KEY": "tea", "WORKERS": "many"})
except SystemExit as stop:
    print(stop)
```
```output
4 False
Can't start: DATABASE_URL isn't set; SECRET_KEY is too short; WORKERS must be a whole number
```

A program that doesn't start is annoying. A program that starts with the wrong database is much worse. And say everything that's wrong at once, or you'll be going round in circles.

### Is it still alive?

```python "A page for the watchman"
import sqlite3
import time

from flask import Flask

app = Flask(__name__)
app.config["DATABASE"] = "shop.db"
started = time.monotonic()

@app.get("/health")
def health():
    checks = {}
    try:
        with sqlite3.connect(app.config["DATABASE"], timeout=1) as db:
            db.execute("SELECT 1")
        checks["database"] = "ok"
    except sqlite3.Error as problem:
        checks["database"] = type(problem).__name__
    well = all(value == "ok" for value in checks.values())
    return {"checks": checks, "running for": f"{time.monotonic() - started:.0f} s"}, 200 if well else 503

browser = app.test_client()
print(browser.get("/health").status_code, browser.get("/health").json)
app.config["DATABASE"] = "no/such/folder/shop.db"
print(browser.get("/health").status_code, browser.get("/health").json["checks"])
```
```output
200 {'checks': {'database': 'ok'}, 'running for': '0 s'}
503 {'database': 'OperationalError'}
```

Many hosts ask for such a page every minute. If the answer isn't 200, they start your app again, or send you a message. Don't put secrets in it: everyone can open it.

### A realistic one: what do the logs say?

```python "Errors and slow pages"
import re
from collections import Counter, defaultdict
from statistics import quantiles

LOG = """\
10:00:01 GET /events/ 200 45ms
10:00:02 GET /events/2/ 200 38ms
10:00:02 POST /events/2/ 302 120ms
10:00:05 GET /wp-login.php 404 3ms
10:00:07 GET /events/ 200 41ms
10:00:09 GET /events/3/ 500 12ms
10:00:12 GET /search?q=tea 200 1840ms
10:00:15 GET /events/3/ 500 11ms
10:00:16 GET /search?q=pie 200 2210ms
10:00:18 GET /events/ 200 44ms
"""
LINE = re.compile(r"(?P<time>\S+) (?P<method>\w+) (?P<path>[^ ?]+)\S* (?P<status>\d{3}) (?P<ms>\d+)ms")

def page(path):
    return re.sub(r"\d+", "<n>", path)          # /events/2/ and /events/3/ are the same page

statuses, times, errors = Counter(), defaultdict(list), Counter()
for found in map(LINE.fullmatch, LOG.splitlines()):
    statuses[found["status"][0] + "xx"] += 1
    times[page(found["path"])].append(int(found["ms"]))
    if found["status"].startswith("5"):
        errors[found["path"]] += 1

print(dict(statuses))
print("errors:", dict(errors))
for name, values in sorted(times.items(), key=lambda pair: -max(pair[1])):
    print(f"{name:14} {len(values)} x, slowest {max(values)} ms")
```
```output
{'2xx': 6, '3xx': 1, '4xx': 1, '5xx': 2}
errors: {'/events/3/': 2}
/search        2 x, slowest 2210 ms
/events/<n>/   4 x, slowest 120 ms
/events/       3 x, slowest 45 ms
/wp-login.php  1 x, slowest 3 ms
```

In a minute, you know what to do: `/events/3/` is broken, and searching is much too slow. And `/wp-login.php`? That's a robot, looking for WordPress sites with a hole in them. Your site will get such visits within an hour. It's normal, and it's why you follow the checklist.

> **Try this:** also show how many visits there were per hour.

## The checklist

**Before you go online**

1. All tests pass, and everything is in Git.
2. `DEBUG` is off.
3. Secrets are in environment variables, and never in Git. Did one ever get into Git? Then make a new one: it's still in the history.
4. `ALLOWED_HOSTS` (Django) has only your own names.
5. A real server program, and not `runserver` or `flask run`.
6. Https everywhere, and cookies with `Secure`.
7. The versions of your packages are fixed, so that the server gets the same ones as you.

**In the first week**

8. **Backups**, each day, on another computer. And once, really put one back. Before that, you don't know if they work.
9. Errors reach you: by email, or with a service such as Sentry.
10. Something looks at your health page every few minutes.

**After that**

11. Update your packages regularly. Security problems become known, and then robots try them out.
12. Put small changes online often. If something goes wrong, you know which change it was, and you can go back.

## Common mistakes

### It works on my computer

That's nearly always one of these: a package that you installed but that isn't in `requirements.txt`, a setting that's missing on the server, a capital letter in a file name (Windows doesn't care, Linux does), or a table that isn't there because `migrate` hasn't run.

### The style sheet is gone

With `DEBUG = False`, Django doesn't hand out static files any more. Use `collectstatic` and WhiteNoise, or let the host do it.

### SQLite, and then everything is gone

On many platforms, the disk is emptied with each new version, and your `db.sqlite3` with it. Use the database that the platform offers. On your own server, SQLite is fine for a small site, as long as you make backups.

### Changing things on the server itself

If you quickly repair something on the server, the next version will undo it, and nobody knows what happened. Change it on your own computer, put it in Git, and send it from there.

## Exercises

::: exercise as-bool "Yes or no?"
Environment variables are always texts. Write `as_bool(text, default=False)`. `"1"`, `"true"`, `"yes"` and `"on"` mean `True`, and `"0"`, `"false"`, `"no"`, `"off"` and an empty text mean `False`, whatever the capitals and spaces around them. For `None` it returns the default. For anything else, it raises a `ValueError` with the text in the message.

```starter
def as_bool(text, default=False):
    return bool(text)

print(as_bool("False"))
```
hint: `text.strip().lower()`, and then look in two sets.
```solution
def as_bool(text, default=False):
    if text is None:
        return default
    word = text.strip().lower()
    if word in {"1", "true", "yes", "on"}:
        return True
    if word in {"0", "false", "no", "off", ""}:
        return False
    raise ValueError(f"expected yes or no, not {text!r}")

print(as_bool("False"))
```

```tests
# Yes
assert all(as_bool(_t) is True for _t in ["1", "true", "YES", " on "]), "1, true, YES and ' on ' all mean True."
# No
assert all(as_bool(_t) is False for _t in ["0", "False", "no", "OFF", ""]), "0, False, no, OFF and '' all mean False."
# Not set
assert as_bool(None) is False and as_bool(None, default=True) is True, "None gives the default."
assert as_bool("", default=True) is False
# Something else
try:
    as_bool("maybe")
except ValueError as _problem:
    assert "maybe" in str(_problem), "The message should show the text."
else:
    raise AssertionError("'maybe' should give a ValueError.")
```
```wrong
def as_bool(text, default=False):
    if not text:
        return default
    word = text.strip().lower()
    if word in {"1", "true", "yes", "on"}:
        return True
    if word in {"0", "false", "no", "off"}:
        return False
    raise ValueError(f"expected yes or no, not {text!r}")
```
:::

::: exercise wsgi-wrapper "A layer around an app"
Write `secure(app)`. It returns a new WSGI app that does the same as `app`, but adds the header `X-Content-Type-Options: nosniff` to each answer. If the visitor came with http, so `environ["wsgi.url_scheme"]` is `"http"`, it doesn't call `app` at all, but sends the visitor to the same address with `https`: status `301 Moved Permanently`, with the header `Location`.

```starter
def secure(app):
    return app

def site(environ, start_response):
    start_response("200 OK", [("Content-Type", "text/plain")])
    return [b"hello"]
```
hint: A function in a function: `def wrapper(environ, start_response):`.
hint: Give `app` your own `start_response`, which adds the header and calls the real one.
hint: The address is `f"https://{environ['HTTP_HOST']}{environ['PATH_INFO']}"`.
```solution
def secure(app):
    extra = ("X-Content-Type-Options", "nosniff")

    def wrapper(environ, start_response):
        if environ["wsgi.url_scheme"] == "http":
            address = f"https://{environ['HTTP_HOST']}{environ['PATH_INFO']}"
            start_response("301 Moved Permanently", [("Location", address), extra])
            return [b""]

        def start_with_header(status, headers, *rest):
            return start_response(status, [*headers, extra], *rest)

        return app(environ, start_with_header)
    return wrapper

def site(environ, start_response):
    start_response("200 OK", [("Content-Type", "text/plain")])
    return [b"hello"]
```

```tests
_calls = []
def _app(environ, start_response):
    _calls.append(environ["PATH_INFO"])
    start_response("404 Not Found", [("Content-Type", "text/plain")])
    return [b"nothing"]
def _ask(app, scheme):
    _seen = {}
    def _start(status, headers, *rest): _seen.update(status=status, headers=headers)
    _body = b"".join(app({"wsgi.url_scheme": scheme, "HTTP_HOST": "club.example", "PATH_INFO": "/tea"}, _start))
    return _seen["status"], dict(_seen["headers"]), _body
# With https: the same answer, with one header more
_s, _h, _b = _ask(secure(_app), "https")
assert _s == "404 Not Found" and _b == b"nothing", f"The answer of the app changed: {_s} {_b}."
assert _h == {"Content-Type": "text/plain", "X-Content-Type-Options": "nosniff"}, f"The headers are {_h}."
# With http: go to https
_calls.clear()
_s, _h, _b = _ask(secure(_app), "http")
assert _s.startswith("301") and _h.get("Location") == "https://club.example/tea", f"With http I got {_s} and {_h}."
assert _calls == [], "With http, the app shouldn't be called."
# The app itself hasn't changed
assert "X-Content-Type-Options" not in _ask(_app, "https")[1]
```
```wrong
def secure(app):
    def wrapper(environ, start_response):
        body = app(environ, lambda status, headers, *rest: start_response(status, [*headers, ("X-Content-Type-Options", "nosniff")], *rest))
        if environ["wsgi.url_scheme"] == "http":
            start_response("301 Moved Permanently", [("Location", f"https://{environ['HTTP_HOST']}{environ['PATH_INFO']}")])
            return [b""]
        return body
    return wrapper
```
:::

::: exercise keep-backups "Which backups do you keep?"
There's a backup for each day, and the disk is filling up. Write `to_delete(days, today)`. `days` is a list of dates. Keep the backups of the last 7 days (today and the six before it), and the first backup of each month. Return the others, oldest first.

```starter
from datetime import date, timedelta

def to_delete(days, today):
    return []

days = [date(2026, 12, 24) - timedelta(days=n) for n in range(40)]
print(len(to_delete(days, today=date(2026, 12, 24))))
```
hint: `today - day < timedelta(days=7)` for the last week.
hint: The first backup of a month isn't always on the 1st. Go through the sorted days, and remember which `(year, month)` you've seen.
```solution
from datetime import date, timedelta

def to_delete(days, today):
    old, months = [], set()
    for day in sorted(days):
        first = (day.year, day.month) not in months
        months.add((day.year, day.month))
        if not first and today - day >= timedelta(days=7):
            old.append(day)
    return old

days = [date(2026, 12, 24) - timedelta(days=n) for n in range(40)]
print(len(to_delete(days, today=date(2026, 12, 24))))
```

```tests
_t = date(2026, 3, 20)
_d = lambda m, d, y=2026: date(y, m, d)
# The last week
assert to_delete([_t - timedelta(days=_n) for _n in range(7)], _t) == [], "All seven of these are from the last week."
# One day older, and not the first of the month
assert to_delete([_d(3, 1), _d(3, 13), _d(3, 14)], _t) == [_d(3, 13)], f"I got {to_delete([_d(3, 1), _d(3, 13), _d(3, 14)], _t)}. 13 March is too old, 14 March just isn't."
# The first backup of a month isn't always on the 1st
assert to_delete([_d(2, 9), _d(2, 5), _d(2, 20)], _t) == [_d(2, 9), _d(2, 20)], "The first backup in February is the one of the 5th. Give the others back, oldest first."
# The same month in another year
assert to_delete([_d(2, 5, 2025), _d(2, 6, 2026)], _t) == [], "February 2025 and February 2026 are two different months."
```
```wrong
from datetime import date, timedelta

def to_delete(days, today):
    return [day for day in sorted(days) if day.day != 1 and today - day >= timedelta(days=7)]
```
:::

## Quiz

```quiz
? Why don't you use `flask run` or `runserver` for a real site?
- They don't work on Linux :: They do.
+ They aren't made for many visitors, and in debug mode they show your code when there's an error :: Use Gunicorn, Uvicorn or Waitress.
- They cost money :: They're free.

? Your secret key was in Git for a day, and you've deleted it. What now?
- Nothing, it's gone :: It's still in the history.
+ Make a new key, and set it on the server :: Consider the old one as known to everybody.
- Delete the repository :: Someone may have copied it already.

? What's the best way to know that your backups work?
- Look at how large the files are :: A large file can be broken, too.
+ Put one back, on another computer :: Do that once in a while.
- Make them more often :: More backups that don't work won't help you.
```
