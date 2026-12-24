---
id: 12.17
title: A blog with Flask
summary: A complete website: read, write, change and delete posts, with a password, a database and tests.
before: Flask (lessons 10.2 to 10.6)
related: 7.5, 7.10, 10.3, 10.5, 10.6, 10.15, 12.16
source: FL002 | Flask Documentation | Pallets | the tutorial: Blog Blueprint, and Test Coverage | https://flask.palletsprojects.com/en/stable/tutorial/blog/
source: FL004 | The Flask Mega-Tutorial | Miguel Grinberg | Part XV: A Better Application Structure | https://blog.miguelgrinberg.com/post/the-flask-mega-tutorial-part-xv-a-better-application-structure
source: GE010 | Architecture Patterns with Python | Harry J.W. Percival and Bob Gregory | Repository Pattern | https://www.cosmicpython.com/book/chapter_02_repository.html
---

## What you'll make

```image blog-flask.png "The blog, for whoever is signed in"
A web page called Notes from the kitchen. At the top there are links to write a post and to sign out. Below it are two posts: Soup for a cold day, and Bread without kneading, which is marked as a draft.
```

Your own blog. Everyone can read it. Only you can write, and to do that you sign in with a password. A post can be a draft first, which nobody else can see.

Up to now, you've learned the parts one by one. Here they come together in a project of the size of a real one: five files with Python, five templates, and tests. The big question isn't "how do I do this?" any more, but "**where does this belong?**"

| File | What's in it | Knows about |
|---|---|---|
| `text.py` | texts into addresses and HTML | nothing |
| `store.py` | saving and finding posts | SQLite |
| `posts.py`, `users.py` | the pages | Flask and `store` |
| `__init__.py` | puts it all together | everything |

The upper files don't know the lower ones. So you can test `text.py` and `store.py` without a website.

## Step by step

### Step 1: an address for each post

`/posts/soup-for-a-cold-day` says more than `/posts/17`. Such a readable part of an address is called a **slug**.

::: exercise blog-slug "From a title to an address"
Write `slug(title, taken)`. Letters become small, accents disappear (`é` becomes `e`), and everything that isn't a letter or a digit becomes a `-`. There's never more than one `-` in a row, and none at the beginning or the end. If nothing is left, it's `post`. `taken` is a set with addresses that exist already. If it's in there, put `-2` behind it, or `-3`, and so on.

```starter
def slug(title, taken):
    return title.replace(" ", "-")

print(slug("Soup for a cold day!", {"bread"}))
```
hint: `unicodedata.normalize("NFKD", text)` splits `é` into an `e` and an accent. `.encode("ascii", "ignore").decode()` then throws the accent away.
hint: `re.sub(r"[^a-z0-9]+", "-", text).strip("-")`
hint: `itertools.count(2)` gives 2, 3, 4...
```solution
import re
import unicodedata
from itertools import count

def slug(title, taken):
    plain = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode().lower()
    base = re.sub(r"[^a-z0-9]+", "-", plain).strip("-") or "post"
    if base not in taken:
        return base
    return next(name for number in count(2) if (name := f"{base}-{number}") not in taken)

print(slug("Soup for a cold day!", {"bread"}))
```

```tests
# An ordinary title
assert slug("Soup for a cold day!", set()) == "soup-for-a-cold-day", f"I got {slug('Soup for a cold day!', set())!r}."
# Accents and other signs
assert slug("Crème brûlée & café", set()) == "creme-brulee-cafe", f"I got {slug('Crème brûlée & café', set())!r}."
assert slug("  -- 10 tips (free!) --", set()) == "10-tips-free"
# Nothing left
assert slug("???", set()) == "post" and slug("", set()) == "post"
# Taken already
assert slug("Tea", {"tea"}) == "tea-2" and slug("Tea", {"tea", "tea-2", "tea-3"}) == "tea-4", f"If tea to tea-3 are taken, it's tea-4. I got {slug('Tea', {'tea', 'tea-2', 'tea-3'})!r}."
assert slug("???", {"post"}) == "post-2"
```
```wrong
import re

def slug(title, taken):
    base = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    if base in taken:
        base += "-2"
    return base
```
:::

### Step 2: from what someone typed to HTML

