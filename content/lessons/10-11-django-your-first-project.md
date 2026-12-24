---
id: 10.11
title: Django: your first project
summary: Set up a complete website, and make your own pages appear.
before: how the web works (lesson 10.1), virtual environments (lesson 4.10), and packages (lesson 4.9)
related: 10.1, 10.2, 10.12, 10.13
source: DJ012 | Django Official Documentation | Django Software Foundation | Writing your first Django app, parts 1 and 3 | https://docs.djangoproject.com/en/6.1/intro/tutorial01/
source: DJ004 | Django Girls Tutorial | Django Girls | Your first Django project!, and Django URLs | https://tutorial.djangogirls.org/en/django_start_project/
---

## What it is and when to use it

Flask gives you a small box with the most important tools, and you choose the rest. **Django** gives you the whole workshop: a database with migrations, forms, users with passwords, security, and pages on which you manage your data (the *admin*). They all fit together, and thousands of sites have been using them for years.

You'd use Django for a site with a lot of different data: a shop, a school, a club, a news site. You learn more before you begin, and it has its own way of doing things. For one page or a small API, Flask or FastAPI is lighter.

In this lesson and the next three, you build one site: the website of a club that organises events. People can look at the events and sign up.

Two words that you need:

- A **project** is the whole site, with its settings.
- An **app** is a part with one subject, such as `events`. A project has one or more apps.

## The syntax

A page is a function, as in Flask. In Django, it's called a **view**. The addresses aren't above the function, but in a list of their own.

```syntax
from django.http import HttpResponse
from django.urls import path
from . import views

def detail(request, number):
    return HttpResponse(f"event {number}")

app_name = "events"
urlpatterns = [
    path("<int:number>/", views.detail, name="detail"),
]
---
def detail(request, number): :: A view. The first argument is always the request.
HttpResponse(f"event {number}") :: You always return a response. A plain text isn't enough.
urlpatterns = [ :: The list of addresses. Django goes through it from top to bottom.
path("<int:number>/", views.detail, name="detail") :: The address, the view that belongs to it, and a name. `<int:number>` only fits a whole number.
app_name = "events" :: The name goes in front, so this address is called `events:detail`.
```

With that name, you make a link: `reverse("events:detail", args=[7])` gives `/events/7/`. Addresses end with a `/` in Django.

## Set up the project

Do this on your own computer. Make a folder `club-site`, open a terminal there, and make a virtual environment ([[4.10|lesson 4.10]]). Install Django with `python -m pip install django`. Then:

```terminal project "A project and an app"
$ python -m django startproject club .
$ python manage.py startapp events
```

There's no answer, but there are a lot of new files. Don't forget the dot at the end of the first command. It means: in this folder.

```still "What's what"
manage.py              all the commands: python manage.py ...
club/
    settings.py        the settings of the whole site
    urls.py            the first list of addresses
    asgi.py  wsgi.py   for the real server, later
events/
    models.py          the data (lesson 10.12)
    views.py           the pages
    admin.py           the pages on which you manage the data (lesson 10.12)
    tests.py           the tests (lesson 10.14)
    migrations/        changes to the database (lesson 10.12)
```

Tell the project about the new app:

```project club/settings.py below `INSTALLED_APPS = [` "Add the app"
    'events',
```

Now the pages. For the time being, the events are in a dictionary.

```project events/views.py "Two pages"
from django.http import Http404, HttpResponse
from django.urls import reverse
from django.utils.html import format_html, format_html_join

EVENTS = {1: "Bread baking", 2: "Bicycle repair", 3: "Choir & soup"}


def index(request):
    links = format_html_join("", '<li><a href="{}">{}</a></li>', ((reverse("events:detail", args=[n]), title) for n, title in EVENTS.items()))
    return HttpResponse(format_html("<h1>Our events</h1><ul>{}</ul>", links))


def detail(request, number):
    if number not in EVENTS:
        raise Http404("There's no such event")
    return HttpResponse(format_html("<h1>{}</h1>", EVENTS[number]))
```

```project events/urls.py "The addresses of this app"
from django.urls import path

from . import views

app_name = "events"
urlpatterns = [
    path("", views.index, name="index"),
    path("<int:number>/", views.detail, name="detail"),
]
```

```project club/urls.py "The first list refers to it"
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("events/", include("events.urls")),
]
```

`include` hangs all the addresses of the app below `events/`. If someone asks for `/events/2/`, Django takes off `events/` here, and goes on with `2/` in `events/urls.py`.

Check it, and start the server:

```terminal project "Is all well?"
$ python manage.py check
System check identified no issues (0 silenced).
```

```still "Start it, and stop it with Ctrl+C"
python manage.py runserver
```

It may say in red that there are migrations that haven't been applied. That's about the database, and it can wait until the [[10.12|next lesson]]. Open `http://127.0.0.1:8000/events/`:

```image django-first-page.png "The first page of the club"
A browser page with the heading Our events, and a list of three links: Bread baking, Bicycle repair, and Choir & soup.
```

At `http://127.0.0.1:8000/`, you get an error page: "Page not found". It shows which addresses do exist. That page is only there while you're building, with `DEBUG = True` in the settings.

```download 10-11-django-your-first-project "The project at the end of this lesson"
Unpack it, and start it with `python manage.py runserver`.
```

## Examples

The code boxes on this page run the real Django, but without a server. So there's one file that takes care of the settings:

```given playground.py from django-playground "The settings for the code boxes. You don't have to read this."
```

In a program with `import playground`, the views and `urlpatterns` are in the same file, and a `Client` plays the part of the browser.

### A view and an address

```python "The smallest site"
from playground import Client
from django.http import HttpResponse
from django.urls import path

def home(request):
    return HttpResponse(f"Welcome! You asked for {request.path} with {request.method}.")

urlpatterns = [path("", home)]

reply = Client().get("/")
print(reply.status_code, reply.text)
print(Client().get("/tea/").status_code)
```
```output
200 Welcome! You asked for / with GET.
404
```

### Parts of the address, and names

```python "Links that are always right"
from playground import Client
from django.http import Http404, HttpResponse, JsonResponse
from django.urls import path, reverse

EVENTS = {1: "Bread baking", 2: "Bicycle repair"}

def detail(request, number):
    if number not in EVENTS:
        raise Http404("no such event")
    return HttpResponse(EVENTS[number])

def day(request, year, month):
    return JsonResponse({"year": year, "month": month})

urlpatterns = [
    path("events/<int:number>/", detail, name="detail"),
    path("events/<int:year>/<int:month>/", day, name="month"),
]

browser = Client()
print(reverse("detail", args=[2]), reverse("month", kwargs={"year": 2026, "month": 12}))
print(browser.get(reverse("detail", args=[2])).text)
print(browser.get("/events/2026/12/").json())
for address in ["/events/9/", "/events/two/", "/events/2"]:
    print(address, browser.get(address).status_code)
```
```output
/events/2/ /events/2026/12/
Bicycle repair
{'year': 2026, 'month': 12}
/events/9/ 404
/events/two/ 404
/events/2 301
```

`/events/9/` gives 404 because of `Http404`, and `/events/two/` because `two` isn't a number. With `/events/2`, the slash at the end is missing. Django sends the browser to the right address: 301 means "moved for good".

### What comes with the request

```python "Query, method and form"
from playground import Client
from django.http import HttpResponse, HttpResponseRedirect, QueryDict
from django.urls import path
from django.views.decorators.http import require_POST

names = []

def search(request):
    word = request.GET.get("q", "").strip()
    page = request.GET.get("page", "1")
    return HttpResponse(f"searching for {word!r}, page {page}")

@require_POST
def add(request):
    names.append(request.POST["name"])
    return HttpResponseRedirect("/search/")

urlpatterns = [path("search/", search), path("add/", add)]

browser = Client()
print(browser.get("/search/", {"q": " tea ", "page": 2}).text)
reply = browser.post("/add/", {"name": "Ana"})
print(reply.status_code, reply.headers["Location"], names)
print("with GET:", browser.get("/add/").status_code)
```
```output
searching for 'tea', page 2
302 /search/ ['Ana']
with GET: 405
```

`request.GET` holds what's behind the question mark, and `request.POST` the fields of a form. Both contain texts, never numbers. `@require_POST` refuses everything else with a 405.

### A realistic one: the same answer for people and programs

```python "HTML or JSON"
from playground import Client
from django.http import Http404, HttpResponse, JsonResponse
from django.urls import path
from django.utils.html import format_html

EVENTS = [
    {"id": 1, "title": "Bread baking", "places": 8},
    {"id": 2, "title": "Bikes & <tea>", "places": 0},
]

def find(number):
    for event in EVENTS:
        if event["id"] == number:
            return event
    raise Http404(f"no event {number}")

def page(request, number):
    event = find(number)
    full = "" if event["places"] else " (full)"
    return HttpResponse(format_html("<h1>{}{}</h1>", event["title"], full))

def api(request, number):
    return JsonResponse(find(number))

def api_all(request):
    free = "free" in request.GET
    return JsonResponse({"events": [e for e in EVENTS if e["places"] or not free]})

urlpatterns = [
    path("events/<int:number>/", page),
    path("api/events/", api_all),
    path("api/events/<int:number>/", api),
]

browser = Client()
print(browser.get("/events/2/").text)
print(browser.get("/api/events/2/").json())
print(browser.get("/api/events/?free").json())
print(browser.get("/api/events/3/").status_code)
```
```output
<h1>Bikes &amp; &lt;tea&gt; (full)</h1>
{'id': 2, 'title': 'Bikes & <tea>', 'places': 0}
{'events': [{'id': 1, 'title': 'Bread baking', 'places': 8}]}
404
```

`format_html` works like an f-string, but makes the values safe: `<tea>` becomes `&lt;tea&gt;`. Never put values into HTML with an f-string. In [[10.13|lesson 10.13]], templates do this work.

> **Try this:** add the address `api/next/`, which gives the first event that has places left.

## Common mistakes

### Forgetting to return the response

```python wrong "Nothing comes back"
from playground import Client
from django.http import HttpResponse
from django.urls import path

def home(request):
    HttpResponse("hello")

urlpatterns = [path("", home)]
print(Client().get("/").text)
```
```output
Traceback (most recent call last):
  File "main.py", line 9, in <module>
    print(Client().get("/").text)
          ~~~~~~~~~~~~^^^^^
  (lines inside Python's libraries left out)
ValueError: The view __main__.home didn't return an HttpResponse object. It returned None instead.
```

There's no `return`. The message says it quite clearly: it returned `None` instead.

### A slash too many

```still wrong "Never found"
path("/events/", include("events.urls"))
```

In `path`, there's no slash at the beginning. Django warns you about this when you run `python manage.py check`.

### Calling the view

`path("", views.index())` calls the function while the list is being made, and then there's no request yet. Write `views.index`, without brackets.

### The app isn't in the settings

Your views work without it. But Django doesn't find the models, templates and tests of the app. So add each new app to `INSTALLED_APPS` right away.

## Exercises

These run in the code box. The `Client` from the examples is used to check them.

::: exercise dj-hello "Greet, with a language"
Make the address `hello/<str:name>/`. It answers with `Hello Ana!`. With `?lang=es` behind it, it answers with `Hola Ana!`, and with `?lang=fr`, `Bonjour Ana!`. For an unknown language, it's `Hello`.

```starter
from playground import Client
from django.http import HttpResponse
from django.urls import path

def hello(request, name):
    return HttpResponse("Hello")

urlpatterns = [path("hello/", hello)]

print(Client().get("/hello/Ana/?lang=es").text)
```
hint: A dictionary with `"es": "Hola"` and `"fr": "Bonjour"`.
hint: `words.get(request.GET.get("lang"), "Hello")`
```solution
from playground import Client
from django.http import HttpResponse
from django.urls import path
from django.utils.html import format_html

WORDS = {"es": "Hola", "fr": "Bonjour"}

def hello(request, name):
    word = WORDS.get(request.GET.get("lang"), "Hello")
    return HttpResponse(format_html("{} {}!", word, name))

urlpatterns = [path("hello/<str:name>/", hello)]

print(Client().get("/hello/Ana/?lang=es").text)
```

```tests
_c = Client(raise_request_exception=False)
# Without a language
assert _c.get("/hello/Ana/").text == "Hello Ana!", f"/hello/Ana/ gives {_c.get('/hello/Ana/').text[:60]!r}."
# With a language
assert _c.get("/hello/Bo/?lang=es").text == "Hola Bo!" and _c.get("/hello/Bo/?lang=fr").text == "Bonjour Bo!"
# An unknown language
assert _c.get("/hello/Bo/?lang=xx").text == "Hello Bo!", "For an unknown language, use Hello."
# A name with HTML in it
assert "<b>" not in _c.get("/hello/<b>x/").text, "A name such as <b>x should be made safe. Use format_html."
```
```wrong
from playground import Client
from django.http import HttpResponse
from django.urls import path

WORDS = {"es": "Hola", "fr": "Bonjour"}

def hello(request, name):
    word = WORDS.get(request.GET.get("lang"), "Hello")
    return HttpResponse(f"{word} {name}!")

urlpatterns = [path("hello/<str:name>/", hello)]
```
:::

::: exercise dj-pages "Previous and next"
There are three pages with a text. `page/<int:number>/` shows the text, and below it links to the previous and the next page, made with `reverse`. The first page has no previous one, and the last page no next one. For another number, it's a 404. The page looks like this: `<p>two</p><a href="/page/1/">previous</a><a href="/page/3/">next</a>`

```starter
from playground import Client
from django.http import Http404, HttpResponse
from django.urls import path, reverse
from django.utils.html import format_html

PAGES = ["one", "two", "three"]

def page(request, number):
    return HttpResponse(PAGES[number])

urlpatterns = [path("page/<int:number>/", page, name="page")]

print(Client().get("/page/2/").text)
```
hint: Page 1 is `PAGES[0]`. Check first that `1 <= number <= len(PAGES)`.
hint: Build it up in parts: `html = format_html("<p>{}</p>", ...)`, and then `html += format_html('<a href="{}">previous</a>', reverse("page", args=[number - 1]))`.
```solution
from playground import Client
from django.http import Http404, HttpResponse
from django.urls import path, reverse
from django.utils.html import format_html

PAGES = ["one", "two", "three"]

def page(request, number):
    if not 1 <= number <= len(PAGES):
        raise Http404("no such page")
    html = format_html("<p>{}</p>", PAGES[number - 1])
    if number > 1:
        html += format_html('<a href="{}">previous</a>', reverse("page", args=[number - 1]))
    if number < len(PAGES):
        html += format_html('<a href="{}">next</a>', reverse("page", args=[number + 1]))
    return HttpResponse(html)

urlpatterns = [path("page/<int:number>/", page, name="page")]

print(Client().get("/page/2/").text)
```

```tests
_c = Client(raise_request_exception=False)
# In the middle
assert _c.get("/page/2/").text == '<p>two</p><a href="/page/1/">previous</a><a href="/page/3/">next</a>', f"Page 2 is {_c.get('/page/2/').text[:120]!r}."
# The first and the last
assert _c.get("/page/1/").text == '<p>one</p><a href="/page/2/">next</a>'
assert _c.get("/page/3/").text == '<p>three</p><a href="/page/2/">previous</a>'
# Pages that aren't there
assert [_c.get(f"/page/{_n}/").status_code for _n in (0, 4)] == [404, 404], f"Pages 0 and 4 should give a 404, not {[_c.get(f'/page/{_n}/').status_code for _n in (0, 4)]}."
```
```wrong
from playground import Client
from django.http import Http404, HttpResponse
from django.urls import path, reverse
from django.utils.html import format_html

PAGES = ["one", "two", "three"]

def page(request, number):
    try:
        html = format_html("<p>{}</p>", PAGES[number - 1])
    except IndexError:
        raise Http404("no such page")
    if number > 1:
        html += format_html('<a href="{}">previous</a>', reverse("page", args=[number - 1]))
    if number < len(PAGES):
        html += format_html('<a href="{}">next</a>', reverse("page", args=[number + 1]))
    return HttpResponse(html)

urlpatterns = [path("page/<int:number>/", page, name="page")]
```
:::

::: exercise dj-counter "A counter with POST"
`counter/` shows the number with GET, for example `3`. With POST, it adds the value of the field `by` (1 if it's missing), and sends the browser back to `counter/` with a redirect. If `by` isn't a whole number, the answer has status 400, and nothing changes.

```starter
from playground import Client
from django.http import HttpResponse, HttpResponseBadRequest, HttpResponseRedirect
from django.urls import path

state = {"count": 0}

def counter(request):
    return HttpResponse(state["count"])

urlpatterns = [path("counter/", counter)]

browser = Client()
browser.post("/counter/", {"by": 3})
print(browser.get("/counter/").text)
```
hint: `if request.method == "POST":`
hint: `int(request.POST.get("by", 1))` gives a `ValueError` for `"many"`.
```solution
from playground import Client
from django.http import HttpResponse, HttpResponseBadRequest, HttpResponseRedirect
from django.urls import path

state = {"count": 0}

def counter(request):
    if request.method == "POST":
        try:
            state["count"] += int(request.POST.get("by", 1))
        except ValueError:
            return HttpResponseBadRequest("by must be a whole number")
        return HttpResponseRedirect(request.path)
    return HttpResponse(state["count"])

urlpatterns = [path("counter/", counter)]

browser = Client()
browser.post("/counter/", {"by": 3})
print(browser.get("/counter/").text)
```

```tests
state["count"] = 0
_c = Client(raise_request_exception=False)
# Adding
_r = _c.post("/counter/", {"by": 3})
assert _c.get("/counter/").text == "3", f"After adding 3, the page says {_c.get('/counter/').text!r}."
_c.post("/counter/")
assert _c.get("/counter/").text == "4", "Without the field, it should add 1."
# With a redirect
assert _r.status_code in (302, 303) and _r.headers["Location"].endswith("/counter/"), f"After POST I got status {_r.status_code}, not a redirect."
# Not a number
assert _c.post("/counter/", {"by": "many"}).status_code == 400 and state["count"] == 4, "'many' should give a 400."
# Looking doesn't change anything
_c.get("/counter/", {"by": 5})
assert _c.get("/counter/").text == "4", "GET may never change the counter."
```
```wrong
from playground import Client
from django.http import HttpResponse, HttpResponseBadRequest, HttpResponseRedirect
from django.urls import path

state = {"count": 0}

def counter(request):
    if request.method == "POST":
        try:
            state["count"] += int(request.POST.get("by", 1))
        except ValueError:
            return HttpResponseBadRequest("by must be a whole number")
    return HttpResponse(state["count"])

urlpatterns = [path("counter/", counter)]
```
:::

## Quiz

```quiz
? What's the difference between a project and an app?
- An app is for phones :: Not here.
+ The project is the whole site, and an app is a part with one subject :: A project can have many apps.
- There's no difference :: `startproject` and `startapp` make quite different things.

? What does `include("events.urls")` do in the first list of addresses?
- It copies the views into the project :: Nothing is copied.
+ It hands over the rest of the address to the list of that app :: So each app takes care of its own addresses.
- It installs the app :: That happens in `INSTALLED_APPS`.

? Why do you write `reverse("events:detail", args=[7])`, and not `"/events/7/"`?
- It's faster :: It's a bit slower.
+ If you change the address in `urls.py`, all your links go along :: The name stays the same.
- Django doesn't accept a text as an address :: It does.
```
