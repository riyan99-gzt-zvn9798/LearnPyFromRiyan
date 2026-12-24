---
id: 10.14
title: Django: users and tests
summary: Accounts, permissions, and tests that show who can do what.
continues: 10-13-django-templates-and-forms
before: templates and forms (lesson 10.13), users and security (lesson 10.5), and testing (lesson 7.9)
related: 7.9, 7.10, 10.5, 10.13, 10.15
source: DJ012 | Django Official Documentation | Django Software Foundation | Writing your first Django app, part 5 | https://docs.djangoproject.com/en/6.1/intro/tutorial05/
source: DJ018 | Django Web Framework (Python) | MDN contributors | Django Tutorial Part 8: User authentication and permissions | https://developer.mozilla.org/en-US/docs/Learn_web_development/Extensions/Server-side/Django/Authentication
---

## What it is and when to use it

In [[10.5|lesson 10.5]], you built signing in by hand, to see how it works. In Django, it's all there: users, passwords as hashes, signing in and out, a new password by email, groups and permissions. You use it as soon as people have to be able to do different things.

With that comes the question that matters most: does everyone see only what they may see? You can't keep checking that by hand. So in the second half of this lesson, you write **tests**: small programs that visit your site as Ana, as Bo, and as a stranger.

## The syntax

### In a view

```syntax
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin

@login_required
def my_page(request):
    name = request.user.username

class EventUpdate(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Event
    fields = ["title", "day"]

    def test_func(self):
        return self.get_object().organiser == self.request.user
---
@login_required :: Not signed in? Then go to the sign-in page first, and come back afterwards.
request.user :: Who is it? For a stranger, `request.user.is_authenticated` is `False`.
LoginRequiredMixin, UserPassesTestMixin, UpdateView :: The same for a class. These go in front of the view.
def test_func(self): :: Your own rule. If it gives `False`, the answer is a 403.
```

### In a template

`{% if user.is_authenticated %}`, `{{ user.username }}`, and `{% if perms.events.add_event %}`. For each model, Django makes four permissions: to add, change, delete and view. You give them to people or to groups in the admin.

### A test

```syntax
from django.test import TestCase

class EventTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.ana = User.objects.create_user("ana", password="tea4two-example")

    def test_strangers_go_to_the_sign_in_page(self):
        reply = self.client.get("/events/new/")
        self.assertEqual(reply.status_code, 302)

    def test_ana_can_add(self):
        self.client.force_login(self.ana)
        self.assertContains(self.client.get("/events/new/"), "Save")
---
class EventTests(TestCase): :: Each test begins with an empty database of its own, and nothing is left behind.
def setUpTestData(cls): :: Data that all the tests in this class need.
create_user("ana", password="tea4two-example") :: Makes a user, and stores the password as a hash. Never use `create` for this.
self.client.get("/events/new/") :: A pretended browser, new for each test.
self.client.force_login(self.ana) :: Signs in without a password. That's quicker.
self.assertContains( :: Status 200, and this text is on the page.
```

## Go on with the project

```download 10-13-django-templates-and-forms "Download the project as it was after lesson 10.13"
You need it only if you don't have your own.
```

Members of the club may announce events themselves. The one who did that is the organiser, and only they may change it.

```project events/models.py below `about = models.TextField` "A new field"
    organiser = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="events")
```

```project events/models.py instead of `from django.db import models` "And at the top"
from django.conf import settings
from django.db import models
```

There are events already, and they don't have an organiser. That's why it may be empty (`null=True`). If someone's account is deleted, their events stay (`SET_NULL`).

```terminal project "Change the table"
$ python manage.py makemigrations
Migrations for 'events':
  events/migrations/0002_event_organiser.py
    + Add field organiser to event
$ python manage.py migrate
...
```

The three events are still there. Now add the views:

