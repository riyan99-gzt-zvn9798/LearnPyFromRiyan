---
id: 10.6
title: Flask: structure and tests
summary: Divide a growing app over files, and test it without a browser.
before: Flask (lessons 10.2 to 10.5), packages (lesson 4.9) and pytest (lessons 7.9 and 7.10)
related: 4.9, 7.10, 7.13, 10.2, 10.15
source: FL002 | Flask Documentation | Pallets | Application Setup, Blueprints and Views, and Testing Flask Applications | https://flask.palletsprojects.com/en/stable/testing/
source: FL004 | The Flask Mega-Tutorial | Miguel Grinberg | Part XV: A Better Application Structure | https://blog.miguelgrinberg.com/post/the-flask-mega-tutorial-part-xv-a-better-application-structure
---

## What it is and when to use it

One file with ten pages is fine. With fifty, you're always scrolling, and two people can't work on it at the same time. And how do you test an app that opens the real database as soon as you import it?

Flask has two answers:

- An **application factory**: a function `create_app()` that makes the app. For a test you make another one, with other settings.
- **Blueprints**: a group of pages that belong together, in a file of their own. The factory puts them together.

Use them as soon as your app has more than one subject, or as soon as you write tests. So: nearly always.

## The syntax

### The factory

```syntax
def create_app(config=None):
    app = Flask(__name__)
    app.config.from_mapping(DATABASE="shop.db", SECRET_KEY="dev")
    app.config.from_prefixed_env()
    app.config.update(config or {})
    app.register_blueprint(orders.bp)
    return app
---
def create_app(config=None): :: Everything happens in a function. Importing the file does nothing yet.
app.config.from_mapping( :: The normal settings.
app.config.from_prefixed_env() :: Settings from outside: the environment variable `FLASK_SECRET_KEY` replaces `SECRET_KEY`.
app.config.update(config or {}) :: And a test can pass its own.
app.register_blueprint(orders.bp) :: Adds a group of pages.
```

### A blueprint

```syntax
from flask import Blueprint, current_app

bp = Blueprint("orders", __name__, url_prefix="/orders")

@bp.get("/<int:number>")
def show(number):
    ...
---
Blueprint("orders", __name__, url_prefix="/orders") :: A group called `orders`. All its addresses begin with `/orders`.
@bp.get("/<int:number>") :: As with `app`, but for this group. The address becomes `/orders/7`.
current_app :: The app that's running now. You need it for `current_app.config`, because this file doesn't know `app`.
```

In `url_for`, you put the name of the blueprint in front: `url_for("orders.show", number=7)`.

### How a project looks

```still "The folders"
shop/
    pyproject.toml
    shop/
        __init__.py          create_app
        db.py                the database
        orders.py            a blueprint
        accounts.py          another one
        templates/
            base.html
            orders/show.html
    tests/
        conftest.py          fixtures for all the tests
        test_orders.py
```

You start it with `python -m flask --app shop run --debug`. Flask finds `create_app` by itself.

## Examples

```given shop/__init__.py "The factory"
from flask import Flask

from . import db, orders


def create_app(config=None):
    app = Flask(__name__)
    app.config.from_mapping(DATABASE="shop.db", SECRET_KEY="dev")
    app.config.update(config or {})

    db.init_app(app)
    app.register_blueprint(orders.bp)

    @app.get("/health")
    def health():
        return {"status": "ok"}

    return app
```

```given shop/db.py "The database"
import sqlite3

from flask import current_app, g


def get_db():
    """The connection of this request. Whoever asks first, opens it."""
    db = g.get("db")
    if db is None:
        db = g.db = sqlite3.connect(current_app.config["DATABASE"])
        db.row_factory = sqlite3.Row
    return db


def close_db(error=None):
    if db := g.pop("db", None):
        db.close()


def init_app(app):
    app.teardown_appcontext(close_db)
    with app.app_context():
        with get_db() as db:
            db.execute("CREATE TABLE IF NOT EXISTS orders (id INTEGER PRIMARY KEY, product TEXT, amount INTEGER)")
```

```given shop/orders.py "A blueprint"
from flask import Blueprint, abort, request, url_for

from .db import get_db

bp = Blueprint("orders", __name__, url_prefix="/orders")


@bp.post("/")
def add():
    data = request.get_json(silent=True) or {}
    product, amount = data.get("product"), data.get("amount", 1)
    if not product or not isinstance(amount, int) or amount < 1:
        abort(400, "product and a positive amount are needed")
    with get_db() as db:
        number = db.execute("INSERT INTO orders (product, amount) VALUES (?, ?)", (product, amount)).lastrowid
    return {"id": number}, 201, {"Location": url_for("orders.show", number=number)}


@bp.get("/<int:number>")
def show(number):
    row = get_db().execute("SELECT * FROM orders WHERE id = ?", (number,)).fetchone()
    if row is None:
        abort(404)
    return dict(row)
```

