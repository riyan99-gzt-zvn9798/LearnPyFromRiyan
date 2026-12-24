---
id: 10.13
title: Django: templates and forms
summary: Build real pages, let people fill in a form, and let Django do the checking.
continues: 10-12-django-models-and-admin
before: models (lesson 10.12), and templates and forms in Flask (lesson 10.3)
related: 10.3, 10.11, 10.12, 10.14
source: DJ012 | Django Official Documentation | Django Software Foundation | Writing your first Django app, parts 3 and 4 | https://docs.djangoproject.com/en/6.1/intro/tutorial04/
source: DJ018 | Django Web Framework (Python) | MDN contributors | Django Tutorial Part 9: Working with forms | https://developer.mozilla.org/en-US/docs/Learn_web_development/Extensions/Server-side/Django/Forms
---

## What it is and when to use it

HTML in a Python file soon becomes a mess. A **template** is an HTML file with gaps, and a **view** fills them in. You know that from Flask ([[10.3|lesson 10.3]]), and Django's templates look nearly the same.

The big difference is in **forms**. In Django, a form is a class. It knows which fields there are, makes the HTML, checks what comes in, shows the messages, and saves the result. And if you have a model already, you only have to say which fields you want.

For pages that you make again and again (a list, one thing, a form to add something), Django has ready-made views: the **generic views**.

## The syntax

### In a template

```syntax
{% extends "events/base.html" %}
{% block content %}
  {% for event in events %}
    <a href="{% url 'events:detail' event.pk %}">{{ event.title }}</a> {{ event.day|date:"j F" }}
  {% empty %}
    <p>Nothing planned.</p>
  {% endfor %}
{% endblock %}
---
{% extends "events/base.html" %} :: Begin with that page, and fill in its blocks.
{% url 'events:detail' event.pk %} :: The address with that name. No brackets, no commas.
{{ event.title }} :: A value, made safe. For a method, you write no brackets either: `{{ event.places_left }}`.
event.day|date:"j F" :: A filter, with a setting behind the colon: 13 March.
{% empty %} :: For when the list is empty.
```

Unlike in Flask, you can't call a function with arguments in a template. That's on purpose: calculating belongs in the view or in the model.

### A form

```syntax
from django import forms

class SignupForm(forms.ModelForm):
    class Meta:
        model = Signup
        fields = ["name", "email"]

    def clean_name(self):
        name = self.cleaned_data["name"].strip()
        if len(name) < 2:
            raise forms.ValidationError("Please type your full name.")
        return name
---
class SignupForm(forms.ModelForm): :: A form that belongs to a model. Without a model, it's `forms.Form`, and you write the fields yourself.
fields = ["name", "email"] :: Only these. Never use `"__all__"` for visitors: someone could then fill in fields that you didn't mean to show.
def clean_name(self): :: Your own check for the field `name`. Return the value that should be saved.
raise forms.ValidationError( :: The message appears next to the field.
```

### The view that goes with it

```syntax
def signup(request):
    form = SignupForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("events:index")
    return render(request, "events/signup.html", {"form": form})
---
SignupForm(request.POST or None) :: With data if there is any, and otherwise empty.
form.is_valid() :: Runs all the checks. If something is wrong, the messages are in the form.
form.save() :: Makes a row in the database. Only for a `ModelForm`.
return redirect("events:index") :: After saving, always send the browser to another page. Then reloading doesn't save it twice.
render(request, "events/signup.html", {"form": form}) :: The first visit, and after a mistake: show the form.
```

## Go on with the project

```download 10-12-django-models-and-admin "Download the project as it was after lesson 10.12"
You need it only if you don't have your own.
```

Django looks for templates in the folder `templates` of each app. Put them in a folder with the name of the app there, so that two apps can both have an `index.html`.

```project events/templates/events/base.html "The frame of each page"
{% load static %}<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width">
  <title>{% block title %}Our club{% endblock %}</title>
  <link rel="stylesheet" href="{% static 'events/style.css' %}">
</head>
<body>
  <header><a href="{% url 'events:index' %}">Our club</a></header>
  {% for message in messages %}<p class="message">{{ message }}</p>{% endfor %}
  {% block content %}{% endblock %}
</body>
</html>
```