```project events/views.py "Two new views, and the old ones"
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.generic import CreateView, ListView, UpdateView

from .forms import SignupForm
from .models import Event


class EventList(ListView):
    model = Event


def detail(request, number):
    event = get_object_or_404(Event, pk=number)
    form = SignupForm(request.POST or None, event=event)
    if request.method == "POST" and form.is_valid():
        signup = form.save()
        messages.success(request, f"See you at {event}, {signup.name}!")
        return redirect("events:detail", number=event.pk)
    return render(request, "events/event_detail.html", {"event": event, "form": form})


class EventForm:
    """What the two pages with a form have in common."""

    model = Event
    fields = ["title", "day", "places", "about"]

    def get_success_url(self):
        return reverse("events:detail", args=[self.object.pk])


class EventCreate(LoginRequiredMixin, EventForm, CreateView):
    def form_valid(self, form):
        form.instance.organiser = self.request.user
        return super().form_valid(form)


class EventUpdate(LoginRequiredMixin, UserPassesTestMixin, EventForm, UpdateView):
    def test_func(self):
        return self.get_object().organiser == self.request.user or self.request.user.is_staff
```

```project events/urls.py below `views.detail, name="detail"` "Two more addresses"
    path("new/", views.EventCreate.as_view(), name="new"),
    path("<int:pk>/edit/", views.EventUpdate.as_view(), name="edit"),
```

```project events/templates/events/event_form.html "The page for both"
{% extends "events/base.html" %}
{% block content %}
<h1>{% if object %}Change {{ object.title }}{% else %}A new event{% endif %}</h1>
<form method="post">
  {% csrf_token %}
  {{ form.as_p }}
  <button>Save</button>
</form>
{% endblock %}
```

Django has the views for signing in and out. You only add the addresses, one template, and where to go afterwards:

```project club/urls.py below `include("events.urls")` "Sign in and out"
    path("accounts/", include("django.contrib.auth.urls")),
```

```project club/settings.py below `STATIC_URL = ` "Where to go afterwards"
LOGIN_REDIRECT_URL = 'events:index'
LOGOUT_REDIRECT_URL = 'events:index'
```

```project events/templates/registration/login.html "The sign-in page"
{% extends "events/base.html" %}
{% block content %}
<h1>Sign in</h1>
<form method="post">
  {% csrf_token %}
  {{ form.as_p }}
  <input type="hidden" name="next" value="{{ next }}">
  <button>Sign in</button>
</form>
{% endblock %}
```

```project events/templates/events/base.html instead of `<header>` "Links at the top"
  <header>
    <a href="{% url 'events:index' %}">Our club</a>
    {% if user.is_authenticated %}
    <a href="{% url 'events:new' %}">New event</a>
    <form method="post" action="{% url 'logout' %}">{% csrf_token %}<button>Sign out {{ user.username }}</button></form>
    {% else %}
    <a href="{% url 'login' %}">Sign in</a>
    {% endif %}
  </header>
```

Signing out is a form with POST, and not a link. Otherwise a picture on another website, with that address, could sign you out.

### Test it