### Use the app

```python "Two apps, two databases"
from shop import create_app

app = create_app({"DATABASE": "example.db"})
browser = app.test_client()

reply = browser.post("/orders/", json={"product": "tea", "amount": 3})
print(reply.status_code, reply.json, reply.headers["Location"])
print(browser.get(reply.headers["Location"]).json)

other = create_app({"DATABASE": "other.db"}).test_client()
print("in the other app:", other.get("/orders/1").status_code)
```
```output
201 {'id': 1} /orders/1
{'amount': 3, 'id': 1, 'product': 'tea'}
in the other app: 404
```

The two apps don't know each other. That's what you need for tests: each test gets an app of its own, with an empty database.

### Which addresses are there?

```python "All the routes"
from shop import create_app

app = create_app({"DATABASE": "example.db"})
for rule in sorted(app.url_map.iter_rules(), key=str):
    methods = ", ".join(sorted(rule.methods - {"HEAD", "OPTIONS"}))
    print(f"{methods:5} {rule.rule:32} {rule.endpoint}")
```
```output
GET   /health                          health
POST  /orders/                         orders.add
GET   /orders/<int:number>             orders.show
GET   /static/<path:filename>          static
```

In the terminal, `python -m flask --app shop routes` shows the same.

### Test it

```given tests/conftest.py "Fixtures for all the tests"
import pytest

from shop import create_app


@pytest.fixture
def app(tmp_path):
    return create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})


@pytest.fixture
def client(app):
    return app.test_client()
```

```given tests/test_orders.py "The tests"
import pytest


def test_health(client):
    assert client.get("/health").json == {"status": "ok"}


def test_add_and_show(client):
    reply = client.post("/orders/", json={"product": "tea", "amount": 3})
    assert reply.status_code == 201
    assert client.get(reply.headers["Location"]).json == {"id": 1, "product": "tea", "amount": 3}


def test_unknown_order(client):
    assert client.get("/orders/1").status_code == 404


@pytest.mark.parametrize("data", [{}, {"product": ""}, {"product": "tea", "amount": 0}, {"product": "tea", "amount": "2"}, None])
def test_bad_orders(client, data):
    assert client.post("/orders/", json=data).status_code == 400
```

```python "Run them"
import pytest

pytest.main(["-q", "--no-header", "tests"])
```
```output
........                                                                 [100%]
8 passed in 0.09s
```

`tmp_path` gives each test an empty folder, so `test_unknown_order` doesn't see the order of the test before it. The file `conftest.py` has a fixed name: pytest reads it by itself, and all tests can use the fixtures in it.

With pages of HTML, you test for what matters: `assert "Wrong name or password" in reply.text`. Don't compare the whole page. Then the test breaks with every change of the design.

### A realistic one: rules apart from the web

```python "Test the rules without Flask"
class SoldOut(Exception):
    """There isn't enough in stock."""

def place(stock, product, amount):
    """The rule. No request, no JSON, no status codes."""
    if stock.get(product, 0) < amount:
        raise SoldOut(product)
    stock[product] -= amount
    return stock[product]

from flask import Flask, request

def create_app(stock):
    app = Flask(__name__)

    @app.errorhandler(SoldOut)
    def sold_out(problem):
        return {"error": f"{problem} is sold out"}, 409

    @app.post("/orders")
    def order():
        data = request.get_json()
        return {"left": place(stock, data["product"], data["amount"])}, 201

    return app

# the rule on its own
assert place({"tea": 5}, "tea", 2) == 3

# and once through the web
client = create_app({"tea": 1}).test_client()
for _ in range(2):
    reply = client.post("/orders", json={"product": "tea", "amount": 1})
    print(reply.status_code, reply.json)
```
```output
201 {'left': 0}
409 {'error': 'tea is sold out'}
```

`place` is the rule of the shop. It knows nothing about the web, so you can test it with one line, and use it somewhere else too ([[7.13|lesson 7.13]]). The page only translates: JSON to arguments, and an exception to a status code.

> **Try this:** write a test for the case that the product isn't in the stock at all.

## Common mistakes

### Working outside the app