::: exercise blog-paragraphs "Safe paragraphs"
Write `paragraphs(text)`. Empty lines separate paragraphs, each of which gets `<p>` and `</p>`. A new line within a paragraph becomes `<br>`. An address that begins with `http://` or `https://` becomes a link to itself. A `.` or `,` at the end doesn't belong to the address. Everything is made safe. The result is a `Markup`, so that the template doesn't make it safe a second time.

```starter
from markupsafe import Markup, escape

def paragraphs(text):
    return escape(text)

print(paragraphs("Hello!\nSee https://tea.example/a?b=1&c=2.\n\nBye <3"))
```
hint: First make everything safe with `str(escape(text))`, and only then put your own tags in it.
hint: `re.sub(r"https?://[^\s<]+[^\s<.,]", r'<a href="\g<0>">\g<0></a>', safe)`. `\g<0>` is the whole piece that was found.
```solution
import re
from markupsafe import Markup, escape

def paragraphs(text):
    safe = str(escape(text.replace("\r\n", "\n").strip()))
    safe = re.sub(r"https?://[^\s<]+[^\s<.,]", r'<a href="\g<0>">\g<0></a>', safe)
    blocks = [block.strip().replace("\n", "<br>") for block in re.split(r"\n\s*\n", safe) if block.strip()]
    return Markup("\n".join(f"<p>{block}</p>" for block in blocks))

print(paragraphs("Hello!\nSee https://tea.example/a?b=1&c=2.\n\nBye <3"))
```

```tests
def _same(text, wanted):
    assert str(paragraphs(text)) == wanted, f"For {text!r} I got {str(paragraphs(text))!r}."
# Paragraphs and lines
_same("One\ntwo\n\nThree", "<p>One<br>two</p>\n<p>Three</p>"); _same("One\r\n\r\n\r\nTwo\r\n", "<p>One</p>\n<p>Two</p>")
_same("", "")
# Safe
_same("a < b & <script>", "<p>a &lt; b &amp; &lt;script&gt;</p>")
assert isinstance(paragraphs("x"), Markup), "The result should be a Markup. Otherwise the template makes it safe a second time."
# Links
_same("See https://tea.example/pot.", '<p>See <a href="https://tea.example/pot">https://tea.example/pot</a>.</p>')
_same("https://t.example/?a=1&b=2, ok", '<p><a href="https://t.example/?a=1&amp;b=2">https://t.example/?a=1&amp;b=2</a>, ok</p>')
# An attack in a link
assert '"onclick' not in str(paragraphs('https://x.example/"onclick="alert(1)')).replace("&#34;", ""), "Someone can get out of the href with a quotation mark."
```
```wrong
import re
from markupsafe import Markup, escape

def paragraphs(text):
    text = re.sub(r"(https?://\S+)", r'<a href="\1">\1</a>', text)
    return Markup("\n".join("<p>" + block.replace("\n", "<br>") + "</p>" for block in text.split("\n\n")))
```
:::

### Step 3: the store