```project events/static/events/style.css "A little colour"
body { font: 1.1rem/1.6 system-ui, sans-serif; max-width: 36rem; margin: 0 auto; padding: 1rem; }
header { border-bottom: 3px solid seagreen; margin-bottom: 1.5rem; }
header a { color: seagreen; font-weight: bold; text-decoration: none; }
label { display: block; margin-top: .8rem; }
.message { background: honeydew; padding: .5rem 1rem; }
.errorlist { color: firebrick; list-style: none; padding: 0; margin: .3rem 0; }
```

```project events/templates/events/event_list.html "All events"
{% extends "events/base.html" %}
{% block content %}
<h1>Our events</h1>
<ul>
  {% for event in event_list %}
  <li>
    <a href="{% url 'events:detail' event.pk %}">{{ event.title }}</a>, {{ event.day|date:"j F Y" }}
    {% if event.places_left == 0 %}(full){% endif %}
  </li>
  {% empty %}
  <li>Nothing planned yet.</li>
  {% endfor %}
</ul>
{% endblock %}
```

```project events/templates/events/event_detail.html "One event, with a form"
{% extends "events/base.html" %}
{% block title %}{{ event.title }}{% endblock %}
{% block content %}
<h1>{{ event.title }}</h1>
<p>{{ event.day|date:"l j F Y" }}. There {{ event.places_left|pluralize:"is,are" }} {{ event.places_left }} place{{ event.places_left|pluralize }} left.</p>
{{ event.about|linebreaks }}
<form method="post">
  {% csrf_token %}
  {{ form.as_p }}
  <button>Sign up</button>
</form>
{% endblock %}
```

`{% csrf_token %}` puts the hidden code in the form that you know from [[10.5|lesson 10.5]]. If you forget it, Django refuses the form with a 403.

```project events/forms.py "The form"
from django import forms

from .models import Signup


class SignupForm(forms.ModelForm):
    class Meta:
        model = Signup
        fields = ["name", "email"]

    def __init__(self, *args, event, **kwargs):
        super().__init__(*args, **kwargs)
        self.instance.event = event

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if self.instance.event.signups.filter(email=email).exists():
            raise forms.ValidationError("You're already on the list.")
        return email

    def clean(self):
        if self.instance.event.places_left() <= 0:
            raise forms.ValidationError("Sorry, this event is full.")
        return super().clean()
```

`self.instance` is the `Signup` that the form is going to save. The visitor doesn't choose the event in the form, so we fill it in ourselves. `clean` is for checks that aren't about one field.

```project events/views.py "The views"
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import ListView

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
```

`EventList` is a generic view, and two lines are enough. It gets all the events, calls them `event_list`, and uses the template `events/event_list.html`. In the list of addresses, you write `.as_view()` behind it:

```project events/urls.py "The addresses"
from django.urls import path

from . import views

app_name = "events"
urlpatterns = [
    path("", views.EventList.as_view(), name="index"),
    path("<int:number>/", views.detail, name="detail"),
]
```

```terminal project "Is all well?"
$ python manage.py check
System check identified no issues (0 silenced).
```

Start the server, and sign up for something. Try it twice with the same address, too:

```image django-form.png "The second time with the same address"
A page of the club for the event Bicycle repair, on Saturday 6 March 2027, with one place left. In the form, a red message above the email field says: You're already on the list.
```

```download 10-13-django-templates-and-forms "The project at the end of this lesson"
Unpack it, and start it with `python manage.py runserver`.
```

## Examples

```given playground.py from django-playground "The settings for the code boxes. You don't have to read this."
```

In a code box, a template is a text in the dictionary `templates`. In your project, it's a file.

### Fill in a template

```python "Values, a loop and filters"
from datetime import date

from playground import Client, templates
from django.shortcuts import render
from django.urls import path

templates["list.html"] = """{% for event in events %}
{{ forloop.counter }}. {{ event.title|title }}, {{ event.day|date:"j M" }}: {{ event.places }} place{{ event.places|pluralize }}{% if event.places < 3 %}, be quick!{% endif %}{% empty %}
nothing planned{% endfor %}
"""

def index(request):
    events = [
        {"title": "bread & butter", "day": date(2027, 3, 13), "places": 8},
        {"title": "choir", "day": date(2027, 4, 2), "places": 1},
    ]
    return render(request, "list.html", {"events": [] if "none" in request.GET else events})

urlpatterns = [path("", index)]
print(Client().get("/").text.strip())
print(Client().get("/?none").text.strip())
```
```output
1. Bread &amp; Butter, 13 Mar: 8 places
2. Choir, 2 Apr: 1 place, be quick!
nothing planned
```

