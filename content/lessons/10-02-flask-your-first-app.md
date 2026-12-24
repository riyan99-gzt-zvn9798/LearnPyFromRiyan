---
id: 10.2
title: Flask: your first app
summary: Connect addresses to functions, and see your own website in the browser.
before: how the web works (lesson 10.1), decorators (lesson 6.5) and virtual environments (lesson 4.10)
related: 4.10, 6.5, 10.1, 10.3, 10.7
source: FL002 | Flask Documentation | Pallets | Quickstart | https://flask.palletsprojects.com/en/stable/quickstart/
source: FL004 | The Flask Mega-Tutorial | Miguel Grinberg | Part I: Hello, World! | https://blog.miguelgrinberg.com/post/the-flask-mega-tutorial-part-i-hello-world
---

## What it is and when to use it

**Flask** is a small framework for websites. You write a function for each page, and put the address above it. Flask reads the request, calls the right function, and turns what you return into a response.

It does little by itself, and that's what people like about it. For a database, or for users, you choose your own tools. That makes it good for learning, for small sites, and for a web page around something that you've already made.

How does it compare?

- **Flask**: small and free. You put it together yourself. Lessons 10.2 to 10.6.
- **FastAPI**: for services that send JSON, with checking of data and documentation for free. Lessons 10.7 to 10.10.
- **Django**: everything included: database, users, an admin site. For larger sites. Lessons 10.11 to 10.14.

### Run it on your own computer

In your virtual environment: `python -m pip install flask`. Put your code in `app.py`, and then:

- `python -m flask --app app run --debug`
- open `http://127.0.0.1:5000`
- stop it with Ctrl+C

With `--debug`, the server starts again each time you save, and you see errors in the browser. **Never use `--debug` for a site that others can reach.** Its error page lets visitors run code.

In the code boxes on this page, no server is needed. Flask has a **test client**, which acts as a browser. You'll use it for tests, too.

## The syntax

```syntax
from flask import Flask, abort, request, url_for

app = Flask(__name__)

@app.route("/tea/<int:number>")
def tea(number):
    size = request.args.get("size", "small")
    if number > 100:
        abort(404)
    return f"<h1>Tea {number}, {size}</h1>"
---
app = Flask(__name__) :: Your app. `__name__` tells Flask where to look for your files.
@app.route("/tea/<int:number>") :: The function below belongs to this address. `<int:number>` is a part that changes, and has to be a whole number.
request.args.get("size", "small") :: From the query: `/tea/3?size=large`.
abort(404) :: Stop here, with this status.
return f"<h1>Tea {number}, {size}</h1>" :: The page. Status 200 is the default.
```

### What can you return?

| You return | The visitor gets |
|---|---|
| a text | that HTML, with status 200 |
| a dictionary or a list | JSON |
| `"Saved", 201` | another status |
| `redirect(url_for("tea", number=3))` | "look over there" |
| `render_template("tea.html")` | a page from a file (next lesson) |

`url_for("tea", number=3)` gives the address of the function `tea`: `/tea/3`. If you change the address later, all the links still work.

## Examples

### Two pages

```python "Hello, web"
from flask import Flask

app = Flask(__name__)

@app.route("/")
def home():
    return "<h1>The tea shop</h1><p><a href='/about'>About us</a></p>"

@app.route("/about")
def about():
    return "<h1>About us</h1>"

browser = app.test_client()
for address in ["/", "/about", "/cake"]:
    reply = browser.get(address)
    print(reply.status_code, reply.text.splitlines()[0])
```
```output
200 <h1>The tea shop</h1><p><a href='/about'>About us</a></p>
200 <h1>About us</h1>
404 <!doctype html>
```

For an address that doesn't exist, Flask makes a 404 page by itself.

### Parts of the address

