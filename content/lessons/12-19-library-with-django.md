---
id: 12.19
title: Library catalogue with Django
summary: Search for books, borrow them, bring them back, and find out what's overdue.
before: Django (lessons 10.11 to 10.14)
related: 7.2, 7.13, 10.12, 10.13, 10.14, 10.15, 12.9
source: DJ018 | Django Web Framework (Python) | MDN contributors | Django Tutorial Part 8: User authentication and permissions, and Part 9: Working with forms | https://developer.mozilla.org/en-US/docs/Learn_web_development/Extensions/Server-side/Django/Authentication
source: DJ012 | Django Official Documentation | Django Software Foundation | Writing your first Django app, parts 2 to 5 | https://docs.djangoproject.com/en/6.1/intro/tutorial02/
source: GE010 | Architecture Patterns with Python | Harry J.W. Percival and Bob Gregory | Our First Use Case: Flask API and Service Layer | https://www.cosmicpython.com/book/chapter_04_service_layer.html
---

## What you'll make

```image library-django.png "The catalogue, as a member sees it"
A web page called The street library with a search box. Below it is a list with four books. For each one, it says how many copies are free. One of them is out. At the top there are links to My books and Sign out.
```

A real small library: a street, a school, an office. Everyone can search. Members borrow books and see what they have at home. The librarian works in the admin, and gets a list every morning of what should have been back.

What makes this project different from the club site of module 10: there are **rules**.

- A member has at most 3 books at home.
- Nobody has the same book twice.
- You can only borrow what's there.
- A book is yours for 21 days. After that, it costs 20 cents a day, up to 5 euros.

Rules like these are the heart of nearly every program at work. The most important question is where to put them. Not in a page, because then the admin doesn't know them. We put them in a file of their own, `library.py`, and all pages go through it.

## Step by step

The code boxes have a database in memory, as in [[10.12|lesson 10.12]].

```given playground.py from django-playground "The settings for the code boxes. You don't have to read this."
```

### Step 1: how many are left?

A library has three copies of a popular book. How many of them are on the shelf? That's the number of copies, minus the loans that aren't back yet. You could count them for each book, but with a hundred books on a page that's a hundred queries. The database can do it in one go.

::: exercise lib-free "Count what's on the shelf"
Write `with_free()`, which returns a queryset with all books, sorted by title. Each book has an extra attribute `free`: the copies minus the loans without a `returned` date. Do it with `annotate`.

```starter
from playground import make_tables
from django.db import models
from django.db.models import Count, F, Q

class Book(models.Model):
    title = models.CharField(max_length=100)
    copies = models.PositiveSmallIntegerField(default=1)

class Loan(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="loans")
    returned = models.DateField(null=True, blank=True)

make_tables(Book, Loan)

def with_free():
    return Book.objects.all()
```
hint: `Count("loans", filter=Q(loans__returned=None))` counts only the loans that aren't back yet.
hint: `F("copies") - Count(...)` calculates in the database.
```solution
from playground import make_tables
from django.db import models
from django.db.models import Count, F, Q

class Book(models.Model):
    title = models.CharField(max_length=100)
    copies = models.PositiveSmallIntegerField(default=1)

class Loan(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="loans")
    returned = models.DateField(null=True, blank=True)

make_tables(Book, Loan)

def with_free():
    return Book.objects.annotate(free=F("copies") - Count("loans", filter=Q(loans__returned=None))).order_by("title")
```