A dot in a template tries everything: a key of a dictionary, an attribute, a method. If it finds nothing, there's no error, but an empty text. So if something is missing on your page, check your spelling.

### A form on its own

```python "It checks, converts and explains"
import playground
from datetime import date

from django import forms

class BookingForm(forms.Form):
    name = forms.CharField(max_length=20)
    day = forms.DateField()
    people = forms.IntegerField(min_value=1, max_value=8)
    remarks = forms.CharField(required=False)

    def clean_day(self):
        day = self.cleaned_data["day"]
        if day.weekday() == 0:
            raise forms.ValidationError("We're closed on Mondays.")
        return day

good = BookingForm({"name": " Ana ", "day": "2027-03-13", "people": "4"})
print(good.is_valid(), good.cleaned_data)

bad = BookingForm({"name": "", "day": "2027-03-15", "people": "20"})
print(bad.is_valid())
for field, problems in bad.errors.items():
    print(f"  {field}: {problems[0]}")

print(BookingForm(initial={"people": 2})["people"])
```
```output
True {'name': 'Ana', 'day': datetime.date(2027, 3, 13), 'people': 4, 'remarks': ''}
False
  name: This field is required.
  day: We're closed on Mondays.
  people: Ensure this value is less than or equal to 8.
<input type="number" name="people" value="2" min="1" max="8" required id="id_people">
```

`cleaned_data` holds real values: a date, a number, a text without spaces around it. The last line shows the HTML of one field. The browser gets the limits, too, and so it can already warn before the form is sent. But never rely on that: anyone can send a request without a browser.

### Save with a model form

```python "From the form into the database"
from playground import Client, make_tables, templates
from django import forms
from django.db import models
from django.shortcuts import redirect, render
from django.urls import path

class Review(models.Model):
    name = models.CharField(max_length=30)
    stars = models.PositiveSmallIntegerField(choices=[(n, "*" * n) for n in range(1, 6)])
    approved = models.BooleanField(default=False)

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ["name", "stars"]

def reviews(request):
    form = ReviewForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("reviews")
    return render(request, "reviews.html", {"form": form, "reviews": Review.objects.all()})

urlpatterns = [path("reviews/", reviews, name="reviews")]
templates["reviews.html"] = "{% for r in reviews %}{{ r.name }} {{ r.get_stars_display }} {{ r.approved|yesno:'ok,waiting' }}; {% endfor %}{{ form.errors.as_text }}"

make_tables(Review)
browser = Client()
print(browser.post("/reviews/", {"name": "Ana", "stars": 4, "approved": "on"}).status_code)
print(browser.get("/reviews/").text)
print(browser.post("/reviews/", {"name": "", "stars": 9}).text)
```
```output
302
Ana **** waiting; 
Ana **** waiting; * name
  * This field is required.
* stars
  * Select a valid choice. 9 is not one of the available choices.
```

Someone tried to approve their own review. But `approved` isn't in `fields`, so Django ignores it.

### A realistic one: three pages from three classes

