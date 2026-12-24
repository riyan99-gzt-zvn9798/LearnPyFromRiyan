---
id: 10.3
title: Flask: templates and forms
summary: Keep your HTML in files, and deal with what people send you.
before: your first Flask app (lesson 10.2)
related: 10.1, 10.2, 10.4, 10.5, 10.13
source: FL002 | Flask Documentation | Pallets | Quickstart (HTML Escaping), and Templates | https://flask.palletsprojects.com/en/stable/templating/
source: FL004 | The Flask Mega-Tutorial | Miguel Grinberg | Part II: Templates, and Part III: Web Forms | https://blog.miguelgrinberg.com/post/the-flask-mega-tutorial-part-ii-templates
---

## What it is and when to use it

HTML inside Python strings soon becomes a mess. A **template** is an HTML file with holes in it. Your function fills the holes. Flask uses **Jinja** for that. Your Python decides *what* to show, and the template *how*.

The other half of this lesson is about **forms**: how visitors send something back. There's a fixed order for that, and it's always the same:

1. GET: show the empty form.
2. POST: check what was sent.
3. Something wrong? Show the form again, with what was typed, and the messages.
4. All fine? Save it, and **redirect**.

## The syntax

### In the template

Flask looks for templates in the folder `templates`, next to your program.

| You write | It does |
|---|---|
| `{{ name }}` | shows a value, escaped |
| `{{ price * 2 }}` | works something out |
| `{{ name\|upper }}` | a **filter**: changes how it's shown |
| `{% if paid %} ... {% endif %}` | shows it only if ... |
| `{% for x in items %} ... {% endfor %}` | repeats |
| `{% extends "base.html" %}` | starts from another template |
| `{% block content %}{% endblock %}` | a hole that another template fills |
| `{# note #}` | a note that nobody sees |

Handy filters: `length`, `title`, `default("?")`, `join(", ")`, `round(2)`. In `{{ order.price }}`, the dot also works for a dictionary.

### In your program

```syntax
from flask import redirect, render_template, request, url_for

@app.route("/order", methods=["GET", "POST"])
def order():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        if name:
            return redirect(url_for("thanks"), 303)
    return render_template("order.html", name=name)
---
methods=["GET", "POST"] :: Without this, only GET is allowed.
request.method == "POST" :: Someone pressed the button.
request.form.get("name", "") :: What was typed in the field with `name="name"`. It's always text.
return redirect(url_for("thanks"), 303) :: Go to another page, with a GET.
render_template("order.html", name=name) :: Fills the template. What you pass here can be used there.
```

## Examples

```given templates/base.html "The frame for all pages"
<!doctype html>
<title>{% block title %}Tea shop{% endblock %}</title>
<nav><a href="{{ url_for('menu') }}">Menu</a></nav>
{% block content %}{% endblock %}
```

```given templates/menu.html "One page"
{% extends "base.html" %}
{% block title %}Menu{% endblock %}
{% block content -%}
<ul>
{%- for tea in teas %}
  <li>{{ tea.name|title }}: {{ "%.2f"|format(tea.price) }}{% if tea.new %} <b>new!</b>{% endif %}</li>
{%- else %}
  <li>Nothing today.</li>
{%- endfor %}
</ul>
{%- endblock %}
```

```given templates/order.html "A form"
{% extends "base.html" %}
{% block content -%}
<form method="post">
  <label>Name <input name="name" value="{{ values.name }}"></label>
  {%- if errors.name %} <em>{{ errors.name }}</em>{% endif %}
  <label>Cups <input name="cups" value="{{ values.cups }}"></label>
  {%- if errors.cups %} <em>{{ errors.cups }}</em>{% endif %}
  <button>Order</button>
</form>
{%- endblock %}
```

### Fill a template

```python "A menu"
from flask import Flask, render_template

app = Flask(__name__)

@app.get("/")
def menu():
    teas = [{"name": "green tea", "price": 2.5}, {"name": "mint", "price": 3, "new": True}]
    return render_template("menu.html", teas=teas)

print(app.test_client().get("/").text)
```
```output
<!doctype html>
<title>Menu</title>
<nav><a href="/">Menu</a></nav>
<ul>
  <li>Green Tea: 2.50</li>
  <li>Mint: 3.00 <b>new!</b></li>
</ul>
```

