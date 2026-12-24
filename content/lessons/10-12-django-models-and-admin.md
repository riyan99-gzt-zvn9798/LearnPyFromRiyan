---
id: 10.12
title: Django: models and admin
summary: Describe your data in classes, and get a database and management pages for it.
continues: 10-11-django-your-first-project
before: your first Django project (lesson 10.11), databases (lesson 7.5) and classes (module 5)
related: 7.5, 10.4, 10.11, 10.13
source: DJ012 | Django Official Documentation | Django Software Foundation | Writing your first Django app, part 2 | https://docs.djangoproject.com/en/6.1/intro/tutorial02/
source: DJ018 | Django Web Framework (Python) | MDN contributors | Django Tutorial Part 3: Using models | https://developer.mozilla.org/en-US/docs/Learn_web_development/Extensions/Server-side/Django/Models
---

## What it is and when to use it

A **model** is a class that describes one kind of thing in your site: an event, a customer, an order. From that one class, Django makes:

- the table in the database
- the queries, so you hardly ever write SQL
- pages on which you add, change and delete things: the **admin**
- forms, which come in the [[10.13|next lesson]]

If you know SQLAlchemy from [[10.4|lesson 10.4]], you'll recognise the idea. In Django it's built in, and with it come **migrations**: when you change a model, Django writes a small program that changes the table in the same way, without losing data.

## The syntax

### A model

```syntax
from django.db import models

class Event(models.Model):
    title = models.CharField(max_length=100)
    day = models.DateField()
    about = models.TextField(blank=True)
    room = models.ForeignKey("Room", on_delete=models.CASCADE, related_name="events")

    class Meta:
        ordering = ["day"]

    def __str__(self):
        return self.title
---
class Event(models.Model): :: One class for each table. The column `id` comes by itself.
title = models.CharField(max_length=100) :: A short text. Other fields: `TextField`, `IntegerField`, `DecimalField`, `BooleanField`, `DateField`, `EmailField`.
models.TextField(blank=True) :: May be left empty in forms.
models.ForeignKey("Room", on_delete=models.CASCADE, related_name="events") :: Belongs to a room. If the room goes, so do its events. And `room.events` gives all of its events.
ordering = ["day"] :: The normal order. `"-day"` is the other way round.
def __str__(self): :: What you see in the admin and in the shell.
```

### Ask for things

These come behind `Event.objects`:

| Code | What it does |
|---|---|
| `.create(title="Tea")` | makes one, and saves it |
| `.all()` | everything |
| `.get(pk=3)` | one, or the error `DoesNotExist` |
| `.filter(places__gt=5)` | only those that fit |
| `.exclude(title="Tea")` | all but those |
| `.order_by("-day")` | another order |
| `.count()` | how many there are |
| `.exists()` | is there one at all? |
| `.first()` | the first one, or `None` |

You save a change with `event.save()`, and `event.delete()` deletes.