```tests
from datetime import date as _date
from django.db import connection as _connection
_rain, _snow, _air, _fog = (Book.objects.create(title=_t, copies=_c) for _t, _c in [("Rain", 3), ("Snow", 1), ("Air", 2), ("Fog", 1)])
Loan.objects.create(book=_fog, returned=_date(2027, 1, 6))
Loan.objects.create(book=_rain); Loan.objects.create(book=_rain, returned=_date(2027, 1, 5)); Loan.objects.create(book=_snow)
# What's on the shelf
_r = {_b.title: getattr(_b, "free", "no attribute free") for _b in with_free()}
assert _r["Rain"] == 2, f"There are 3 copies of Rain. One is out, and one is back already. So 2 are free, and I got {_r['Rain']}."
assert _r["Snow"] == 0 and _r["Air"] == 2, f"Snow should have 0 free, and Air 2, without any loans. I got {_r}."
assert _r.get("Fog") == 1, f"Fog was borrowed once, and is back. So it should be in the list, with 1 free. I got {_r}."
# The order
assert [_b.title for _b in with_free()] == ["Air", "Fog", "Rain", "Snow"]
# In one query, and you can go on with it
_before = len(_connection.queries)
[_b.free for _b in with_free()]
assert len(_connection.queries) - _before == 1, f"It took {len(_connection.queries) - _before} queries. One is enough."
assert [_b.title for _b in with_free().filter(free__gt=0)] == ["Air", "Fog", "Rain"], "The result should be a queryset that you can filter."
```
```wrong
from playground import make_tables
from django.db import models
from django.db.models import Count, F, Q

class Book(models.Model):
    title = models.CharField(max_length=100)
    copies = models.PositiveSmallIntegerField(default=1)

class Loan(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="loans")
    returned = models.DateField(null=True, blank=True)

make_tables(Book, Loan)

def with_free():
    return Book.objects.filter(loans__returned=None).annotate(free=F("copies") - Count("loans")).order_by("title")
```
:::

### Step 2: may this person borrow it?

::: exercise lib-lend "The rules in one place"
Write `lend(book, member, today)`. If it's allowed, it makes a `Loan` with `due` 21 days later, and returns it. If not, it raises a `NotAllowed` with one of these texts, checked in this order:

- `You have this book already.`
- `You have 3 books already. Bring one back first.`
- `There's no copy left.`

Books that were brought back don't count.

```starter
from datetime import date, timedelta
from playground import make_tables
from django.db import models, transaction

class Book(models.Model):
    title = models.CharField(max_length=100)
    copies = models.PositiveSmallIntegerField(default=1)

class Loan(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="loans")
    member = models.CharField(max_length=30)
    due = models.DateField()
    returned = models.DateField(null=True, blank=True)

make_tables(Book, Loan)

class NotAllowed(Exception):
    """This book can't be borrowed. The text says why."""

def lend(book, member, today):
    return Loan.objects.create(book=book, member=member, due=today)
```
hint: `at_home = Loan.objects.filter(member=member, returned=None)`, and then `at_home.filter(book=book).exists()` and `at_home.count()`.
hint: `book.loans.filter(returned=None).count() >= book.copies`
```solution
from datetime import date, timedelta
from playground import make_tables
from django.db import models, transaction

class Book(models.Model):
    title = models.CharField(max_length=100)
    copies = models.PositiveSmallIntegerField(default=1)

class Loan(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="loans")
    member = models.CharField(max_length=30)
    due = models.DateField()
    returned = models.DateField(null=True, blank=True)

make_tables(Book, Loan)

class NotAllowed(Exception):
    """This book can't be borrowed. The text says why."""

@transaction.atomic
def lend(book, member, today):
    at_home = Loan.objects.filter(member=member, returned=None)
    if at_home.filter(book=book).exists():
        raise NotAllowed("You have this book already.")
    if at_home.count() >= 3:
        raise NotAllowed("You have 3 books already. Bring one back first.")
    if book.loans.filter(returned=None).count() >= book.copies:
        raise NotAllowed("There's no copy left.")
    return Loan.objects.create(book=book, member=member, due=today + timedelta(days=21))
```