```project events/tests.py "Who may do what?"
from datetime import date

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Event


class ClubTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.ana, cls.bo = (User.objects.create_user(name, password="tea4two-example") for name in ["ana", "bo"])
        cls.choir = Event.objects.create(title="Choir", day=date(2027, 4, 2), places=1, organiser=cls.ana)
        cls.page = reverse("events:detail", args=[cls.choir.pk])


class SignupTests(ClubTest):
    def sign_up(self, email):
        return self.client.post(self.page, {"name": "Cleo", "email": email})

    def test_sign_up(self):
        self.assertRedirects(self.sign_up("cleo@example.com"), self.page)
        self.assertEqual(self.choir.places_left(), 0)

    def test_twice(self):
        self.sign_up("cleo@example.com")
        self.assertContains(self.sign_up("CLEO@example.com"), "already on the list")

    def test_full(self):
        self.sign_up("cleo@example.com")
        self.assertContains(self.sign_up("dan@example.com"), "this event is full")
        self.assertEqual(self.choir.signups.count(), 1)


class OrganiserTests(ClubTest):
    def setUp(self):
        self.edit = reverse("events:edit", args=[self.choir.pk])
        self.data = {"title": "Big choir", "day": "2027-04-09", "places": 30}

    def test_strangers_have_to_sign_in(self):
        for address in [self.edit, reverse("events:new")]:
            with self.subTest(address):
                self.assertRedirects(self.client.get(address), f"{reverse('login')}?next={address}")

    def test_only_the_organiser_may_change_it(self):
        self.client.force_login(self.bo)
        self.assertEqual(self.client.post(self.edit, self.data).status_code, 403)
        self.client.force_login(self.ana)
        self.client.post(self.edit, self.data)
        self.choir.refresh_from_db()
        self.assertEqual(self.choir.title, "Big choir")

    def test_whoever_adds_it_is_the_organiser(self):
        self.client.force_login(self.bo)
        self.client.post(reverse("events:new"), self.data | {"organiser": self.ana.pk})
        self.assertEqual(Event.objects.get(title="Big choir").organiser, self.bo)

    def test_sign_in_with_a_password(self):
        self.client.post(reverse("login"), {"username": "ana", "password": "tea4two-example"})
        self.assertContains(self.client.get(reverse("events:index")), "Sign out ana")
```

```terminal project "Run the tests"
$ python manage.py test
Found 7 test(s).
Creating test database for alias 'default'...
System check identified no issues (0 silenced).
.......
----------------------------------------------------------------------
Ran 7 tests in 1.005s

OK
Destroying test database for alias 'default'...
```

`refresh_from_db` gets the event from the database once more. The object in your test doesn't know that the view changed it. And look at the last-but-one test: Bo tries to pass off his event as Ana's, and it doesn't work.

If you'd rather use pytest ([[7.9|lesson 7.9]]), install `pytest-django`.

```download 10-14-django-users-and-tests "The finished project"
Unpack it, and run `python manage.py test`, or `python manage.py createsuperuser` and `python manage.py runserver`.
```

## Examples

```given playground.py from django-playground "The settings for the code boxes. You don't have to read this."
```

### Users and passwords

```python "Make a user, and check a password"
from playground import make_tables
from django.contrib.auth import authenticate
from django.contrib.auth.models import User

make_tables()
ana = User.objects.create_user("ana", "ana@example.com", "tea4two-example")
print("readable?", "tea4two" in ana.password)
print(ana.check_password("tea4two-example"), ana.check_password("cake"))
print(authenticate(username="ana", password="tea4two-example"), authenticate(username="ana", password="cake"))

ana.set_password("a new one 123")
ana.save()
print(authenticate(username="ana", password="tea4two-example"))
```
```output
readable? False
True False
ana None
None
```

`authenticate` gives the user, or `None`. Never set `ana.password = ...` yourself: then the password itself would be in the database, and nobody could sign in.

### Pages for people who are signed in

```python "login_required"
from playground import Client, make_tables
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import HttpResponse
from django.urls import path

@login_required
def diary(request):
    return HttpResponse(f"the diary of {request.user.username}")

def hello(request):
    return HttpResponse(f"hello {request.user.username or 'stranger'}")

urlpatterns = [path("diary/", diary), path("", hello)]
make_tables()
User.objects.create_user("ana", password="tea4two-example")

browser = Client()
print(browser.get("/").text)
print(browser.get("/diary/").headers["Location"])
print(browser.login(username="ana", password="tea4two-example"))
print(browser.get("/").text, "-", browser.get("/diary/").text)
browser.logout()
print(browser.get("/diary/").status_code)
```
```output
hello stranger
/login/?next=/diary/
True
hello ana - the diary of ana
302
```

In the address of the sign-in page, `next` says where to go afterwards.

### Permissions and groups