```python "One function, many pages"
from flask import Flask, abort, request, url_for

app = Flask(__name__)
TEAS = {1: "Green", 2: "Mint", 3: "Ginger"}

@app.route("/tea")
def teas():
    links = [f"<li><a href='{url_for('tea', number=n)}'>{name}</a></li>" for n, name in TEAS.items()]
    return "<ul>" + "".join(links) + "</ul>"

@app.route("/tea/<int:number>")
def tea(number):
    if number not in TEAS:
        abort(404)
    cups = request.args.get("cups", 1, type=int)
    return f"{cups} x {TEAS[number]}"

browser = app.test_client()
print(browser.get("/tea").text)
for address in ["/tea/2", "/tea/2?cups=3", "/tea/2?cups=many", "/tea/9", "/tea/green"]:
    reply = browser.get(address)
    print(f"{address:18} {reply.status_code} {reply.text if reply.status_code == 200 else ''}".rstrip())
```
```output
<ul><li><a href='/tea/1'>Green</a></li><li><a href='/tea/2'>Mint</a></li><li><a href='/tea/3'>Ginger</a></li></ul>
/tea/2             200 1 x Mint
/tea/2?cups=3      200 3 x Mint
/tea/2?cups=many   200 1 x Mint
/tea/9             404
/tea/green         404
```

`type=int` makes a number of the text. If that fails, you get the default value. And `/tea/green` doesn't fit `<int:number>`, so it's a 404 without your function being called.

### JSON

```python "For apps instead of people"
from flask import Flask, request

app = Flask(__name__)
notes = ["call Bo"]

@app.get("/api/notes")
def read():
    return {"notes": notes, "count": len(notes)}

@app.post("/api/notes")
def add():
    data = request.get_json(silent=True) or {}
    if not data.get("text"):
        return {"error": "text is missing"}, 400
    notes.append(data["text"])
    return {"added": data["text"]}, 201

browser = app.test_client()
print(browser.post("/api/notes", json={"text": "buy tea"}).json)
print(browser.get("/api/notes").json)
bad = browser.post("/api/notes", json={"txt": "oops"})
print(bad.status_code, bad.json)
```
```output
{'added': 'buy tea'}
{'count': 2, 'notes': ['call Bo', 'buy tea']}
400 {'error': 'text is missing'}
```

`@app.get` and `@app.post` are short for `@app.route(..., methods=["GET"])` and so on. Two functions can have the same address with different methods.

### A realistic one: your own error pages, and something for every request

```python "Around all pages"
from flask import Flask, render_template_string, request

app = Flask(__name__)
visits = {}

@app.before_request
def count():
    visits[request.path] = visits.get(request.path, 0) + 1

@app.after_request
def add_header(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response

@app.errorhandler(404)
def not_found(error):
    return render_template_string("<h1>Nothing here</h1><p>We don't have {{ path }}.</p>", path=request.path), 404

@app.errorhandler(ZeroDivisionError)
def oops(error):
    return "<h1>Something went wrong</h1><p>We've been told about it.</p>", 500

@app.get("/")
def home():
    return "Welcome"

@app.get("/share/<int:people>")
def share(people):
    return f"{100 / people:.2f} each"

browser = app.test_client()
for address in ["/", "/share/4", "/share/0", "/cola"]:
    reply = browser.get(address)
    print(reply.status_code, reply.text)
print(visits, reply.headers["X-Content-Type-Options"])
```
```output
200 Welcome
200 25.00 each
500 <h1>Something went wrong</h1><p>We've been told about it.</p>
404 <h1>Nothing here</h1><p>We don't have /cola.</p>
{'/': 1, '/share/4': 1, '/share/0': 1, '/cola': 1} nosniff
```

Visitors see a friendly page, and not your traceback. `render_template_string` puts values in a text, and escapes them. In the next lesson, that text moves to a file.

> **Try this:** let `/share/0` give a 400 with an explanation, instead of a 500. Which of the two is right, and why?

## Common mistakes

### An f-string with something from a visitor