```tests
_day = date(2027, 2, 20)
_books = [Book.objects.create(title=f"Book {_n}", copies=2) for _n in range(5)]
def _try(book, member):
    try:
        return lend(book, member, _day)
    except NotAllowed as _problem:
        return str(_problem)
# Allowed
_l = _try(_books[0], "ana")
assert isinstance(_l, Loan) and _l.due == date(2027, 3, 13), f"It should be back on 13 March, 21 days later. I got {getattr(_l, 'due', _l)}."
# The same book twice
assert _try(_books[0], "ana") == "You have this book already.", f"I got {_try(_books[0], 'ana')!r}."
# No copy left
assert isinstance(_try(_books[0], "bo"), Loan) and _try(_books[0], "cleo") == "There's no copy left.", "There were 2 copies of this book, and both are out."
# Three at most
_try(_books[1], "ana"); _try(_books[2], "ana")
assert _try(_books[3], "ana") == "You have 3 books already. Bring one back first.", f"The fourth book gave {_try(_books[3], 'ana')!r}."
# After bringing it back
Loan.objects.filter(member="ana", book=_books[0]).update(returned=_day)
assert isinstance(_try(_books[3], "ana"), Loan), "After bringing one back, there's room for another."
assert isinstance(_try(_books[0], "cleo"), Loan), "The copy that came back can be borrowed again."
# Nothing is saved if it isn't allowed
_n = Loan.objects.count(); _try(_books[0], "dan")
assert Loan.objects.count() == _n, "It wasn't allowed, but there's a loan in the database."
```
```wrong
from datetime import date, timedelta
from playground import make_tables
from django.db import models, transaction

class Book(models.Model):
    title = models.CharField(max_length=100)
    copies = models.PositiveSmallIntegerField(default=1)

class Loan(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="loans")
    member = models.CharField(max_length=30)
    due = models.DateField()
    returned = models.DateField(null=True, blank=True)

make_tables(Book, Loan)

class NotAllowed(Exception):
    """This book can't be borrowed. The text says why."""

def lend(book, member, today):
    loan = Loan.objects.create(book=book, member=member, due=today + timedelta(days=21))
    if Loan.objects.filter(member=member, book=book).count() > 1:
        raise NotAllowed("You have this book already.")
    if Loan.objects.filter(member=member).count() > 3:
        raise NotAllowed("You have 3 books already. Bring one back first.")
    if book.loans.count() > book.copies:
        raise NotAllowed("There's no copy left.")
    return loan
```
:::

### Step 3: too late

::: exercise lib-fine "What does it cost?"
Write `fine(due, returned, today)`, which returns the fine in cents. For each day too late, it's 20 cents, but never more than 500. If the book isn't back yet, `returned` is `None`, and it counts up to today. On the last day itself, it isn't late yet.

```starter
from datetime import date

def fine(due, returned, today):
    return 0

print(fine(date(2027, 3, 13), None, date(2027, 3, 20)))
```
hint: `returned or today` is the day until which it counts.
hint: If you subtract two dates, `.days` gives the number of days. That can be below zero.
```solution
from datetime import date

def fine(due, returned, today):
    days = ((returned or today) - due).days
    return min(500, 20 * max(0, days))

print(fine(date(2027, 3, 13), None, date(2027, 3, 20)))
```

```tests
_due = date(2027, 3, 13)
# In time
assert fine(_due, None, date(2027, 3, 1)) == 0 and fine(_due, None, _due) == 0, "On the last day, it isn't too late yet."
assert fine(_due, date(2027, 3, 10), date(2027, 5, 1)) == 0, "It was brought back in time. It doesn't matter that it's May now."
# Too late, and still at home
assert fine(_due, None, date(2027, 3, 14)) == 20 and fine(_due, None, date(2027, 3, 20)) == 140, f"A week too late is 7 x 20 = 140 cents. I got {fine(_due, None, date(2027, 3, 20))}."
# Too late, but back
assert fine(_due, date(2027, 3, 15), date(2027, 5, 1)) == 40, "The fine stops on the day when the book came back."
# Not more than 5 euros
assert fine(_due, None, date(2027, 4, 7)) == 500 and fine(_due, None, date(2030, 1, 1)) == 500
```
```wrong
from datetime import date

def fine(due, returned, today):
    days = (today - due).days
    return min(500, 20 * days) if days > 0 else 0
```
:::

## The whole program

Make a folder with a virtual environment, install Django, and then:

```terminal project "A project and an app"
$ python -m django startproject street .
$ python manage.py startapp library
```