In `places__gt`, there are two underscores. More of those: `lt`, `gte`, `lte`, `in`, `contains`, `icontains` (capitals don't matter), `startswith`, `isnull`, and for dates `year` and `month`. You also use two underscores to go to another table: `Signup.objects.filter(event__title="Choir")`.

## Go on with the project

```download 10-11-django-your-first-project "Download the project as it was after lesson 10.11"
You need it only if you don't have your own.
```

A club has events, and people who sign up for them:

```project events/models.py "Two models"
from django.db import models


class Event(models.Model):
    title = models.CharField(max_length=100)
    day = models.DateField()
    places = models.PositiveSmallIntegerField(default=10)
    about = models.TextField(blank=True)

    class Meta:
        ordering = ["day", "title"]

    def __str__(self):
        return self.title

    def places_left(self):
        return self.places - self.signups.count()


class Signup(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="signups")
    name = models.CharField(max_length=80)
    email = models.EmailField()
    made = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["event", "email"], name="one_signup_per_email")]

    def __str__(self):
        return f"{self.name} for {self.event}"
```

After each change of your models, there are always the same two commands. The first writes the migration, and the second carries it out:

```terminal project "Make the tables"
$ python manage.py makemigrations
Migrations for 'events':
  events/migrations/0001_initial.py
    + Create model Event
    + Create model Signup
$ python manage.py migrate
Operations to perform:
...
  Applying events.0001_initial... OK
...
```

The first time, `migrate` also makes the tables for users and sessions. The database is the file `db.sqlite3`. Later, you can choose another one, such as PostgreSQL, in `settings.py`.

`python manage.py shell` starts Python with your models already imported. Try them out there:

```terminal project "Python, with your models"
$ python manage.py shell
>>> from datetime import date
>>> Event.objects.create(title="Bread baking", day=date(2027, 3, 13), places=8, about="Bring an apron.")
<Event: Bread baking>
>>> Event.objects.create(title="Bicycle repair", day=date(2027, 3, 6), places=2)
<Event: Bicycle repair>
>>> choir = Event.objects.create(title="Choir & soup", day=date(2027, 4, 2))
>>> choir.signups.create(name="Ana", email="ana@example.com")
<Signup: Ana for Choir & soup>
>>> choir.places_left()
9
>>> Event.objects.filter(day__month=3)
<QuerySet [<Event: Bicycle repair>, <Event: Bread baking>]>
>>> Signup.objects.filter(event__title__startswith="Choir").count()
1
>>> choir.signups.create(name="Ana", email="ana@example.com")
Traceback (most recent call last):
...
django.db.utils.IntegrityError: UNIQUE constraint failed: events_signup.event_id, events_signup.email
```

The last one is refused by the database itself, because of the `UniqueConstraint`. So even two requests at exactly the same moment can't get around it.

### The admin

```project events/admin.py "Which models, and how"
from django.contrib import admin

from .models import Event, Signup


class SignupInline(admin.TabularInline):
    model = Signup
    extra = 0


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ["title", "day", "places", "places_left"]
    list_filter = ["day"]
    search_fields = ["title", "about"]
    inlines = [SignupInline]
```

Make a user who may do everything. It asks for a name, an email address and a password:

```still "Your own account"
python manage.py createsuperuser
```

Start the server, and open `http://127.0.0.1:8000/admin/`. After you've signed in, you see this:

```image django-admin.png "The admin, with the events"
The admin page of Django with a table of three events. The columns are title, day, places and places left. Above the table there is a search box, and on the right there are filters for the day.
```

You can add and change events here, and see who signed up. You got all that for ten lines of code. The admin is meant for the people who run the site, not for visitors.

### Show the data on the pages

```project events/views.py "From the database"
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.utils.html import format_html, format_html_join

from .models import Event


def index(request):
    links = format_html_join("", '<li>{}: <a href="{}">{}</a></li>', ((e.day, reverse("events:detail", args=[e.pk]), e.title) for e in Event.objects.all()))
    return HttpResponse(format_html("<h1>Our events</h1><ul>{}</ul>", links))


def detail(request, number):
    event = get_object_or_404(Event, pk=number)
    return HttpResponse(format_html("<h1>{}</h1><p>{} places left</p><p>{}</p>", event.title, event.places_left(), event.about))
```

`get_object_or_404` gives you the event, or the page "not found". `pk` is short for *primary key*: here that's the `id`.

```terminal project "Nothing forgotten?"
$ python manage.py makemigrations --check
No changes detected
```

```download 10-12-django-models-and-admin "The project at the end of this lesson"
The database with the three events is in it, but no account. Make one with `python manage.py createsuperuser`.
```

## Examples

The code boxes have a database in memory. `make_tables` does the work of the two migration commands.

```given playground.py from django-playground "The settings for the code boxes. You don't have to read this."
```

### Save, find, change, delete

```python "The four things you do with data"
from playground import make_tables
from django.db import models

class Tea(models.Model):
    name = models.CharField(max_length=40)
    price = models.DecimalField(max_digits=5, decimal_places=2)
    bio = models.BooleanField(default=False)

    def __str__(self):
        return self.name

make_tables(Tea)

Tea.objects.create(name="Green", price="2.50", bio=True)
Tea.objects.create(name="Mint", price="3.00")
Tea(name="Black", price="2.20").save()

print(Tea.objects.filter(bio=False).order_by("price"))
mint = Tea.objects.get(name="Mint")
mint.price += 1
mint.save()
print(Tea.objects.get(pk=mint.pk).price)
print(Tea.objects.filter(price__lt=3).delete())
print(list(Tea.objects.values_list("name", flat=True)))
```
```output
<QuerySet [<Tea: Black>, <Tea: Mint>]>
4.00
(2, {'club.Tea': 2})
['Mint']
```

`Tea(...)` alone doesn't save anything yet. `create` does both.

### Queries are lazy

```python "When does it ask the database?"
from playground import make_tables
from django.db import connection, models

class Tea(models.Model):
    name = models.CharField(max_length=40)
    price = models.IntegerField()

make_tables(Tea)
Tea.objects.bulk_create([Tea(name=n, price=p) for n, p in [("Green", 3), ("Mint", 4), ("Chai", 5), ("Rooibos", 4)]])

start = len(connection.queries)
teas = Tea.objects.filter(price__gte=4)
teas = teas.exclude(name="Chai").order_by("name")
print("queries so far:", len(connection.queries) - start)
print([tea.name for tea in teas])
print("queries now:", len(connection.queries) - start)
print(teas.query)
```
```output
queries so far: 0
['Mint', 'Rooibos']
queries now: 1
SELECT "club_tea"."id", "club_tea"."name", "club_tea"."price" FROM "club_tea" WHERE ("club_tea"."price" >= 4 AND NOT ("club_tea"."name" = Chai)) ORDER BY "club_tea"."name" ASC
```

You can build up a query in steps. Only when you go through the results, or ask for the first one, does Django go to the database. Once.

### Count and add up

```python "Let the database do it"
from playground import make_tables
from django.db import models
from django.db.models import Avg, Count, F, Q, Sum

class Customer(models.Model):
    name = models.CharField(max_length=40)

class Order(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="orders")
    product = models.CharField(max_length=40)
    amount = models.IntegerField()
    price = models.IntegerField()

make_tables(Customer, Order)
ana, bo, cleo = (Customer.objects.create(name=n) for n in ["Ana", "Bo", "Cleo"])
for customer, product, amount, price in [(ana, "tea", 2, 3), (ana, "pie", 1, 9), (bo, "tea", 4, 3)]:
    Order.objects.create(customer=customer, product=product, amount=amount, price=price)

print(Order.objects.aggregate(total=Sum(F("amount") * F("price")), average=Avg("amount")))
for customer in Customer.objects.annotate(orders_made=Count("orders"), spent=Sum(F("orders__amount") * F("orders__price"), default=0)).order_by("-spent"):
    print(f"{customer.name:5} {customer.orders_made} orders, {customer.spent:>3}")

Order.objects.filter(product="tea").update(price=F("price") + 1)
print(Order.objects.filter(Q(amount__gte=4) | Q(product="pie")).values("customer__name", "price"))
```
```output
{'total': 27, 'average': 2.3333333333333335}
Ana   2 orders,  15
Bo    1 orders,  12
Cleo  0 orders,   0
<QuerySet [{'customer__name': 'Ana', 'price': 9}, {'customer__name': 'Bo', 'price': 4}]>
```

- `aggregate` gives one answer for everything, and `annotate` puts a result on each row.
- `F("price")` is the value in the database, so the adding up happens there. If two people buy something at the same time, the count is still right.
- With `Q` you make an *or*. Between two conditions in one `filter`, it's always *and*.

### A realistic one: too many queries

```python "select_related and prefetch_related"
from playground import make_tables
from django.db import connection, models

class Event(models.Model):
    title = models.CharField(max_length=40)

class Signup(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="signups")
    name = models.CharField(max_length=40)

make_tables(Event, Signup)
for n in range(20):
    event = Event.objects.create(title=f"Event {n}")
    Signup.objects.bulk_create([Signup(event=event, name=f"Person {p}") for p in range(3)])

def queries(work):
    before = len(connection.queries)
    work()
    return len(connection.queries) - before

print("the event of each signup:")
print("  plain:", queries(lambda: [s.event.title for s in Signup.objects.all()]))
print("  with select_related:", queries(lambda: [s.event.title for s in Signup.objects.select_related("event")]))
print("the signups of each event:")
print("  plain:", queries(lambda: [len(e.signups.all()) for e in Event.objects.all()]))
print("  with prefetch_related:", queries(lambda: [len(e.signups.all()) for e in Event.objects.prefetch_related("signups")]))
```
```output
the event of each signup:
  plain: 61
  with select_related: 1
the signups of each event:
  plain: 21
  with prefetch_related: 2
```

One query for the list, and then one more for each of the 60 signups: that's the N+1 problem from [[10.4|lesson 10.4]]. `select_related` is for a `ForeignKey` (one other object), and `prefetch_related` for a whole list.

> **Try this:** does `annotate(Count("signups"))` solve the second one as well? How many queries does it take?

## Common mistakes

### Forgetting the migration

```still "no such column: events_event.about"
python manage.py makemigrations
python manage.py migrate
```

If you see "no such column" or "no such table", you've changed a model, but not yet the database. These two commands repair it. Keep the files in `migrations/` in Git: on the server you only run `migrate`.

### `get` without a net

```python wrong "Not found, or too many"
from playground import make_tables
from django.db import models

class Tea(models.Model):
    name = models.CharField(max_length=40)

make_tables(Tea)
print(Tea.objects.filter(name="Cola").first())
print(Tea.objects.get(name="Cola"))
```
```output
None
Traceback (most recent call last):
  File "main.py", line 9, in <module>
    print(Tea.objects.get(name="Cola"))
          ~~~~~~~~~~~~~~~^^^^^^^^^^^^^
  (lines inside Python's libraries left out)
Tea.DoesNotExist: Tea matching query does not exist.
```

`get` wants exactly one. If there can be none, use `filter(...).first()`, which gives `None`, or `get_object_or_404` in a view.

### Money in a FloatField

`0.1 + 0.2` isn't exactly `0.3` ([[7.4|lesson 7.4]]). For amounts of money, use `DecimalField`, or whole cents in an `IntegerField`.

### Working in Python instead of in the database

`len(Event.objects.all())` gets all the events only to count them. `Event.objects.count()` asks for one number. The same goes for adding up, sorting and filtering.

## Exercises

::: exercise dj-model "Describe a book"
Write the model `Book` with `title` (at most 100 characters), `pages` (a positive number), and `read` (yes or no, normally no). Printing a book gives the title. The normal order is by title. Give it a method `is_long`, which says if it has more than 300 pages.

```starter
from playground import make_tables
from django.db import models

class Book(models.Model):
    title = models.TextField()

make_tables(Book)
print(Book.objects.create(title="Rain"))
```
hint: `models.PositiveIntegerField()` and `models.BooleanField(default=False)`.
hint: The order is in `class Meta:` with `ordering = ["title"]`.
```solution
from playground import make_tables
from django.db import models

class Book(models.Model):
    title = models.CharField(max_length=100)
    pages = models.PositiveIntegerField()
    read = models.BooleanField(default=False)

    class Meta:
        ordering = ["title"]

    def __str__(self):
        return self.title

    def is_long(self):
        return self.pages > 300

make_tables(Book)
print(Book.objects.create(title="Rain", pages=120))
```

```tests
Book.objects.all().delete()
_w = Book.objects.create(title="Wind", pages=301)
_r = Book.objects.create(title="Rain", pages=300)
# Printing a book
assert str(_w) == "Wind", f"str(book) gives {str(_w)!r}."
# Not read yet
assert _r.read is False, "A new book isn't read yet."
# The order
assert [_b.title for _b in Book.objects.all()] == ["Rain", "Wind"], "The normal order should be by title."
# Long or not
assert _w.is_long() is True and _r.is_long() is False, "More than 300 pages is long, so 300 isn't."
# The fields
assert Book._meta.get_field("title").max_length == 100, "The title should have max_length=100."
```
```wrong
from playground import make_tables
from django.db import models

class Book(models.Model):
    title = models.CharField(max_length=100)
    pages = models.PositiveIntegerField()
    read = models.BooleanField(default=False)

    def __str__(self):
        return self.title

    def is_long(self):
        return self.pages > 300

make_tables(Book)
```
:::

::: exercise dj-queries "Three questions"
The model is there already. Write three functions that ask the database. `cheap(limit)` gives the names of the products below that price, cheapest first, as a list. `search(word)` gives the products with that word somewhere in the name, whatever the capitals. `per_shop()` gives a dictionary with the name of each shop and its number of products, also when that's 0.

```starter
from playground import make_tables
from django.db import models
from django.db.models import Count

class Shop(models.Model):
    name = models.CharField(max_length=40)

class Product(models.Model):
    shop = models.ForeignKey(Shop, on_delete=models.CASCADE, related_name="products")
    name = models.CharField(max_length=40)
    price = models.IntegerField()

make_tables(Shop, Product)

def cheap(limit):
    return []

def search(word):
    return Product.objects.all()

def per_shop():
    return {}
```
hint: `list(... .values_list("name", flat=True))` makes a list of names.
hint: `name__icontains=word`
hint: `Shop.objects.annotate(n=Count("products"))`
```solution
from playground import make_tables
from django.db import models
from django.db.models import Count

class Shop(models.Model):
    name = models.CharField(max_length=40)

class Product(models.Model):
    shop = models.ForeignKey(Shop, on_delete=models.CASCADE, related_name="products")
    name = models.CharField(max_length=40)
    price = models.IntegerField()

make_tables(Shop, Product)

def cheap(limit):
    return list(Product.objects.filter(price__lt=limit).order_by("price").values_list("name", flat=True))

def search(word):
    return Product.objects.filter(name__icontains=word)

def per_shop():
    return dict(Shop.objects.annotate(n=Count("products")).values_list("name", "n"))
```

```tests
from django.db import connection as _connection
Shop.objects.all().delete()
_a, _b, _c = (Shop.objects.create(name=_n) for _n in ("Leaf", "Crumb", "Empty"))
for _s, _n, _p in [(_a, "Mint tea", 4), (_a, "Green TEA", 3), (_b, "Pie", 9), (_b, "Teapot", 20), (_b, "Bun", 2)]:
    Product.objects.create(shop=_s, name=_n, price=_p)
# Cheap ones
assert list(cheap(5)) == ["Bun", "Green TEA", "Mint tea"], f"cheap(5) gives {list(cheap(5))}."
assert list(cheap(4)) == ["Bun", "Green TEA"], "Below the limit, so 4 itself doesn't count for cheap(4)."
# Search
assert sorted(_p.name for _p in search("tea")) == ["Green TEA", "Mint tea", "Teapot"], f"search('tea') gives {[_p.name for _p in search('tea')]}."
# Per shop
assert per_shop() == {"Leaf": 2, "Crumb": 3, "Empty": 0}, f"per_shop() gives {per_shop()}."
# With one query
_before = len(_connection.queries)
per_shop()
assert len(_connection.queries) - _before == 1, f"per_shop asked the database {len(_connection.queries) - _before} times. Once is enough."
```
```wrong
from playground import make_tables
from django.db import models
from django.db.models import Count

class Shop(models.Model):
    name = models.CharField(max_length=40)

class Product(models.Model):
    shop = models.ForeignKey(Shop, on_delete=models.CASCADE, related_name="products")
    name = models.CharField(max_length=40)
    price = models.IntegerField()

make_tables(Shop, Product)

def cheap(limit):
    return list(Product.objects.filter(price__lt=limit).order_by("price").values_list("name", flat=True))

def search(word):
    return Product.objects.filter(name__icontains=word)

def per_shop():
    return {shop.name: shop.products.count() for shop in Shop.objects.all()}
```
:::

::: exercise dj-stock "Sell without mistakes"
Write `sell(product_id, amount)`. It lowers `stock` by `amount`, and returns `True`. If there isn't enough, or the product doesn't exist, it returns `False` and changes nothing. Do it with one `update`, so that two sales at the same moment can never bring the stock below zero.

```starter
from playground import make_tables
from django.db import models
from django.db.models import F

class Product(models.Model):
    name = models.CharField(max_length=40)
    stock = models.IntegerField()

make_tables(Product)

def sell(product_id, amount):
    product = Product.objects.get(pk=product_id)
    product.stock -= amount
    product.save()
    return True
```
hint: Put the condition in the filter: `filter(pk=product_id, stock__gte=amount)`.
hint: `update(...)` returns how many rows it changed: 0 or 1.
```solution
from playground import make_tables
from django.db import models
from django.db.models import F

class Product(models.Model):
    name = models.CharField(max_length=40)
    stock = models.IntegerField()

make_tables(Product)

def sell(product_id, amount):
    changed = Product.objects.filter(pk=product_id, stock__gte=amount).update(stock=F("stock") - amount)
    return changed == 1
```

```tests
from django.db import connection as _connection
Product.objects.all().delete()
_p = Product.objects.create(name="tea", stock=5)
_left = lambda: Product.objects.get(pk=_p.pk).stock
# Enough
assert sell(_p.pk, 3) is True and _left() == 2, f"After selling 3 of 5, the stock is {_left()}."
# Not enough
assert sell(_p.pk, 3) is False and _left() == 2, f"3 more isn't possible. The stock is {_left()}."
# The last ones
assert sell(_p.pk, 2) is True and _left() == 0
# Not there
assert sell(9999, 1) is False
# In one go
Product.objects.filter(pk=_p.pk).update(stock=5)
_before = len(_connection.queries)
sell(_p.pk, 1)
assert len(_connection.queries) - _before == 1, "First looking and then changing takes two steps. Someone else can come in between."
```
```wrong
from playground import make_tables
from django.db import models
from django.db.models import F

class Product(models.Model):
    name = models.CharField(max_length=40)
    stock = models.IntegerField()

make_tables(Product)

def sell(product_id, amount):
    product = Product.objects.filter(pk=product_id).first()
    if product is None or product.stock < amount:
        return False
    product.stock -= amount
    product.save()
    return True
```
:::

## Quiz

```quiz
? You add a field to a model. What do you do next?
- Nothing, Django sees it by itself :: The table in the database doesn't change by itself.
+ `makemigrations`, and then `migrate` :: The first writes down the change, and the second carries it out.
- Delete the database :: Then you lose your data. That's what migrations are for.

? What does `Event.objects.filter(day__year=2027)` do?
- It gets all events, and then throws away the others :: The database does the choosing.
+ It describes a query. The database is asked when you use the results :: So you can still add `.order_by(...)` to it.
- It gives an error, because there's no field `day__year` :: `__year` is a way to look at a date.

? Who is the admin for?
- For the visitors of the site :: They get your own pages.
+ For the people who run the site :: They can add and change data there.
- Only for you, while you're building :: It's meant to be used later too.
```