::: exercise blog-store "Drafts stay secret"
Write the class `Store(db)` around an SQLite connection. The table is there already. `add(slug, title, text, public)` saves a post, and returns nothing. `visible(everything=False)` gives the posts as dictionaries, the newest first (that's the highest `id`): only the public ones, or all of them. `find(slug, everything=False)` gives one post, or `None`. A draft is only found with `everything=True`.

```starter
import sqlite3

def new_db():
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    db.execute("CREATE TABLE posts (id INTEGER PRIMARY KEY, slug TEXT UNIQUE NOT NULL, title TEXT NOT NULL, text TEXT NOT NULL, public INTEGER NOT NULL)")
    return db

class Store:
    def __init__(self, db):
        self.db = db

    def add(self, slug, title, text, public):
        pass

    def visible(self, everything=False):
        return []

store = Store(new_db())
store.add("soup", "Soup", "Hot!", True)
print(store.visible())
```
hint: `WHERE public OR ?`, with `everything` as the value, does both in one query.
hint: `dict(row)` makes a dictionary of a row.
```solution
import sqlite3

def new_db():
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    db.execute("CREATE TABLE posts (id INTEGER PRIMARY KEY, slug TEXT UNIQUE NOT NULL, title TEXT NOT NULL, text TEXT NOT NULL, public INTEGER NOT NULL)")
    return db

class Store:
    def __init__(self, db):
        self.db = db

    def add(self, slug, title, text, public):
        with self.db:
            self.db.execute("INSERT INTO posts (slug, title, text, public) VALUES (?, ?, ?, ?)", (slug, title, text, public))

    def visible(self, everything=False):
        return [dict(row) for row in self.db.execute("SELECT * FROM posts WHERE public OR ? ORDER BY id DESC", (everything,))]

    def find(self, slug, everything=False):
        row = self.db.execute("SELECT * FROM posts WHERE slug = ? AND (public OR ?)", (slug, everything)).fetchone()
        return dict(row) if row else None

store = Store(new_db())
store.add("soup", "Soup", "Hot!", True)
print(store.visible())
```

```tests
_s = Store(new_db())
_s.add("bread", "Bread", "a", True); _s.add("secret", "Secret", "b", False); _s.add("soup", "Soup", "c", True)
# Only what's public, the newest first
assert [_p["slug"] for _p in _s.visible()] == ["soup", "bread"], f"I got {[_p['slug'] for _p in _s.visible()]}."
assert isinstance(_s.visible()[0], dict) and _s.visible()[0]["title"] == "Soup"
# Everything
assert [_p["slug"] for _p in _s.visible(everything=True)] == ["soup", "secret", "bread"]
# One post
assert _s.find("bread")["text"] == "a" and _s.find("nothing") is None
# A draft
assert _s.find("secret") is None, "A stranger who guesses the address can read the draft."
assert _s.find("secret", everything=True)["title"] == "Secret"
# It's saved
assert not _s.db.in_transaction, "The posts aren't saved yet. Use `with self.db:`."
```
```wrong
import sqlite3

def new_db():
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    db.execute("CREATE TABLE posts (id INTEGER PRIMARY KEY, slug TEXT UNIQUE NOT NULL, title TEXT NOT NULL, text TEXT NOT NULL, public INTEGER NOT NULL)")
    return db

class Store:
    def __init__(self, db):
        self.db = db

    def add(self, slug, title, text, public):
        with self.db:
            self.db.execute("INSERT INTO posts (slug, title, text, public) VALUES (?, ?, ?, ?)", (slug, title, text, public))

    def visible(self, everything=False):
        return [dict(row) for row in self.db.execute("SELECT * FROM posts ORDER BY id DESC") if row["public"] or everything]

    def find(self, slug, everything=False):
        row = self.db.execute("SELECT * FROM posts WHERE slug = ?", (slug,)).fetchone()
        return dict(row) if row else None
```
:::

## The whole program

Make a folder with a virtual environment, and install `flask` and `pytest`. Then the files. The two at the bottom first, which don't know anything about websites:

```project blog/text.py "Texts"
"""From what someone typed to addresses and HTML."""
import re
import unicodedata
from itertools import count

from markupsafe import Markup, escape


def slug(title, taken):
    """A readable address for this title, which isn't in `taken`."""
    plain = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode().lower()
    base = re.sub(r"[^a-z0-9]+", "-", plain).strip("-") or "post"
    if base not in taken:
        return base
    return next(name for number in count(2) if (name := f"{base}-{number}") not in taken)


def paragraphs(text):
    """Safe HTML, with paragraphs and links."""
    safe = str(escape(text.replace("\r\n", "\n").strip()))
    safe = re.sub(r"https?://[^\s<]+[^\s<.,]", r'<a href="\g<0>">\g<0></a>', safe)
    blocks = [block.strip().replace("\n", "<br>") for block in re.split(r"\n\s*\n", safe) if block.strip()]
    return Markup("\n".join(f"<p>{block}</p>" for block in blocks))
```

```project blog/store.py "Posts in a database"
"""Everything about the database. No other file has SQL in it."""
import sqlite3
from datetime import datetime, timezone

from flask import current_app, g

from .text import slug

TABLE = """CREATE TABLE IF NOT EXISTS posts (
    id INTEGER PRIMARY KEY,
    slug TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL,
    text TEXT NOT NULL,
    public INTEGER NOT NULL,
    made TEXT NOT NULL
)"""


class Store:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.execute(TABLE)

    def visible(self, everything=False):
        return self.db.execute("SELECT * FROM posts WHERE public OR ? ORDER BY id DESC", (everything,)).fetchall()

    def find(self, name, everything=False):
        return self.db.execute("SELECT * FROM posts WHERE slug = ? AND (public OR ?)", (name, everything)).fetchone()

    def add(self, title, text, public):
        """Saves a new post, and returns its address."""
        with self.db:
            name = slug(title, {row["slug"] for row in self.db.execute("SELECT slug FROM posts")})
            now = datetime.now(timezone.utc).isoformat(timespec="minutes")
            self.db.execute("INSERT INTO posts (slug, title, text, public, made) VALUES (?, ?, ?, ?, ?)", (name, title, text, public, now))
        return name

    def change(self, name, title, text, public):
        """The address stays the same, so that links to it go on working."""
        with self.db:
            self.db.execute("UPDATE posts SET title = ?, text = ?, public = ? WHERE slug = ?", (title, text, public, name))

    def delete(self, name):
        with self.db:
            self.db.execute("DELETE FROM posts WHERE slug = ?", (name,))


def get_store():
    """One connection for each request."""
    if "store" not in g:
        g.store = Store(current_app.config["DATABASE"])
    return g.store


def close_store(error=None):
    if "store" in g:
        g.pop("store").db.close()
```

Signing in. There's only one writer, so there's no table with users, but only the hash of one password in the settings:

```project blog/users.py "Sign in and out"
from functools import wraps

from flask import Blueprint, abort, current_app, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

bp = Blueprint("users", __name__)


def is_writer():
    return session.get("writer", False)


def writer_only(view):
    @wraps(view)
    def wrapper(**arguments):
        if is_writer():
            return view(**arguments)
        if request.method == "POST":
            abort(403)
        return redirect(url_for("users.sign_in"), 303)
    return wrapper


@bp.route("/sign-in", methods=["GET", "POST"])
def sign_in():
    if request.method == "POST":
        stored = current_app.config["PASSWORD_HASH"]
        if stored and check_password_hash(stored, request.form["password"]):
            session.clear()
            session["writer"] = True
            return redirect(url_for("posts.index"), 303)
        flash("That's not the password.")
    return render_template("sign_in.html")


@bp.post("/sign-out")
def sign_out():
    session.clear()
    return redirect(url_for("posts.index"), 303)
```

```project blog/posts.py "The pages with posts"
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from .store import get_store
from .users import is_writer, writer_only

bp = Blueprint("posts", __name__)


def find_or_404(name):
    post = get_store().find(name, everything=is_writer())
    if post is None:
        abort(404)
    return post


def read_form():
    """What was typed in the form, or None if something is missing."""
    title, text = request.form["title"].strip(), request.form["text"].strip()
    if not title or not text:
        flash("A post needs a title and a text.")
        return None
    return {"title": title, "text": text, "public": "public" in request.form}


@bp.get("/")
def index():
    return render_template("index.html", posts=get_store().visible(everything=is_writer()))


@bp.get("/posts/<name>")
def show(name):
    return render_template("post.html", post=find_or_404(name))


@bp.route("/write", methods=["GET", "POST"])
@writer_only
def write():
    if request.method == "POST" and (data := read_form()):
        return redirect(url_for("posts.show", name=get_store().add(**data)), 303)
    return render_template("form.html", post=request.form, heading="A new post")


@bp.route("/posts/<name>/change", methods=["GET", "POST"])
@writer_only
def change(name):
    post = find_or_404(name)
    if request.method == "POST" and (data := read_form()):
        get_store().change(name, **data)
        return redirect(url_for("posts.show", name=name), 303)
    return render_template("form.html", post=request.form or post, heading=f"Change {post['title']}")


@bp.post("/posts/<name>/delete")
@writer_only
def delete(name):
    find_or_404(name)
    get_store().delete(name)
    flash("The post is gone.")
    return redirect(url_for("posts.index"), 303)
```

And the file that puts it all together. The check on forms from other websites ([[10.5|lesson 10.5]]) is here, so that no page can forget it:

```project blog/__init__.py "The factory"
import secrets

from flask import Flask, abort, request, session

from . import posts, users
from .store import close_store
from .text import paragraphs


def create_app(config=None):
    app = Flask(__name__)
    app.config.from_mapping(DATABASE="blog.db", SECRET_KEY="only for my own computer", PASSWORD_HASH="",
                            SESSION_COOKIE_SAMESITE="Lax", TITLE="Notes from the kitchen")
    app.config.from_prefixed_env()
    app.config.update(config or {})

    app.register_blueprint(posts.bp)
    app.register_blueprint(users.bp)
    app.add_template_filter(paragraphs)
    app.teardown_appcontext(close_store)

    @app.before_request
    def check_token():
        """Each form has to bring the code that we gave this visitor."""
        if request.method == "POST":
            token = session.get("token", "")
            if not token or not secrets.compare_digest(token, request.form.get("token", "")):
                abort(400, "The form has expired. Open the page again.")

    @app.context_processor
    def for_all_templates():
        session.setdefault("token", secrets.token_hex(16))
        return {"token": session["token"], "writer": users.is_writer()}

    return app
```

The templates:

```project blog/templates/base.html "The frame"
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width">
  <title>{% block title %}{{ config.TITLE }}{% endblock %}</title>
  <style>
    body { font: 1.1rem/1.6 Georgia, serif; max-width: 38rem; margin: 0 auto; padding: 1rem; }
    header { display: flex; gap: 1rem; align-items: baseline; border-bottom: 1px solid; margin-bottom: 1.5rem; }
    header a:first-child { font-size: 1.4rem; margin-right: auto; color: inherit; text-decoration: none; }
    input[type=text], input[type=password], textarea { width: 100%; font: inherit; }
    form.small { display: inline; }
    .draft { background: #ffe9a8; padding: 0 .4rem; }
    .message { background: #e4f2e4; padding: .5rem 1rem; }
  </style>
</head>
<body>
  <header>
    <a href="{{ url_for('posts.index') }}">{{ config.TITLE }}</a>
    {% if writer %}
    <a href="{{ url_for('posts.write') }}">Write</a>
    <form class="small" method="post" action="{{ url_for('users.sign_out') }}"><input type="hidden" name="token" value="{{ token }}"><button>Sign out</button></form>
    {% endif %}
  </header>
  {% for message in get_flashed_messages() %}<p class="message">{{ message }}</p>{% endfor %}
  {% block content %}{% endblock %}
</body>
</html>
```

```project blog/templates/index.html "All posts"
{% extends "base.html" %}
{% block content %}
{% for post in posts %}
<article>
  <h2><a href="{{ url_for('posts.show', name=post.slug) }}">{{ post.title }}</a> {% if not post.public %}<small class="draft">draft</small>{% endif %}</h2>
  <p>{{ post.text|truncate(120) }}</p>
</article>
{% else %}
<p>Nothing here yet.</p>
{% endfor %}
{% endblock %}
```

```project blog/templates/post.html "One post"
{% extends "base.html" %}
{% block title %}{{ post.title }}{% endblock %}
{% block content %}
<h1>{{ post.title }}</h1>
<p><time datetime="{{ post.made }}">{{ post.made[:10] }}</time> {% if not post.public %}<small class="draft">draft</small>{% endif %}</p>
{{ post.text|paragraphs }}
{% if writer %}
<p>
  <a href="{{ url_for('posts.change', name=post.slug) }}">Change</a>
  <form class="small" method="post" action="{{ url_for('posts.delete', name=post.slug) }}"><input type="hidden" name="token" value="{{ token }}"><button>Delete</button></form>
</p>
{% endif %}
{% endblock %}
```

```project blog/templates/form.html "Write and change"
{% extends "base.html" %}
{% block content %}
<h1>{{ heading }}</h1>
<form method="post">
  <input type="hidden" name="token" value="{{ token }}">
  <p><label>Title <input type="text" name="title" value="{{ post.title }}"></label></p>
  <p><label>Text <textarea name="text" rows="12">{{ post.text }}</textarea></label></p>
  <p><label><input type="checkbox" name="public" {% if post.public %}checked{% endif %}> Everyone may read it</label></p>
  <button>Save</button>
</form>
{% endblock %}
```

```project blog/templates/sign_in.html "The password"
{% extends "base.html" %}
{% block content %}
<h1>Sign in</h1>
<form method="post">
  <input type="hidden" name="token" value="{{ token }}">
  <p><label>Password <input type="password" name="password" autocomplete="current-password"></label></p>
  <button>Sign in</button>
</form>
{% endblock %}
```

### The tests

The tests play two visitors: a stranger, and the writer. Look at what's tested: above all, what a stranger may *not* do.

```project tests/test_blog.py "A stranger and the writer"
import re

import pytest
from werkzeug.security import generate_password_hash

from blog import create_app


class Visitor:
    """A test client that sends the hidden code along with each form, as a browser does."""

    def __init__(self, app):
        self.client = app.test_client()

    def get(self, address):
        return self.client.get(address)

    def post(self, address, **data):
        token = re.search(r'name="token" value="(\w+)"', self.client.get("/sign-in").text)[1]
        return self.client.post(address, data={"token": token, **data})


@pytest.fixture(scope="session")
def password_hash():
    return generate_password_hash("tea4two")           # slow on purpose, so only once


@pytest.fixture
def app(tmp_path, password_hash):
    return create_app({"DATABASE": str(tmp_path / "blog.db"), "PASSWORD_HASH": password_hash, "TESTING": True})


@pytest.fixture
def stranger(app):
    return Visitor(app)


@pytest.fixture
def writer(app):
    visitor = Visitor(app)
    assert visitor.post("/sign-in", password="tea4two").status_code == 303
    return visitor


def test_write_and_read(writer, stranger):
    reply = writer.post("/write", title="Soup & bread", text="Hot <b>soup</b>", public="on")
    assert reply.headers["Location"] == "/posts/soup-bread"
    page = stranger.get("/posts/soup-bread").text
    assert "<h1>Soup &amp; bread</h1>" in page
    assert "Hot &lt;b&gt;soup&lt;/b&gt;" in page
    assert "Soup &amp; bread" in stranger.get("/").text


def test_drafts_are_secret(writer, stranger):
    writer.post("/write", title="Secret", text="x")
    assert writer.get("/posts/secret").status_code == 200
    assert stranger.get("/posts/secret").status_code == 404
    assert "Secret" not in stranger.get("/").text


def test_change_and_delete(writer, stranger):
    writer.post("/write", title="Tea", text="old", public="on")
    writer.post("/posts/tea/change", title="More tea", text="new", public="on")
    assert "new" in stranger.get("/posts/tea").text
    writer.post("/posts/tea/delete")
    assert stranger.get("/posts/tea").status_code == 404


def test_two_posts_with_one_title(writer):
    writer.post("/write", title="Tea", text="1")
    assert writer.post("/write", title="Tea", text="2").headers["Location"] == "/posts/tea-2"


def test_what_you_typed_stays_after_a_mistake(writer):
    page = writer.post("/write", title="", text="a long story").text
    assert "needs a title" in page and "a long story" in page


@pytest.mark.parametrize("address", ["/write", "/posts/tea/change", "/posts/tea/delete"])
def test_a_stranger_cant_write(writer, stranger, address):
    writer.post("/write", title="Tea", text="old", public="on")
    assert stranger.post(address, title="Mine now", text="x").status_code == 403
    assert "old" in stranger.get("/posts/tea").text


def test_wrong_password(stranger):
    assert "not the password" in stranger.post("/sign-in", password="guess").text
    assert stranger.get("/write").status_code == 303


def test_a_form_from_another_website(writer):
    assert writer.client.post("/write", data={"title": "x", "text": "y"}).status_code == 400
```

```terminal project "Run the tests"
$ python -m pytest -q
..........                                                               [100%]
10 passed in 1.26s
```

### Start it

Choose a password, and make the hash:

```still "In a terminal"
python -c "from werkzeug.security import generate_password_hash as h; print(h(input('Password: ')))"
```

Put the result in the environment variable `FLASK_PASSWORD_HASH` ([[4.11|lesson 4.11]]). In PowerShell and on a Mac, use single quotes around it, because of the `$` signs in it. Then:

```still "Start the server"
python -m flask --app blog run --debug
```

Open `http://127.0.0.1:5000/sign-in`.

```download 12-17-blog-with-flask "All the files"
Unpack them, and run the tests first.
```

## Go further

- Let readers leave a comment. How do you keep the spam out? You've [[12.14|made something]] for that.
- Use Markdown for the text, with `to_html` from [[12.16|the site generator]].
- Pages: ten posts each, with "older" and "newer".
- An RSS feed at `/feed.xml`.
- Put it online, with the checklist of [[10.15|lesson 10.15]].