```python "Generic views"
from playground import Client, make_tables, templates
from django.db import models
from django.db.models import Q
from django.urls import path, reverse
from django.views.generic import CreateView, DetailView, ListView

class Recipe(models.Model):
    title = models.CharField(max_length=50)
    minutes = models.PositiveIntegerField()

    def get_absolute_url(self):
        return reverse("recipe", args=[self.pk])

class RecipeList(ListView):
    model = Recipe
    paginate_by = 2
    template_name = "list.html"

    def get_queryset(self):
        found = super().get_queryset().order_by("minutes")
        word = self.request.GET.get("q", "")
        return found.filter(title__icontains=word) if word else found

class RecipeDetail(DetailView):
    model = Recipe
    template_name = "detail.html"

class RecipeCreate(CreateView):
    model = Recipe
    fields = ["title", "minutes"]
    template_name = "form.html"

urlpatterns = [
    path("", RecipeList.as_view(), name="list"),
    path("<int:pk>/", RecipeDetail.as_view(), name="recipe"),
    path("new/", RecipeCreate.as_view(), name="new"),
]
templates["list.html"] = "{% for r in recipe_list %}{{ r.title }} ({{ r.minutes }}), {% endfor %}page {{ page_obj.number }} of {{ paginator.num_pages }}"
templates["detail.html"] = "<h1>{{ recipe.title }}</h1>"
templates["form.html"] = "{{ form.errors.as_text }}"

make_tables(Recipe)
browser = Client()
for title, minutes in [("Soup", 30), ("Toast", 5), ("Bread", 180), ("Onion soup", 60)]:
    reply = browser.post("/new/", {"title": title, "minutes": minutes})
print("sent to", reply.headers["Location"], browser.get(reply.headers["Location"]).text)
print(browser.get("/").text)
print(browser.get("/?page=2").text)
print(browser.get("/?q=SOUP").text)
print(browser.post("/new/", {"title": "Air", "minutes": -1}).text)
```
```output
sent to /4/ <h1>Onion soup</h1>
Toast (5), Soup (30), page 1 of 2
Onion soup (60), Bread (180), page 2 of 2
Soup (30), Onion soup (60), page 1 of 1
* minutes
  * Ensure this value is greater than or equal to 0.
```

There isn't a single `if` for the form here. `CreateView` does exactly what you wrote by hand above. After saving, it goes to `get_absolute_url` of the new recipe. If a page needs something special, you override a method, as in `get_queryset`. And if you're fighting against the class, write a function instead.

> **Try this:** add an `UpdateView` with the address `<int:pk>/edit/`. It looks almost the same as `RecipeCreate`.

## Common mistakes

### Forgetting the token

```python wrong "403"
from playground import Client, templates
from django.http import HttpResponse
from django.shortcuts import render
from django.urls import path

templates["form.html"] = '<form method="post"><input name="q"></form>'

def ask(request):
    if request.method == "POST":
        return HttpResponse("thanks")
    return render(request, "form.html")

urlpatterns = [path("", ask)]
browser = Client(enforce_csrf_checks=True)
print(browser.post("/", {"q": "tea"}).status_code)
```
```output
403
```