```python wrong "Which app?"
from flask import current_app

print(current_app.config["DATABASE"])
```
```output
Traceback (most recent call last):
  File "main.py", line 3, in <module>
    print(current_app.config["DATABASE"])
          ^^^^^^^^^^^^^^^^^^
  (lines inside Python's libraries left out)
RuntimeError: Working outside of application context.

This typically means that you attempted to use functionality that needed
the current application. To solve this, set up an application context
with app.app_context(). See the documentation for more information.
```

`current_app`, `g` and `request` only exist while a request is being handled. In a script or a test, you make that situation yourself: `with app.app_context():`.

### Importing in a circle

`shop/__init__.py` imports `orders.py`, and `orders.py` does `from shop import app`. But that isn't finished yet. With a factory, there's no global `app`, and the problem doesn't exist. Use `current_app`.

### Testing with the real database

If a test deletes everything, you want it to be the test's own database. Never let a test use the default settings. That's why the fixture passes a path.

## Exercises

::: exercise write-factory "Write a factory"
Write `create_app(config=None)`. The app has a setting `GREETING`, normally `"Hello"`. The page `/greet/<name>` gives the greeting and the name: `Hello Ana`. A test must be able to pass another greeting.

```starter
from flask import Flask, current_app

app = Flask(__name__)

@app.get("/greet/<name>")
def greet(name):
    return "Hello " + name
```
hint: Put everything inside the function: making the app, the settings and the page.
hint: `app.config["GREETING"]` or `current_app.config["GREETING"]`, at the moment of the request.
```solution
from flask import Flask, current_app

def create_app(config=None):
    app = Flask(__name__)
    app.config["GREETING"] = "Hello"
    app.config.update(config or {})

    @app.get("/greet/<name>")
    def greet(name):
        return f"{current_app.config['GREETING']} {name}"

    return app

print(create_app().test_client().get("/greet/Ana").text)
```

```tests
assert "create_app" in globals(), "Write a function create_app."
# The normal greeting
assert create_app().test_client().get("/greet/Ana").text == "Hello Ana"
# Another setting
_a = create_app({"GREETING": "Hi"})
assert _a.test_client().get("/greet/Bo").text == "Hi Bo", f"With GREETING=Hi I got {_a.test_client().get('/greet/Bo').text!r}."
# Two apps don't disturb each other
assert create_app().test_client().get("/greet/Cleo").text == "Hello Cleo", "The setting of one app is also used by the next."
# The setting is read at the moment of the request
_a.config["GREETING"] = "Hey"
assert _a.test_client().get("/greet/Bo").text == "Hey Bo"
```
```wrong
from flask import Flask, current_app

SETTINGS = {"GREETING": "Hello"}

def create_app(config=None):
    SETTINGS.update(config or {})
    app = Flask(__name__)
    app.config.update(SETTINGS)

    @app.get("/greet/<name>")
    def greet(name):
        return f"{current_app.config['GREETING']} {name}"

    return app
```
:::

::: exercise write-blueprint "Write a blueprint"
Make a blueprint `bp` called `teas`, with the prefix `/teas`. `/teas/` gives the JSON list `["green", "mint"]`, and `/teas/<name>` gives `{"name": ...}`, or a 404 if it isn't in the list. Then finish `create_app`.

```starter
from flask import Blueprint, Flask, abort

TEAS = ["green", "mint"]

def create_app():
    app = Flask(__name__)
    return app
```
hint: `bp = Blueprint("teas", __name__, url_prefix="/teas")`
hint: In `create_app`: `app.register_blueprint(bp)`.
```solution
from flask import Blueprint, Flask, abort

TEAS = ["green", "mint"]
bp = Blueprint("teas", __name__, url_prefix="/teas")

@bp.get("/")
def everything():
    return TEAS

@bp.get("/<name>")
def one(name):
    if name not in TEAS:
        abort(404)
    return {"name": name}

def create_app():
    app = Flask(__name__)
    app.register_blueprint(bp)
    return app

print(create_app().test_client().get("/teas/mint").json)
```

```tests
_app = create_app()
_c = _app.test_client()
# The list
assert _c.get("/teas/").json == ["green", "mint"], f"/teas/ gives {_c.get('/teas/').status_code}."
# One, and one that isn't there
assert _c.get("/teas/mint").json == {"name": "mint"} and _c.get("/teas/cola").status_code == 404
# With a blueprint
assert "teas" in _app.blueprints, "Register a blueprint with the name 'teas'."
assert bp.url_prefix == "/teas", "Give the blueprint url_prefix='/teas'."
```
```wrong
from flask import Blueprint, Flask, abort

TEAS = ["green", "mint"]
bp = Blueprint("teas", __name__)

def create_app():
    app = Flask(__name__)
    app.register_blueprint(bp)

    @app.get("/teas/")
    def everything():
        return TEAS

    @app.get("/teas/<name>")
    def one(name):
        if name not in TEAS:
            abort(404)
        return {"name": name}

    return app
```
:::