```python "What may the editors do?"
from playground import Client, make_tables
from django.contrib.auth.decorators import permission_required
from django.contrib.auth.models import Group, Permission, User
from django.contrib.contenttypes.models import ContentType
from django.db import models
from django.http import HttpResponse
from django.urls import path

class Article(models.Model):
    title = models.CharField(max_length=50)

make_tables(Article)
kind = ContentType.objects.get_for_model(Article)
may_add = Permission.objects.create(codename="add_article", name="Can add article", content_type=kind)

editors = Group.objects.create(name="editors")
editors.permissions.add(may_add)
ana, bo = User.objects.create_user("ana"), User.objects.create_user("bo")
ana.groups.add(editors)

@permission_required("club.add_article", raise_exception=True)
def write(request):
    return HttpResponse("go ahead")

urlpatterns = [path("write/", write)]
for user in [ana, bo]:
    browser = Client()
    browser.force_login(user)
    print(user, user.has_perm("club.add_article"), browser.get("/write/").status_code)
```
```output
ana True 200
bo False 403
```

(In a real project, `migrate` makes the four permissions for each model.) Give permissions to groups, and put people in groups. If someone gets another job, you only change their group.

### A realistic one: only your own things

```python "Search in what belongs to you"
from playground import Client, make_tables, templates
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.models import User
from django.db import models
from django.urls import path, reverse_lazy
from django.views.generic import DeleteView, DetailView, ListView

class Note(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.CharField(max_length=100)

class OwnNotes(LoginRequiredMixin):
    """For all pages about notes: only those of the user."""

    model = Note
    template_name = "note.html"

    def get_queryset(self):
        return super().get_queryset().filter(owner=self.request.user)

class NoteList(OwnNotes, ListView):
    template_name = "notes.html"

class NoteDetail(OwnNotes, DetailView):
    pass

class NoteDelete(OwnNotes, DeleteView):
    success_url = reverse_lazy("notes")

urlpatterns = [
    path("notes/", NoteList.as_view(), name="notes"),
    path("notes/<int:pk>/", NoteDetail.as_view()),
    path("notes/<int:pk>/delete/", NoteDelete.as_view()),
]
templates["notes.html"] = "{% for note in note_list %}{{ note.text }}; {% endfor %}"
templates["note.html"] = "{{ note.text }}"

make_tables(Note)
ana, bo = User.objects.create_user("ana"), User.objects.create_user("bo")
call, cake = Note.objects.create(owner=ana, text="call Bo"), Note.objects.create(owner=bo, text="cake for Ana")

browser = Client()
browser.force_login(ana)
print(browser.get("/notes/").text)
print(browser.get(f"/notes/{call.pk}/").text)
print(browser.get(f"/notes/{cake.pk}/").status_code, browser.post(f"/notes/{cake.pk}/delete/").status_code)
print(browser.post(f"/notes/{call.pk}/delete/").status_code, Note.objects.count())
```
```output
call Bo; 
call Bo
404 404
302 1
```

This is the safest way: each page only searches in the notes of this user. Someone else's note simply isn't found, so it's a 404. The rule is in one place, and a new page gets it for free.

> **Try this:** add a page to change a note, and check that Ana can't change Bo's.

## Common mistakes

### Hiding only the button

An `{% if %}` in the template hides the link, but not the page. Whoever types the address gets in anyway. Put the check in the view, and test it.

### Making a user with `create`

```python wrong "Nobody can sign in"
from playground import make_tables
from django.contrib.auth import authenticate
from django.contrib.auth.models import User

make_tables()
User.objects.create(username="ana", password="tea4two-example")
print(authenticate(username="ana", password="tea4two-example"))
print(User.objects.get().password)
```
```output
None
tea4two-example
```

Now the password can be read in the database, and signing in doesn't work. Use `create_user`.

### The mixins in the wrong order

`class EventUpdate(UpdateView, LoginRequiredMixin)` doesn't check anything: Python begins with `UpdateView`, which answers right away. The checks come first, from left to right ([[5.6|lesson 5.6]]).