```python wrong "Hello, script"
from flask import Flask

app = Flask(__name__)

@app.get("/hello/<name>")
def hello(name):
    return f"Hello, {name}"

print(app.test_client().get("/hello/<b>Bo").text)
```
```output
Hello, <b>Bo
```

The visitor decides here what's on your page. That's XSS, from [[10.1|lesson 10.1]]. Use a template, or `escape`:

```python fixed "Only text"
from flask import Flask
from markupsafe import escape

app = Flask(__name__)

@app.get("/hello/<name>")
def hello(name):
    return f"Hello, {escape(name)}"

print(app.test_client().get("/hello/<b>Bo").text)
```
```output
Hello, &lt;b&gt;Bo
```

### Returning nothing

```python wrong "Forgot the return"
from flask import Flask

app = Flask(__name__)
app.testing = True              # show errors here, instead of a page with status 500

@app.get("/")
def home():
    "<h1>Welcome</h1>"

app.test_client().get("/")
```
```output
Traceback (most recent call last):
  File "main.py", line 10, in <module>
    app.test_client().get("/")
    ~~~~~~~~~~~~~~~~~~~~~^^^^^
  (lines inside Python's libraries left out)
TypeError: The view function for 'home' did not return a valid response. The function either returned None or ended without a return statement.
```

Flask says it literally: the function returned `None`, or ended without a return.

### Two functions with the same name

Flask uses the name of the function for `url_for`. A second `def home():` gives "View function mapping is overwriting an existing endpoint function". Give each its own name.

### Data in a variable

`notes = []` in your program is empty again after a restart. And a real server runs your app several times, side by side, each with its own list. Use a database: [[10.4|lesson 10.4]].

## Exercises

::: exercise first-routes "Two addresses"
Make an `app` with two pages. `/` gives the text `Home`, and `/double/<number>` gives twice the number, such as `14` for `/double/7`.

```starter
from flask import Flask

app = Flask(__name__)

@app.get("/")
def home():
    return "?"

print(app.test_client().get("/").text)
```
hint: `@app.get("/double/<int:number>")`
hint: Flask wants a text back, not a number: `str(number * 2)`.
```solution
from flask import Flask

app = Flask(__name__)

@app.get("/")
def home():
    return "Home"

@app.get("/double/<int:number>")
def double(number):
    return str(number * 2)

print(app.test_client().get("/double/7").text)
```

```tests
_b = app.test_client()
# Home
assert _b.get("/").text == "Home", f"/ gives {_b.get('/').text!r}."
# Double
assert _b.get("/double/7").text == "14", f"/double/7 gives {_b.get('/double/7').status_code} {_b.get('/double/7').text[:60]!r}."
# Something that isn't a number
assert _b.get("/double/tea").status_code == 404, "/double/tea should give a 404. Use <int:number>."
```
```wrong
from flask import Flask

app = Flask(__name__)

@app.get("/")
def home():
    return "Home"

@app.get("/double/<number>")
def double(number):
    return number * 2
```
:::

::: exercise search-page "Search"
Make the address `/search`. With `/search?q=co`, it returns JSON: a dictionary `{"results": [...]}` with all the products that contain that text, whatever the capitals. Without `q`, or with an empty one, return `{"error": "q is missing"}` with status 400.

```starter
from flask import Flask, request

app = Flask(__name__)
PRODUCTS = ["Coffee", "Tea", "Cola", "Cocoa"]

@app.get("/search")
def search():
    return {"results": PRODUCTS}

print(app.test_client().get("/search?q=co").json)
```
hint: `request.args.get("q", "")` gives the text, or an empty one.
hint: A dictionary with another status: `return {...}, 400`.
```solution
from flask import Flask, request

app = Flask(__name__)
PRODUCTS = ["Coffee", "Tea", "Cola", "Cocoa"]

@app.get("/search")
def search():
    wanted = request.args.get("q", "").strip().lower()
    if not wanted:
        return {"error": "q is missing"}, 400
    return {"results": [name for name in PRODUCTS if wanted in name.lower()]}

print(app.test_client().get("/search?q=co").json)
```