`menu.html` only says what's different: a title and the content. The rest comes from `base.html`. If you want another menu on all pages, you change one file. (The dashes in `{%-` take away empty lines. You can leave them out.)

### Escaping happens by itself

```python "Someone called <b>"
from flask import Flask, render_template_string

app = Flask(__name__)

@app.get("/hello/<name>")
def hello(name):
    return render_template_string("<p>Hello, {{ name }}</p>", name=name)

print(app.test_client().get("/hello/<b>Bo").text)
```
```output
<p>Hello, &lt;b&gt;Bo</p>
```

In a template, everything between `{{ }}` is escaped. So visitors can't put HTML on your page. There's a filter `|safe` that switches this off. Only use it for HTML that you've made yourself.

### A form, with checks

```python "The four steps"
from flask import Flask, redirect, render_template, render_template_string, request, url_for

app = Flask(__name__)
orders = []

@app.get("/menu")
def menu():
    return "menu"

def check(form):
    """Returns (clean values, errors)."""
    values = {"name": form.get("name", "").strip(), "cups": form.get("cups", "").strip()}
    errors = {}
    if not values["name"]:
        errors["name"] = "Who is it for?"
    if not values["cups"].isdigit() or not 1 <= int(values["cups"]) <= 10:
        errors["cups"] = "A number from 1 to 10"
    return values, errors

@app.route("/order", methods=["GET", "POST"])
def order():
    values, errors = {"name": "", "cups": "1"}, {}
    if request.method == "POST":
        values, errors = check(request.form)
        if not errors:
            orders.append((values["name"], int(values["cups"])))
            return redirect(url_for("thanks"), 303)
    return render_template("order.html", values=values, errors=errors)

@app.get("/thanks")
def thanks():
    name, cups = orders[-1]
    return render_template_string("{{ cups }} for {{ name }}", cups=cups, name=name)

browser = app.test_client()
bad = browser.post("/order", data={"name": "Ana", "cups": "many"})
print(bad.status_code)
print("\n".join(line for line in bad.text.splitlines() if "label" in line))

good = browser.post("/order", data={"name": "Ana", "cups": "2"})
print(good.status_code, good.headers["Location"])
print(browser.get(good.headers["Location"]).text)
```
```output
200
  <label>Name <input name="name" value="Ana"></label>
  <label>Cups <input name="cups" value="many"></label> <em>A number from 1 to 10</em>
303 /thanks
2 for Ana
```

After a mistake, "Ana" is still there, and only the wrong field has a message. That's the difference between a pleasant form and an annoying one.

### A realistic one: a message after a redirect

```python "flash"
from flask import Flask, flash, redirect, render_template_string, request, url_for

app = Flask(__name__)
app.secret_key = "only for this example"
todo = ["call Bo"]

PAGE = """
{%- for text in get_flashed_messages() %}<p class="message">{{ text }}</p>
{% endfor -%}
<ol>{% for item in todo %}<li>{{ item }}</li>{% endfor %}</ol>
"""

@app.get("/")
def show():
    return render_template_string(PAGE, todo=todo)

@app.post("/add")
def add():
    text = request.form.get("text", "").strip()
    if text:
        todo.append(text)
        flash(f"Added: {text}")
    else:
        flash("Type something first")
    return redirect(url_for("show"), 303)

browser = app.test_client()
for text in ["buy <tea>", " "]:
    print(browser.post("/add", data={"text": text}, follow_redirects=True).text)
print(browser.get("/").text)
```
```output
<p class="message">Added: buy &lt;tea&gt;</p>
<ol><li>call Bo</li><li>buy &lt;tea&gt;</li></ol>
<p class="message">Type something first</p>
<ol><li>call Bo</li><li>buy &lt;tea&gt;</li></ol>
<ol><li>call Bo</li><li>buy &lt;tea&gt;</li></ol>
```

After a redirect, it's a new request, and your variables are gone. `flash` keeps a message for the next page, in a signed cookie, and shows it once. That's why the app needs a `secret_key`. (In a real program, that comes from an environment variable.)

> **Try this:** give `flash` a second argument, `"error"`, and show those messages in red. `get_flashed_messages(with_categories=true)` gives pairs.

## Common mistakes

### The template can't be found