Put `{% csrf_token %}` in each form with `method="post"`. (The test client normally skips this check. Here we've turned it on.)

### Using the data before checking it

`form.cleaned_data` only exists after `form.is_valid()`. And `request.POST["people"]` is a text that nobody has checked. So always go through the form.

### A form without an answer

```still wrong "No return for a wrong form"
def signup(request):
    form = SignupForm(request.POST)
    if form.is_valid():
        form.save()
        return redirect("events:index")
```

If the form isn't right, this view returns nothing at all, and you get an error page. The last line has to be `return render(...)`, outside the `if`.

### Turning off the protection

If you write `{{ about|safe }}`, Django puts the text on the page as it is. If a visitor typed it, they can put scripts on your page. Only use `safe` for HTML that you've made yourself.

## Exercises

::: exercise dj-template "A price list"
Write the template `prices.html` for the list `products`. Each product has a `name` and a `price`, and appears as `<li>Tea: 2.50</li>`, always with two decimals. A product with the price 0 shows `free` instead of the price. If the list is empty, there's only `<p>sold out</p>`.

```starter
from playground import templates
from django.template.loader import render_to_string

templates["prices.html"] = "{% for p in products %}{{ p.name }}{% endfor %}"

print(render_to_string("prices.html", {"products": [{"name": "Tea", "price": 2.5}]}))
```
hint: The filter `floatformat:2` gives two decimals.
hint: `{% if p.price %}...{% else %}free{% endif %}`, and `{% empty %}` for the empty list.
```solution
from playground import templates
from django.template.loader import render_to_string

templates["prices.html"] = "{% for p in products %}<li>{{ p.name }}: {% if p.price %}{{ p.price|floatformat:2 }}{% else %}free{% endif %}</li>{% empty %}<p>sold out</p>{% endfor %}"

print(render_to_string("prices.html", {"products": [{"name": "Tea", "price": 2.5}]}))
```

```tests
def _show(*products):
    return "".join(_l.strip() for _l in render_to_string("prices.html", {"products": [{"name": n, "price": p} for n, p in products]}).splitlines())
# Two products
assert _show(("Tea", 2.5), ("Pie", 4)) == "<li>Tea: 2.50</li><li>Pie: 4.00</li>", f"I got {_show(('Tea', 2.5), ('Pie', 4))}"
# Free
assert _show(("Water", 0)) == "<li>Water: free</li>", f"I got {_show(('Water', 0))}"
# Nothing
assert _show() == "<p>sold out</p>", f"For an empty list I got {_show()!r}"
# Names are made safe
assert "&lt;b&gt;" in _show(("<b>", 1)), "The name should be made safe. Don't use |safe."
```
```wrong
from playground import templates
from django.template.loader import render_to_string

templates["prices.html"] = "{% for p in products %}<li>{{ p.name }}: {{ p.price|floatformat:2 }}</li>{% empty %}<p>sold out</p>{% endfor %}"
```
:::

::: exercise dj-form "Check a new password"
Write the form `PasswordForm` with the fields `name`, `password` and `again`. The password has at least 8 characters, and the name may not appear in it (whatever the capitals). If the two passwords aren't the same, there's a message `The passwords are different.` for the whole form.

```starter
import playground
from django import forms

class PasswordForm(forms.Form):
    name = forms.CharField()

form = PasswordForm({"name": "Ana", "password": "tea time 42", "again": "tea time 42"})
print(form.is_valid(), form.errors.as_text())
```
hint: `forms.CharField(min_length=8)`
hint: `clean(self)` runs after all the fields. Use `self.cleaned_data.get(...)`, because a field that was wrong isn't in it.
hint: `self.add_error("password", "...")` puts a message at a field, and `raise forms.ValidationError(...)` at the whole form.
```solution
import playground
from django import forms

class PasswordForm(forms.Form):
    name = forms.CharField()
    password = forms.CharField(min_length=8, widget=forms.PasswordInput)
    again = forms.CharField(widget=forms.PasswordInput)

    def clean(self):
        data = super().clean()
        name, password = data.get("name"), data.get("password")
        if name and password and name.lower() in password.lower():
            self.add_error("password", "Don't use your name in the password.")
        if password and password != data.get("again"):
            raise forms.ValidationError("The passwords are different.")
        return data

form = PasswordForm({"name": "Ana", "password": "tea time 42", "again": "tea time 42"})
print(form.is_valid(), form.errors.as_text())
```

```tests
def _form(name="Ana", password="tea time 42", again=None):
    return PasswordForm({"name": name, "password": password, "again": password if again is None else again})
# A good one
assert _form().is_valid(), f"This should be fine: {_form().errors.as_text()}"
# Too short
assert "password" in _form(password="tea").errors, "'tea' is too short."
# With the name in it
assert not _form(password="xxANAxx1234").is_valid(), "The name is in the password, only with capitals."
# Different
_f = _form(again="tea time 43")
assert not _f.is_valid() and "The passwords are different." in _f.non_field_errors(), f"For two different passwords I got {_f.errors.as_text()!r}."
# Something is missing
assert not PasswordForm({}).is_valid() and "name" in PasswordForm({}).errors, "An empty form shouldn't stop the program."
```
```wrong
import playground
from django import forms

class PasswordForm(forms.Form):
    name = forms.CharField()
    password = forms.CharField(min_length=8)
    again = forms.CharField()

    def clean(self):
        data = super().clean()
        if data["name"].lower() in data["password"].lower():
            self.add_error("password", "Don't use your name in the password.")
        if data["password"] != data["again"]:
            raise forms.ValidationError("The passwords are different.")
        return data
```
:::

::: exercise dj-guestbook "A guest book"
Finish the view `book`. With GET, it shows the template with the messages, newest first, and an empty form. With POST, it saves the message and goes back to the page with a redirect. If the form isn't right, it shows the page again, with the errors, and with what the visitor typed. The model, the form and the template are there already.

```starter
from playground import Client, make_tables, templates
from django import forms
from django.db import models
from django.shortcuts import redirect, render
from django.urls import path

class Message(models.Model):
    name = models.CharField(max_length=20)
    text = models.CharField(max_length=100)

class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ["name", "text"]

templates["book.html"] = """{% for m in messages_so_far %}<p>{{ m.name }}: {{ m.text }}</p>{% endfor %}
<form method="post">{% csrf_token %}{{ form.as_p }}<button>Send</button></form>"""

def book(request):
    return render(request, "book.html")

urlpatterns = [path("", book, name="book")]
make_tables(Message)

browser = Client()
browser.post("/", {"name": "Ana", "text": "Nice club!"})
print(browser.get("/").text)
```
hint: `form = MessageForm(request.POST or None)`
hint: `Message.objects.order_by("-pk")` gives the newest first.
```solution
from playground import Client, make_tables, templates
from django import forms
from django.db import models
from django.shortcuts import redirect, render
from django.urls import path

class Message(models.Model):
    name = models.CharField(max_length=20)
    text = models.CharField(max_length=100)

class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ["name", "text"]

templates["book.html"] = """{% for m in messages_so_far %}<p>{{ m.name }}: {{ m.text }}</p>{% endfor %}
<form method="post">{% csrf_token %}{{ form.as_p }}<button>Send</button></form>"""

def book(request):
    form = MessageForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("book")
    return render(request, "book.html", {"form": form, "messages_so_far": Message.objects.order_by("-pk")})

urlpatterns = [path("", book, name="book")]
make_tables(Message)

browser = Client()
browser.post("/", {"name": "Ana", "text": "Nice club!"})
print(browser.get("/").text)
```

```tests
Message.objects.all().delete()
_c = Client(raise_request_exception=False)
# The empty page has a form
assert 'name="text"' in _c.get("/").text, "The page doesn't show the form."
assert "errorlist" not in _c.get("/").text, "The first time, there shouldn't be any errors in the form."
# Saving, with a redirect
_r = _c.post("/", {"name": "Ana", "text": "one"})
assert _r.status_code == 302, f"After saving I got status {_r.status_code}, not a redirect."
_c.post("/", {"name": "Bo", "text": "two"})
# Newest first
_t = _c.get("/").text
assert "Bo: two" in _t and _t.index("Bo: two") < _t.index("Ana: one"), "The newest message should be at the top."
# A wrong form
_r = _c.post("/", {"name": "Cleo", "text": ""})
assert _r.status_code == 200 and "errorlist" in _r.text, "Without a text, the page should come again, with the errors."
assert 'value="Cleo"' in _r.text, "What the visitor typed should still be in the form."
assert Message.objects.count() == 2, "A wrong form shouldn't be saved."
```
```wrong
from playground import Client, make_tables, templates
from django import forms
from django.db import models
from django.shortcuts import redirect, render
from django.urls import path

class Message(models.Model):
    name = models.CharField(max_length=20)
    text = models.CharField(max_length=100)

class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ["name", "text"]

templates["book.html"] = """{% for m in messages_so_far %}<p>{{ m.name }}: {{ m.text }}</p>{% endfor %}
<form method="post">{% csrf_token %}{{ form.as_p }}<button>Send</button></form>"""

def book(request):
    form = MessageForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect("book")
    return render(request, "book.html", {"form": MessageForm(), "messages_so_far": Message.objects.order_by("-pk")})

urlpatterns = [path("", book, name="book")]
make_tables(Message)
```
:::

## Quiz

```quiz
? What does `ModelForm` save you?
- Writing the HTML of the whole page :: Only that of the fields.
+ Writing the fields a second time, checking them, and saving them :: It takes all that from the model.
- The migration :: You still have to do that when the model changes.

? A template says `{{ event.titel }}`, and the model has `title`. What do you see?
- An error page :: Templates are very forgiving here.
+ Nothing at all in that place :: So check your spelling if something is missing.
- The word `event.titel` :: It becomes an empty text.

? Why a redirect after saving?
- It's faster :: It's an extra request.
+ Otherwise the browser sends the form again if someone reloads the page :: And then there are two signups.
- Django requires it :: It doesn't, but nearly everybody does it.
```