### Your own user model, too late

If you want people to sign in with their email address, or want more fields for a user, make your own user model **before** the first `migrate`. Changing it later is a lot of work. The documentation of Django describes how, under "Customizing authentication".

## Exercises

::: exercise dj-members "For members, and for staff"
Make two pages. `/members/` is only for people who are signed in, and shows `welcome ana`. `/office/` is only for people with `is_staff`. Someone who's signed in but isn't staff gets a 403, and a stranger is sent to the sign-in page on both pages.

```starter
from playground import Client, make_tables
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse
from django.urls import path

def members(request):
    return HttpResponse("welcome " + request.user.username)

def office(request):
    return HttpResponse("the office")

urlpatterns = [path("members/", members), path("office/", office)]
make_tables()
```
hint: `@login_required` above both.
hint: In `office`: `raise PermissionDenied` if `request.user.is_staff` is `False`.
```solution
from playground import Client, make_tables
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse
from django.urls import path

@login_required
def members(request):
    return HttpResponse("welcome " + request.user.username)

@login_required
def office(request):
    if not request.user.is_staff:
        raise PermissionDenied
    return HttpResponse("the office")

urlpatterns = [path("members/", members), path("office/", office)]
make_tables()
```

```tests
User.objects.all().delete()
def _get(path, **who):
    _c = Client(raise_request_exception=False)
    if who:
        _c.force_login(User.objects.get_or_create(**who)[0])
    return _c.get(path)
# Strangers
for _p in ("/members/", "/office/"):
    _r = _get(_p)
    assert _r.status_code == 302 and "/login/" in _r.headers["Location"], f"A stranger on {_p} gets status {_r.status_code}."
# A member
assert _get("/members/", username="ana").text == "welcome ana"
assert _get("/office/", username="ana").status_code == 403, f"Ana in the office gets {_get('/office/', username='ana').status_code}."
# Staff
assert _get("/office/", username="cleo", is_staff=True).text == "the office"
```
```wrong
from playground import Client, make_tables
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse
from django.urls import path

@login_required
def members(request):
    return HttpResponse("welcome " + request.user.username)

def office(request):
    if not request.user.is_staff:
        raise PermissionDenied
    return HttpResponse("the office")

urlpatterns = [path("members/", members), path("office/", office)]
make_tables()
```
:::

::: exercise dj-own-orders "Whose order is it?"
`order` shows an order, and `cancel` cancels it. There's a leak: everyone can see and cancel everything. Repair both, so that people can only reach their own orders. For someone else's order, the answer is a 404. And `cancel` may only work with POST.

```starter
from playground import Client, make_tables
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db import models
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.urls import path
from django.views.decorators.http import require_POST

class Order(models.Model):
    customer = models.ForeignKey(User, on_delete=models.CASCADE, related_name="orders")
    product = models.CharField(max_length=30)
    cancelled = models.BooleanField(default=False)

@login_required
def order(request, number):
    found = get_object_or_404(Order, pk=number)
    return HttpResponse(found.product)

@login_required
def cancel(request, number):
    found = get_object_or_404(Order, pk=number)
    found.cancelled = True
    found.save()
    return HttpResponse("cancelled")

urlpatterns = [path("orders/<int:number>/", order), path("orders/<int:number>/cancel/", cancel)]
make_tables(Order)
```
hint: `get_object_or_404` takes more conditions: `get_object_or_404(Order, pk=number, customer=request.user)`.
hint: Two decorators go below each other.
```solution
from playground import Client, make_tables
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db import models
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.urls import path
from django.views.decorators.http import require_POST

class Order(models.Model):
    customer = models.ForeignKey(User, on_delete=models.CASCADE, related_name="orders")
    product = models.CharField(max_length=30)
    cancelled = models.BooleanField(default=False)

@login_required
def order(request, number):
    found = get_object_or_404(Order, pk=number, customer=request.user)
    return HttpResponse(found.product)

@require_POST
@login_required
def cancel(request, number):
    found = get_object_or_404(Order, pk=number, customer=request.user)
    found.cancelled = True
    found.save()
    return HttpResponse("cancelled")

urlpatterns = [path("orders/<int:number>/", order), path("orders/<int:number>/cancel/", cancel)]
make_tables(Order)
```