```python wrong "Where is it?"
from flask import Flask, render_template

app = Flask(__name__)
app.testing = True

@app.get("/")
def home():
    return render_template("home.html")

app.test_client().get("/")
```
```output
Traceback (most recent call last):
  File "main.py", line 10, in <module>
    app.test_client().get("/")
    ~~~~~~~~~~~~~~~~~~~~~^^^^^
  (lines inside Python's libraries left out)
  File "main.py", line 8, in home
    return render_template("home.html")
  (lines inside Python's libraries left out)
jinja2.exceptions.TemplateNotFound: home.html
```

The file must be in the folder `templates` (with an s), next to the file with `app = Flask(__name__)`.

### Checking only in the browser

`<input type="number" min="1" max="10">` is convenient for visitors. But anyone can send a request without your form. The check in Python is the real one. The one in the browser is a service.

### Forgetting `method="post"`

A form without a method uses GET. Then everything that's typed, also a password, ends up in the address.

### Too much in the template

You can do calculations in a template, and even call functions. Don't. Prepare the values in Python, where you can test them. The template only shows them.

## Exercises

::: exercise list-template "A list with a template"
Fill in `PAGE`, so that `/` shows a `<li>` for each city, with the name in capitals. If there are no cities, it shows `<p>No cities</p>`. Do it in the template, not in Python.

```starter
from flask import Flask, render_template_string

app = Flask(__name__)
cities = ["Oslo", "Lima"]

PAGE = "<p>{{ cities }}</p>"

@app.get("/")
def home():
    return render_template_string(PAGE, cities=cities)

print(app.test_client().get("/").text)
```
hint: `{% for city in cities %}<li>{{ city|upper }}</li>{% endfor %}`
hint: A loop in Jinja can have an `{% else %}`. It's shown if there was nothing to loop over.
```solution
from flask import Flask, render_template_string

app = Flask(__name__)
cities = ["Oslo", "Lima"]

PAGE = "{% for city in cities %}<li>{{ city|upper }}</li>{% else %}<p>No cities</p>{% endfor %}"

@app.get("/")
def home():
    return render_template_string(PAGE, cities=cities)

print(app.test_client().get("/").text)
```

```tests
_get = lambda: "".join(app.test_client().get("/").text.split("\n")).strip()
# Two cities
assert _get().count("<li>") == 2 and "<li>OSLO</li>" in _get() and "<li>LIMA</li>" in _get(), f"I got {_get()!r}."
assert "No cities" not in _get(), "'No cities' should only be there if there are none."
# A name with a special sign
cities[:] = ["<Paris>"]
assert "&lt;PARIS&gt;" in _get(), f"With a city called <Paris> I got {_get()!r}."
# None
cities.clear()
assert "<p>No cities</p>" in _get(), f"Without cities I got {_get()!r}."
```
```wrong
from flask import Flask, render_template_string

app = Flask(__name__)
cities = ["Oslo", "Lima"]

PAGE = "{% for city in cities %}<li>{{ city|upper|safe }}</li>{% endfor %}<p>No cities</p>"

@app.get("/")
def home():
    return render_template_string(PAGE, cities=cities)
```
:::

::: exercise form-post "A guest book"
Finish `/guests`. GET shows all messages, each in a `<p>`. POST takes the field `text`, adds it if it isn't empty, and redirects to `/guests` with status 303. An empty message isn't added.

```starter
from flask import Flask, redirect, render_template_string, request, url_for

app = Flask(__name__)
messages = ["Nice tea!"]

@app.route("/guests", methods=["GET", "POST"])
def guests():
    return "?"

print(app.test_client().get("/guests").text)
```
hint: `if request.method == "POST":` and then `request.form.get("text", "").strip()`.
hint: Use a template for showing, so that messages are escaped.
```solution
from flask import Flask, redirect, render_template_string, request, url_for

app = Flask(__name__)
messages = ["Nice tea!"]

@app.route("/guests", methods=["GET", "POST"])
def guests():
    if request.method == "POST":
        text = request.form.get("text", "").strip()
        if text:
            messages.append(text)
        return redirect(url_for("guests"), 303)
    return render_template_string("{% for text in messages %}<p>{{ text }}</p>{% endfor %}", messages=messages)

print(app.test_client().get("/guests").text)
```