::: exercise test-the-api "Find the broken app"
Write `test_counter(client)`. The app has a counter: `GET /count` gives `{"count": 0}`, `POST /count` adds 1 and gives the new number with status 201, and `DELETE /count` sets it back to 0 with status 204. Your test must pass for the good app, and notice each of the broken ones.

```starter
from flask import Flask

def create_app():
    app = Flask(__name__)
    state = {"count": 0}

    @app.get("/count")
    def show():
        return state

    @app.post("/count")
    def add():
        state["count"] += 1
        return state, 201

    @app.delete("/count")
    def reset():
        state["count"] = 0
        return "", 204

    return app

def test_counter(client):
    assert client.get("/count").status_code == 200

test_counter(create_app().test_client())
```
hint: Go through a whole story: look, add twice, look again, reset, and look once more.
hint: Check the numbers and the status codes.
```solution
from flask import Flask

def create_app():
    app = Flask(__name__)
    state = {"count": 0}

    @app.get("/count")
    def show():
        return state

    @app.post("/count")
    def add():
        state["count"] += 1
        return state, 201

    @app.delete("/count")
    def reset():
        state["count"] = 0
        return "", 204

    return app

def test_counter(client):
    assert client.get("/count").json == {"count": 0}
    client.post("/count")
    reply = client.post("/count")
    assert reply.status_code == 201
    assert reply.json == {"count": 2}
    assert client.get("/count").json == {"count": 2}
    assert client.delete("/count").status_code == 204
    assert client.get("/count").json == {"count": 0}

test_counter(create_app().test_client())
```

```tests
def _broken(start=0, step=1, status=201, forget=False, stuck=False, gone=204):
    app = Flask(__name__)
    state = {"count": start}
    @app.get("/count")
    def show(): return state
    @app.post("/count")
    def add():
        new = {"count": state["count"] + step}
        if not forget: state.update(new)
        return new, status
    @app.delete("/count")
    def reset():
        if not stuck: state["count"] = 0
        return "", gone
    return app.test_client()
def _notices(**how):
    try:
        test_counter(_broken(**how))
    except Exception:
        return True
    return False
# It passes for the good app
test_counter(create_app().test_client())
# It notices a wrong start or step
assert _notices(start=5), "Your test doesn't notice when the counter starts at 5."
assert _notices(step=2), "Your test doesn't notice when it counts in twos."
# It notices when nothing is kept
assert _notices(forget=True), "Your test doesn't notice when POST gives the right answer, but forgets it."
# It notices the reset and the status codes
assert _notices(stuck=True), "Your test doesn't notice when DELETE doesn't reset the counter."
assert _notices(status=200) and _notices(gone=200), "Your test doesn't notice a wrong status code."
```
```wrong
from flask import Flask

def create_app():
    app = Flask(__name__)
    state = {"count": 0}

    @app.get("/count")
    def show():
        return state

    @app.post("/count")
    def add():
        state["count"] += 1
        return state, 201

    @app.delete("/count")
    def reset():
        state["count"] = 0
        return "", 204

    return app

def test_counter(client):
    assert client.get("/count").json == {"count": 0}
    reply = client.post("/count")
    assert reply.status_code == 201 and reply.json == {"count": 1}
    assert client.delete("/count").status_code == 204
```
:::

## Quiz

```quiz
? What's the main advantage of `create_app()`?
- It makes the app faster :: The speed is the same.
+ You can make several apps, each with its own settings :: One for real use, and a fresh one for each test.
- Flask doesn't work without it :: It does, for small apps.

? A blueprint `orders` has the prefix `/orders` and a function `show`. How do you make a link to it?
- `url_for("show")` :: Flask doesn't know which blueprint you mean.
+ `url_for("orders.show", number=7)` :: The name of the blueprint goes in front.
- `"/orders/show/7"` :: That address doesn't exist, and typing addresses by hand goes wrong sooner or later.

? Where do you test the rule "you can't order more than there is"?
- Only through the web page :: It works, but it's slow, and you test a lot of other things along with it.
+ Directly, by calling the function with the rule :: And then one test through the web, to see if it's connected.
- Not at all, the database takes care of it :: Only if you've told the database to.
```