```tests
_b = app.test_client()
# Three of the four
assert _b.get("/search?q=co").json == {"results": ["Coffee", "Cola", "Cocoa"]}, f"For q=co I got {_b.get('/search?q=co').json}."
# Capitals don't matter
assert _b.get("/search?q=TEA").json == {"results": ["Tea"]}, f"For q=TEA I got {_b.get('/search?q=TEA').json}."
# Without q
for _a in ["/search", "/search?q="]:
    _r = _b.get(_a)
    assert _r.status_code == 400 and _r.json == {"error": "q is missing"}, f"{_a} gives {_r.status_code} {_r.json}."
# Nothing found isn't an error
assert _b.get("/search?q=zz").status_code == 200 and _b.get("/search?q=zz").json == {"results": []}
```
```wrong
from flask import Flask, request

app = Flask(__name__)
PRODUCTS = ["Coffee", "Tea", "Cola", "Cocoa"]

@app.get("/search")
def search():
    wanted = request.args.get("q")
    if wanted is None:
        return {"error": "q is missing"}, 400
    return {"results": [name for name in PRODUCTS if wanted in name.lower()]}
```
:::

::: exercise link-with-url-for "Links that keep working"
Make the pages `/city/<name>` (function `city`, returns the name) and `/cities` (returns a text with the addresses of all cities, separated by spaces). Make the addresses with `url_for`.

```starter
from flask import Flask, url_for

app = Flask(__name__)
CITIES = ["Oslo", "New York"]

@app.get("/city/<name>")
def city(name):
    return name

@app.get("/cities")
def cities():
    return " ".join("/city/" + name for name in CITIES)

print(app.test_client().get("/cities").text)
```
hint: `url_for("city", name="Oslo")` gives `/city/Oslo`.
```solution
from flask import Flask, url_for

app = Flask(__name__)
CITIES = ["Oslo", "New York"]

@app.get("/city/<name>")
def city(name):
    return name

@app.get("/cities")
def cities():
    return " ".join(url_for("city", name=name) for name in CITIES)

print(app.test_client().get("/cities").text)
```
`url_for` also changes the space into `%20`. Without that, the link to New York wouldn't work.

```tests
_b = app.test_client()
_links = _b.get("/cities").text.split()
# One link for each city
assert len(_links) == 2, f"There are {len(_links)} parts: {_links}. A space in an address has to become %20."
# The links work
assert [_b.get(_l).text for _l in _links] == ["Oslo", "New York"], f"The links lead to {[_b.get(_l).text[:20] for _l in _links]}."
# Made with url_for
assert "url_for(" in _source, "Make the addresses with url_for."
```
```wrong
from flask import Flask, url_for

app = Flask(__name__)
CITIES = ["Oslo", "New York"]

@app.get("/city/<name>")
def city(name):
    return name

@app.get("/cities")
def cities():
    return " ".join("/city/" + name.replace(" ", "") for name in CITIES)
```
:::

## Quiz

```quiz
? What does `@app.route("/tea")` do?
- It opens the page in your browser :: You do that yourself.
+ It tells Flask to call the function below for requests to `/tea` :: Flask keeps a list of addresses and functions.
- It makes a file called `tea` :: There are no files involved.

? What does the visitor of `/data` get?
| from flask import Flask
| app = Flask(__name__)
|
| @app.get("/data")
| def data():
|     return {"ok": True}
|
| reply = app.test_client().get("/data")
| print(reply.content_type)
- `text/html; charset=utf-8` :: That's for a text.
+ `application/json` :: Flask makes JSON of a dictionary.
- `text/plain` :: Only if you ask for that.

? Why do you never use `--debug` on a public site?
- It's slower :: That isn't the point.
+ The error page lets visitors run Python code on your server :: And it shows your code to everyone.
- It doesn't work there :: It does, unfortunately.
```