```tests
User.objects.all().delete()
_ana, _bo = User.objects.create_user("ana"), User.objects.create_user("bo")
_o = Order.objects.create(customer=_ana, product="tea")
_a, _b = Client(raise_request_exception=False), Client(raise_request_exception=False)
_a.force_login(_ana); _b.force_login(_bo)
_url = f"/orders/{_o.pk}/"
_gone = lambda: Order.objects.get(pk=_o.pk).cancelled
# Your own order
assert _a.get(_url).text == "tea", "Ana should still see her own order."
# Someone else's
assert _b.get(_url).status_code == 404, f"Bo gets status {_b.get(_url).status_code} for Ana's order."
assert _b.post(_url + "cancel/").status_code == 404 and not _gone(), "Bo can still cancel Ana's order."
# Only with POST
assert _a.get(_url + "cancel/").status_code == 405 and not _gone(), "With GET, nothing may be cancelled."
assert _a.post(_url + "cancel/").status_code == 200 and _gone(), "With POST, Ana should be able to cancel."
# Strangers
assert Client().get(_url).status_code == 302
```
```wrong
from playground import Client, make_tables
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db import models
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.urls import path
from django.views.decorators.http import require_POST

class Order(models.Model):
    customer = models.ForeignKey(User, on_delete=models.CASCADE, related_name="orders")
    product = models.CharField(max_length=30)
    cancelled = models.BooleanField(default=False)

@login_required
def order(request, number):
    found = get_object_or_404(Order, pk=number, customer=request.user)
    return HttpResponse(found.product)

@require_POST
@login_required
def cancel(request, number):
    found = get_object_or_404(Order, pk=number)
    found.cancelled = True
    found.save()
    return HttpResponse("cancelled")

urlpatterns = [path("orders/<int:number>/", order), path("orders/<int:number>/cancel/", cancel)]
make_tables(Order)
```
:::

::: exercise dj-test-vote "Write the test"
There's a page on which people can vote for a tea, once each. Write `check_votes(client, tea, user)`. It uses the client to check these rules, with `assert`: a stranger can't vote (302, and the count stays the same), a signed-in user can (the count goes up by one), and a second vote by the same user doesn't count. The checks here try your function on a good app and on some broken ones.

```starter
from playground import Client, make_tables
from django.contrib.auth.models import User
from django.db import models
from django.http import HttpResponse, HttpResponseRedirect
from django.urls import path

RULES = {"sign in": True, "once": True, "count": True}     # the checks turn these off, one by one

class Tea(models.Model):
    name = models.CharField(max_length=30)
    votes = models.IntegerField(default=0)

voted = set()

def vote(request, number):
    user = request.user
    if RULES["sign in"] and not user.is_authenticated:
        return HttpResponseRedirect("/login/")
    if RULES["count"] and not (RULES["once"] and (user.pk, number) in voted):
        Tea.objects.filter(pk=number).update(votes=models.F("votes") + 1)
    voted.add((user.pk, number))
    return HttpResponse("thanks")

urlpatterns = [path("vote/<int:number>/", vote)]
make_tables(Tea)

def check_votes(client, tea, user):
    reply = client.post(f"/vote/{tea.pk}/")
    assert reply.status_code == 302

check_votes(Client(), Tea.objects.create(name="mint"), User.objects.create_user("ana"))
```
hint: `client.force_login(user)` signs in.
hint: `tea.refresh_from_db()` before you look at `tea.votes`.
```solution
from playground import Client, make_tables
from django.contrib.auth.models import User
from django.db import models
from django.http import HttpResponse, HttpResponseRedirect
from django.urls import path

RULES = {"sign in": True, "once": True, "count": True}     # the checks turn these off, one by one

class Tea(models.Model):
    name = models.CharField(max_length=30)
    votes = models.IntegerField(default=0)

voted = set()

def vote(request, number):
    user = request.user
    if RULES["sign in"] and not user.is_authenticated:
        return HttpResponseRedirect("/login/")
    if RULES["count"] and not (RULES["once"] and (user.pk, number) in voted):
        Tea.objects.filter(pk=number).update(votes=models.F("votes") + 1)
    voted.add((user.pk, number))
    return HttpResponse("thanks")

urlpatterns = [path("vote/<int:number>/", vote)]
make_tables(Tea)

def check_votes(client, tea, user):
    address = f"/vote/{tea.pk}/"
    before = tea.votes
    assert client.post(address).status_code == 302
    tea.refresh_from_db()
    assert tea.votes == before
    client.force_login(user)
    client.post(address)
    tea.refresh_from_db()
    assert tea.votes == before + 1
    client.post(address)
    tea.refresh_from_db()
    assert tea.votes == before + 1

check_votes(Client(), Tea.objects.create(name="mint"), User.objects.create_user("ana"))
```