```project street/settings.py below `INSTALLED_APPS = [` "Add the app"
    'library',
```

```project street/settings.py below `STATIC_URL = ` "Where to go after signing in"
LOGIN_REDIRECT_URL = 'mine'
LOGOUT_REDIRECT_URL = 'books'
```

```project library/models.py "Books and loans"
from django.conf import settings
from django.db import models
from django.db.models import Count, F, Q


class BookQuerySet(models.QuerySet):
    def with_free(self):
        """Gives each book `free`: how many copies are on the shelf."""
        free = F("copies") - Count("loans", filter=Q(loans__returned=None))
        return self.annotate(free=free).order_by("title", "author")          # when it counts, Django forgets the normal order

    def search(self, text):
        """Each word has to be in the title or the name of the author."""
        found = self
        for word in text.split():
            found = found.filter(Q(title__icontains=word) | Q(author__icontains=word))
        return found


class Book(models.Model):
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=100)
    copies = models.PositiveSmallIntegerField(default=1)
    about = models.TextField(blank=True)

    objects = BookQuerySet.as_manager()

    class Meta:
        ordering = ["title", "author"]

    def __str__(self):
        return f"{self.title} by {self.author}"


class Loan(models.Model):
    book = models.ForeignKey(Book, on_delete=models.PROTECT, related_name="loans")
    member = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="loans")
    taken = models.DateField()
    due = models.DateField()
    returned = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ["due"]
        constraints = [models.UniqueConstraint(fields=["book", "member"], condition=Q(returned=None), name="same_book_once")]

    def __str__(self):
        return f"{self.book}, {self.member}, until {self.due}"
```

With `PROTECT`, you can't delete a book that has loans. The constraint is a second lock: the database itself refuses the same book twice at the same time for one person.

```project library/library.py "The rules"
"""What's allowed in our library. All the pages go through this file."""
from datetime import timedelta

from django.db import transaction

from .models import Book, Loan

MOST_BOOKS = 3
DAYS = 21
CENTS_A_DAY, MOST_CENTS = 20, 500


class NotAllowed(Exception):
    """The text says why."""


@transaction.atomic
def lend(book, member, today):
    book = Book.objects.select_for_update().get(pk=book.pk)
    at_home = member.loans.filter(returned=None)
    if at_home.filter(book=book).exists():
        raise NotAllowed("You have this book already.")
    if at_home.count() >= MOST_BOOKS:
        raise NotAllowed(f"You have {MOST_BOOKS} books already. Bring one back first.")
    if book.loans.filter(returned=None).count() >= book.copies:
        raise NotAllowed("There's no copy left.")
    return Loan.objects.create(book=book, member=member, taken=today, due=today + timedelta(days=DAYS))


def take_back(loan, today):
    """Returns the fine in cents."""
    if loan.returned is None:
        loan.returned = today
        loan.save()
    return fine(loan, today)


def fine(loan, today):
    days = ((loan.returned or today) - loan.due).days
    return min(MOST_CENTS, CENTS_A_DAY * max(0, days))


def overdue(today):
    """Loans that should have been back, the longest first."""
    return Loan.objects.filter(returned=None, due__lt=today).select_related("book", "member")
```

`select_for_update` keeps the book for us until we're done. If two people click on the last copy at the same moment, one of them has to wait, and then gets to hear that it's gone. (SQLite does that in its own way: there, only one can write at a time.)

```project library/views.py "The pages"
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.views.generic import ListView

from . import library
from .models import Book


class BookList(ListView):
    model = Book
    paginate_by = 20

    def get_queryset(self):
        return super().get_queryset().with_free().search(self.request.GET.get("q", ""))


def book(request, number):
    return render(request, "library/book.html", {"book": get_object_or_404(Book.objects.with_free(), pk=number)})


@require_POST
@login_required
def borrow(request, number):
    book = get_object_or_404(Book, pk=number)
    try:
        loan = library.lend(book, request.user, timezone.localdate())
    except library.NotAllowed as problem:
        messages.error(request, str(problem))
        return redirect("book", number=number)
    messages.success(request, f"Enjoy {book.title}! Bring it back before {loan.due:%d %B}.")
    return redirect("mine")


@login_required
def mine(request):
    today = timezone.localdate()
    loans = [(loan, library.fine(loan, today)) for loan in request.user.loans.filter(returned=None).select_related("book")]
    return render(request, "library/mine.html", {"loans": loans, "today": today})
```

```project library/urls.py "The addresses of the app"
from django.urls import path

from . import views

urlpatterns = [
    path("", views.BookList.as_view(), name="books"),
    path("books/<int:number>/", views.book, name="book"),
    path("books/<int:number>/borrow/", views.borrow, name="borrow"),
    path("mine/", views.mine, name="mine"),
]
```

```project street/urls.py "And those of the site"
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),
    path("", include("library.urls")),
]
```

The librarian works in the admin. There, "take back" is an *action* that you can use on many loans at once. It goes through the same rules:

```project library/admin.py "For the librarian"
from django.contrib import admin, messages
from django.utils import timezone

from . import library
from .models import Book, Loan


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ["title", "author", "copies", "free"]
    search_fields = ["title", "author"]

    def get_queryset(self, request):
        return super().get_queryset(request).with_free()

    @admin.display(description="on the shelf")
    def free(self, book):
        return book.free


@admin.register(Loan)
class LoanAdmin(admin.ModelAdmin):
    list_display = ["book", "member", "due", "returned"]
    list_filter = ["returned", "due"]
    search_fields = ["book__title", "member__username"]
    autocomplete_fields = ["book"]
    actions = ["take_back"]

    @admin.action(description="Take back")
    def take_back(self, request, loans):
        today = timezone.localdate()
        cents = sum(library.take_back(loan, today) for loan in loans)
        self.message_user(request, f"Back on the shelf. To pay: {cents / 100:.2f}", messages.SUCCESS)
```

The templates:

```project library/templates/library/base.html "The frame"
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width">
  <title>{% block title %}The street library{% endblock %}</title>
  <style>
    body { font: 1.1rem/1.6 system-ui, sans-serif; max-width: 42rem; margin: 0 auto; padding: 1rem; }
    header { display: flex; gap: 1rem; align-items: center; border-bottom: 3px solid #7a3b2e; margin-bottom: 1rem; }
    header a:first-child { margin-right: auto; font-weight: bold; }
    a { color: #7a3b2e; } form { display: inline; } button, input { font: inherit; }
    .message { background: #f6ead9; padding: .5rem 1rem; } .out { color: #777; } .late { color: #b00; }
  </style>
</head>
<body>
  <header>
    <a href="{% url 'books' %}">The street library</a>
    {% if user.is_authenticated %}
    <a href="{% url 'mine' %}">My books</a>
    <form method="post" action="{% url 'logout' %}">{% csrf_token %}<button>Sign out</button></form>
    {% else %}
    <a href="{% url 'login' %}">Sign in</a>
    {% endif %}
  </header>
  {% for message in messages %}<p class="message">{{ message }}</p>{% endfor %}
  {% block content %}{% endblock %}
</body>
</html>
```

```project library/templates/library/book_list.html "The catalogue"
{% extends "library/base.html" %}
{% block content %}
<form><input type="search" name="q" value="{{ request.GET.q }}" aria-label="Title or author"> <button>Search</button></form>
<ul>
  {% for book in book_list %}
  <li><a href="{% url 'book' book.pk %}">{{ book.title }}</a> by {{ book.author }}
    {% if book.free > 0 %}({{ book.free }} free){% else %}<span class="out">(out)</span>{% endif %}</li>
  {% empty %}
  <li>Nothing found.</li>
  {% endfor %}
</ul>
{% if is_paginated %}
<p>
  {% if page_obj.has_previous %}<a href="{% querystring page=page_obj.previous_page_number %}">previous</a>{% endif %}
  page {{ page_obj.number }} of {{ paginator.num_pages }}
  {% if page_obj.has_next %}<a href="{% querystring page=page_obj.next_page_number %}">next</a>{% endif %}
</p>
{% endif %}
{% endblock %}
```

```project library/templates/library/book.html "One book"
{% extends "library/base.html" %}
{% block title %}{{ book.title }}{% endblock %}
{% block content %}
<h1>{{ book.title }}</h1>
<p>by {{ book.author }}</p>
{{ book.about|linebreaks }}
<p>{{ book.free }} of {{ book.copies }} on the shelf.</p>
{% if book.free > 0 %}
<form method="post" action="{% url 'borrow' book.pk %}">{% csrf_token %}<button>Borrow</button></form>
{% endif %}
{% endblock %}
```

```project library/templates/library/mine.html "What do I have at home?"
{% extends "library/base.html" %}
{% block content %}
<h1>My books</h1>
<ul>
  {% for loan, fine in loans %}
  <li>{{ loan.book.title }}, back before {{ loan.due|date:"j F" }}
    {% if fine %}<strong class="late">{{ loan.due|timesince:today }} too late, {{ fine }} cents</strong>{% endif %}</li>
  {% empty %}
  <li>Nothing. Shall we <a href="{% url 'books' %}">find something</a>?</li>
  {% endfor %}
</ul>
{% endblock %}
```

```project library/templates/registration/login.html "Sign in"
{% extends "library/base.html" %}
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

### A command for every morning

With a file in `management/commands`, you give `manage.py` a new command. Let the computer run it each morning.

```project library/management/__init__.py "Empty"
```

```project library/management/commands/__init__.py "Empty, too"
```

```project library/management/commands/overdue.py "python manage.py overdue"
from datetime import date

from django.core.management.base import BaseCommand
from django.utils import timezone

from library import library


class Command(BaseCommand):
    help = "Shows which books should have been back."

    def add_arguments(self, parser):
        parser.add_argument("--day", type=date.fromisoformat, help="pretend that it's this day, such as 2027-03-20")

    def handle(self, *args, day=None, **options):
        today = day or timezone.localdate()
        loans = library.overdue(today)
        for loan in loans:
            days = (today - loan.due).days
            self.stdout.write(f"{loan.member.username:10} {loan.book.title:22} {days:3} days  {library.fine(loan, today) / 100:5.2f}")
        self.stdout.write(f"{len(loans)} books are too late.")
```

### The tests

```project library/tests.py "The rules and the pages"
from datetime import date, timedelta
from io import StringIO

from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from . import library
from .models import Book, Loan

DAY = date(2027, 2, 20)


class LibraryTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.ana, cls.bo = User.objects.create_user("ana"), User.objects.create_user("bo")
        cls.rain, cls.snow = Book.objects.create(title="Rain", author="Lee", copies=1), Book.objects.create(title="Snow", author="Lee", copies=2)

    def refused(self, book, member):
        with self.assertRaises(library.NotAllowed) as caught:
            library.lend(book, member, DAY)
        return str(caught.exception)


class RuleTests(LibraryTest):
    def test_lend_and_take_back(self):
        loan = library.lend(self.rain, self.ana, DAY)
        self.assertEqual(loan.due, date(2027, 3, 13))
        self.assertEqual(self.refused(self.rain, self.bo), "There's no copy left.")
        self.assertEqual(library.take_back(loan, date(2027, 3, 1)), 0)
        library.lend(self.rain, self.bo, DAY)

    def test_the_same_book_twice(self):
        library.lend(self.snow, self.ana, DAY)
        self.assertEqual(self.refused(self.snow, self.ana), "You have this book already.")

    def test_three_at_most(self):
        for number in range(3):
            library.lend(Book.objects.create(title=f"Book {number}", author="x"), self.ana, DAY)
        self.assertIn("3 books already", self.refused(self.snow, self.ana))

    def test_fines(self):
        loan = library.lend(self.rain, self.ana, DAY)
        for late, cents in [(-3, 0), (0, 0), (1, 20), (7, 140), (25, 500), (400, 500)]:
            with self.subTest(late=late):
                self.assertEqual(library.fine(loan, loan.due + timedelta(days=late)), cents)
        library.take_back(loan, loan.due + timedelta(days=2))
        self.assertEqual(library.fine(loan, loan.due + timedelta(days=400)), 40)

    def test_free_copies(self):
        library.lend(self.snow, self.ana, DAY)
        self.assertEqual({book.title: book.free for book in Book.objects.with_free()}, {"Rain": 1, "Snow": 1})


class PageTests(LibraryTest):
    def test_search(self):
        for words, titles in [("", ["Rain", "Snow"]), ("rai lee", ["Rain"]), ("tea", [])]:
            with self.subTest(words):
                reply = self.client.get(reverse("books"), {"q": words})
                self.assertEqual([book.title for book in reply.context["book_list"]], titles)

    def test_borrow(self):
        self.client.force_login(self.ana)
        reply = self.client.post(reverse("borrow", args=[self.rain.pk]), follow=True)
        self.assertContains(reply, "Enjoy Rain!")
        self.assertContains(reply, "back before")
        self.assertContains(self.client.get(reverse("books")), "(out)")
        self.assertContains(self.client.post(reverse("borrow", args=[self.rain.pk]), follow=True), "You have this book already.")

    def test_only_for_members_and_only_with_post(self):
        address = reverse("borrow", args=[self.rain.pk])
        self.assertRedirects(self.client.post(address), f"{reverse('login')}?next={address}", fetch_redirect_response=False)
        self.client.force_login(self.ana)
        self.assertEqual(self.client.get(address).status_code, 405)
        self.assertFalse(Loan.objects.exists())

    def test_you_only_see_your_own(self):
        library.lend(self.rain, self.bo, timezone.localdate())
        self.client.force_login(self.ana)
        self.assertNotContains(self.client.get(reverse("mine")), "Rain")

    def test_no_query_for_each_book(self):
        for number in range(15):
            Book.objects.create(title=f"Book {number}", author="x")
        with self.assertNumQueries(2):
            self.client.get(reverse("books"))

    def test_the_morning_list(self):
        library.lend(self.rain, self.ana, DAY)
        out = StringIO()
        call_command("overdue", "--day", "2027-03-20", stdout=out)
        self.assertIn("Rain", out.getvalue())
        self.assertIn("1.40", out.getvalue())
```

```terminal project "Make the tables, and run the tests"
$ python manage.py makemigrations library
Migrations for 'library':
  library/migrations/0001_initial.py
    + Create model Book
    + Create model Loan
$ python manage.py test
Found 11 test(s).
Creating test database for alias 'default'...
System check identified no issues (0 silenced).
...........
----------------------------------------------------------------------
Ran 11 tests in 0.071s

OK
Destroying test database for alias 'default'...
$ python manage.py migrate
...
```

Look at `test_no_query_for_each_book`. It fails as soon as someone changes the page in such a way that it asks the database once for each book. That's how you keep a page fast, also in a year from now.

A few books, to try it out:

```terminal project "Four books and two members"
$ python manage.py shell
>>> from datetime import date
>>> from library import library
>>> books = [Book.objects.create(title=t, author=a, copies=c) for t, a, c in [("The Lighthouse", "V. Lind", 2), ("A Pot of Tea", "M. Sato", 1), ("Bread and Salt", "O. Berg", 1), ("Night Train", "V. Lind", 3)]]
>>> ana, bo = User.objects.create_user("ana"), User.objects.create_user("bo")
>>> library.lend(books[1], bo, date(2027, 1, 20))
<Loan: A Pot of Tea by M. Sato, bo, until 2027-02-10>
>>> library.lend(books[0], ana, date(2027, 1, 4))
<Loan: The Lighthouse by V. Lind, ana, until 2027-01-25>
>>> library.lend(books[1], ana, date(2027, 2, 1))
Traceback (most recent call last):
...
library.library.NotAllowed: There's no copy left.
$ python manage.py overdue --day 2027-02-15
ana        The Lighthouse          21 days   4.20
bo         A Pot of Tea             5 days   1.00
2 books are too late.
```

The last loan is refused: Bo has the only copy. Make an account for yourself with `python manage.py createsuperuser`, and start the server with `python manage.py runserver`. In the admin, you can give Ana and Bo a password.

```download 12-19-library-with-django "All the files, with the four books"
Run `python manage.py test` first.
```

## Go further

- Reserve a book that's out. Who gets it when it comes back? That's a queue ([[8.5|lesson 8.5]]).
- One more week, but not if someone else is waiting for it. Write the test first.
- Send the overdue list by email to the members themselves ([[11.4|the guide on office files and email]]).
- Which books are never borrowed? Which are always out? Make a page with charts for the librarian ([[9.10|lesson 9.10]]).
- Put it online, with the checklist of [[10.15|lesson 10.15]], and ask your street to try it.

This was the last project. You began with `print`, and now you've built a system with users, rules, a database and tests. The next one is yours to think up.