```tests
_b = app.test_client()
messages[:] = ["Nice tea!"]
# Show them
assert "<p>Nice tea!</p>" in _b.get("/guests").text, f"I got {_b.get('/guests').text!r}."
# Add one, and go back with a redirect
_r = _b.post("/guests", data={"text": " Great <b>cake</b> "})
assert _r.status_code == 303 and _r.headers["Location"].endswith("/guests"), f"After a POST I got status {_r.status_code}."
assert messages == ["Nice tea!", "Great <b>cake</b>"], f"The messages are {messages}."
# Escaped on the page
assert "&lt;b&gt;" in _b.get("/guests").text, "HTML in a message should be escaped."
# Empty ones aren't added
_b.post("/guests", data={"text": "   "})
_b.post("/guests", data={})
assert len(messages) == 2, "An empty message shouldn't be added."
```
```wrong
from flask import Flask, redirect, render_template_string, request, url_for

app = Flask(__name__)
messages = ["Nice tea!"]

@app.route("/guests", methods=["GET", "POST"])
def guests():
    if request.method == "POST":
        messages.append(request.form["text"])
    return "".join(f"<p>{text}</p>" for text in messages)
```
:::

::: exercise check-booking "Check a booking"
Write `check(form)`, without Flask. `form` is a dictionary with texts. Return `(values, errors)`: `name` can't be empty, `email` must have something before and after one `@`, and `people` is a whole number from 1 to 8. `values` holds the clean values, with `people` as a number if it's right.

```starter
def check(form):
    return form, {}

print(check({"name": " Ana ", "email": "ana@example.com", "people": "2"}))
```
hint: Clean everything first with `form.get(..., "").strip()`.
hint: `before, sign, after = email.partition("@")`
```solution
def check(form):
    values = {field: form.get(field, "").strip() for field in ("name", "email", "people")}
    errors = {}
    if not values["name"]:
        errors["name"] = "Fill in your name"
    before, _, after = values["email"].partition("@")
    if not before or not after or "@" in after:
        errors["email"] = "This isn't an email address"
    if values["people"].isdigit() and 1 <= int(values["people"]) <= 8:
        values["people"] = int(values["people"])
    else:
        errors["people"] = "From 1 to 8 people"
    return values, errors

print(check({"name": " Ana ", "email": "ana@example.com", "people": "2"}))
```

```tests
# All fine
assert check({"name": " Ana ", "email": " ana@example.com", "people": "2"}) == ({"name": "Ana", "email": "ana@example.com", "people": 2}, {}), f"I got {check({'name': ' Ana ', 'email': ' ana@example.com', 'people': '2'})}."
# Everything wrong
_v, _e = check({"name": " ", "email": "ana", "people": "many"})
assert set(_e) == {"name", "email", "people"}, f"The errors are {_e}."
assert _v["people"] == "many", "Keep what was typed, so that you can show it again."
# Fields that aren't there at all
assert set(check({})[1]) == {"name", "email", "people"}, "Someone can also send a form without any fields."
# The edges
assert "people" in check({"people": "9"})[1] and "people" in check({"people": "0"})[1] and "people" not in check({"people": "8"})[1]
assert "email" in check({"email": "@x"})[1] and "email" in check({"email": "a@"})[1] and "email" in check({"email": "a@b@c"})[1]
```
```wrong
def check(form):
    values = {field: form[field].strip() for field in ("name", "email", "people")}
    errors = {}
    if not values["name"]:
        errors["name"] = "empty"
    if "@" not in values["email"]:
        errors["email"] = "no @"
    if not values["people"].isdigit():
        errors["people"] = "not a number"
    else:
        values["people"] = int(values["people"])
    return values, errors
```
:::

## Quiz

```quiz
? What does `{{ name }}` do with `<b>Bo</b>`?
- It shows Bo in bold :: Then visitors could put any HTML on your page.
+ It shows the text literally, with the signs :: Jinja escapes everything between `{{ }}`.
- It gives an error :: Nothing goes wrong.

? A form comes in with a mistake. What do you do?
- Redirect to an empty form :: Then everything that was typed is gone.
+ Show the form again, with what was typed and a message :: No redirect in this case.
- Save it anyway :: Then there's nonsense in your data.

? Where does Flask look for `menu.html`?
- Next to your program :: Nearly: one folder deeper.
+ In the folder `templates`, next to your program :: With an s at the end.
- On the internet :: It's a file of your own.
```