```tests
_n = iter(range(100))
def _passes(**rules):
    RULES.update({"sign in": True, "once": True, "count": True} | {k.replace("_", " "): v for k, v in rules.items()})
    voted.clear()
    try:
        check_votes(Client(), Tea.objects.create(name="x", votes=3), User.objects.create_user(f"user{next(_n)}"))
        return True
    except AssertionError:
        return False
    finally:
        RULES.update({"sign in": True, "once": True, "count": True})
# It passes for the good app
assert _passes(), "Your function says that the good app is wrong. Do you use refresh_from_db?"
# It notices the broken ones
assert not _passes(sign_in=False), "It doesn't notice when strangers can vote."
assert not _passes(count=False), "It doesn't notice when votes aren't counted."
assert not _passes(once=False), "It doesn't notice when someone can vote twice."
```
```wrong
from playground import Client, make_tables
from django.contrib.auth.models import User
from django.db import models
from django.http import HttpResponse, HttpResponseRedirect
from django.urls import path

RULES = {"sign in": True, "once": True, "count": True}     # the checks turn these off, one by one

class Tea(models.Model):
    name = models.CharField(max_length=30)
    votes = models.IntegerField(default=0)

voted = set()

def vote(request, number):
    user = request.user
    if RULES["sign in"] and not user.is_authenticated:
        return HttpResponseRedirect("/login/")
    if RULES["count"] and not (RULES["once"] and (user.pk, number) in voted):
        Tea.objects.filter(pk=number).update(votes=models.F("votes") + 1)
    voted.add((user.pk, number))
    return HttpResponse("thanks")

urlpatterns = [path("vote/<int:number>/", vote)]
make_tables(Tea)

def check_votes(client, tea, user):
    address = f"/vote/{tea.pk}/"
    assert client.post(address).status_code == 302
    client.force_login(user)
    assert client.post(address).status_code == 200
    assert client.post(address).status_code == 200
```
:::

## Quiz

```quiz
? How do you make a user with a password?
- `User.objects.create(username="ana", password="...")` :: Then the password is stored as you typed it, and signing in doesn't work.
+ `User.objects.create_user("ana", password="...")` :: This one makes a hash of it.
- `User("ana", "...")` :: That isn't saved, and has no hash.

? Ana may only see her own notes. What's the safest way?
- Hide the links to the other notes :: The addresses still work.
+ Let the page search only in `filter(owner=request.user)` :: Then someone else's note can't be found at all.
- Use very large numbers for the notes :: That makes guessing harder, but it's no protection.

? What does Django do with the database during `python manage.py test`?
- It uses your own database :: Fortunately not.
+ It makes a new one, and throws it away afterwards :: And it undoes the changes of each test.
- It uses no database :: `TestCase` has a real one.
```
