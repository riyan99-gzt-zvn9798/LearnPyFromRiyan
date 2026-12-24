---
id: 10.5
title: Flask: users and security
summary: Let people sign in safely, and close the doors that attackers try first.
before: Flask with forms and a database (lessons 10.3 and 10.4), and decorators (lesson 6.5)
related: 7.4, 8.7, 10.1, 10.4, 10.6, 10.10
source: FL004 | The Flask Mega-Tutorial | Miguel Grinberg | Part V: User Logins | https://blog.miguelgrinberg.com/post/the-flask-mega-tutorial-part-v-user-logins
source: DJ018 | Django Web Framework (Python) | MDN contributors | Website security | https://developer.mozilla.org/en-US/docs/Learn_web_development/Extensions/Server-side/First_steps/Website_security
source: FL002 | Flask Documentation | Pallets | Blueprints and Views | https://flask.palletsprojects.com/en/stable/tutorial/views/
---

## What it is and when to use it

As soon as people have an account on your site, you're responsible for something of theirs. Two questions come up with every request:

- **Who is this?** (authentication) You check a name and a password once, and then recognise the visitor by a cookie.
- **May they do this?** (authorisation) Ana may delete her own messages, and not those of Bo.

This lesson shows how it works, with the parts that Flask brings along. For a real site, take a well-tested extension, such as Flask-Login for signing in and Flask-WTF for forms. Or let someone else do it: "Sign in with Google". Never invent your own way to store passwords.

## The syntax

### Passwords

```syntax
from werkzeug.security import check_password_hash, generate_password_hash

stored = generate_password_hash("correct horse battery")
check_password_hash(stored, typed)
---
generate_password_hash("correct horse battery") :: Makes a long text from which nobody can work out the password. Store that, and never the password itself.
check_password_hash(stored, typed) :: `True` if it's the same password.
```

### Recognise someone

```syntax
from flask import session

app.secret_key = os.environ["SECRET_KEY"]
session["user_id"] = user.id
session.get("user_id")
session.clear()
---
session["user_id"] = user.id :: `session` looks like a dictionary. It's kept in a cookie with a signature.
app.secret_key = :: The key for that signature. Without it, anyone could make a cookie that says "I'm user 1". So it's a secret.
session.clear() :: Sign out.
```

The visitor can **read** the session cookie, but not change it. So don't put secrets in it.

## Examples

### Store a password

```local passwords.py "Never the same twice"
from werkzeug.security import check_password_hash, generate_password_hash

first = generate_password_hash("tea4two")
second = generate_password_hash("tea4two")

print(first.split("$")[0], "- length", len(first))
print("the same text?", first == second)
print("right password:", check_password_hash(first, "tea4two"), check_password_hash(second, "tea4two"))
print("wrong password:", check_password_hash(first, "Tea4two"))
```
```output
scrypt:32768:8:1 - length 162
the same text? False
right password: True True
wrong password: False
```

(Run this one on your own computer. The browser doesn't have this kind of calculation.) `scrypt` is slow **on purpose**. For you, a tenth of a second doesn't matter. For someone who has stolen your database and wants to try a thousand million passwords, it does. And each hash has some random text in it, the **salt**. So you can't see that two people have the same password.

### Sign in and out

```python "The whole round"
import secrets
from functools import wraps

from flask import Flask, abort, g, redirect, render_template_string, request, session, url_for

app = Flask(__name__)
app.secret_key = secrets.token_hex()
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")

USERS = {1: {"name": "ana", "password": "tea4two"}, 2: {"name": "bo", "password": "cake"}}   # see below
NOTES = {10: {"owner": 1, "text": "call Bo"}, 11: {"owner": 2, "text": "surprise for Ana"}}

@app.before_request
def load_user():
    g.user = session.get("user_id")

def login_required(view):
    @wraps(view)
    def wrapper(**arguments):
        if g.user is None:
            return redirect(url_for("login"), 303)
        return view(**arguments)
    return wrapper

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        for number, user in USERS.items():
            if user["name"] == request.form["name"] and user["password"] == request.form["password"]:
                session.clear()
                session["user_id"] = number
                return redirect(url_for("notes"), 303)
        return "Wrong name or password", 401
    return "please sign in"

@app.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"), 303)

@app.get("/notes")
@login_required
def notes():
    own = [note["text"] for note in NOTES.values() if note["owner"] == g.user]
    return render_template_string("{{ name }}: {{ notes|join(', ') }}", name=USERS[g.user]["name"], notes=own)

@app.get("/notes/<int:number>")
@login_required
def note(number):
    if number not in NOTES or NOTES[number]["owner"] != g.user:
        abort(404)
    return NOTES[number]["text"]

browser = app.test_client()
show = lambda reply: print(reply.status_code, reply.headers.get("Location") or reply.text.splitlines()[0])
show(browser.get("/notes"))
show(browser.post("/login", data={"name": "ana", "password": "guess"}))
show(browser.post("/login", data={"name": "ana", "password": "tea4two"}))
show(browser.get("/notes"))
show(browser.get("/notes/11"))
show(browser.post("/logout"))
show(browser.get("/notes"))
```
```output
303 /login
401 Wrong name or password
303 /notes
200 ana: call Bo
404 <!doctype html>
303 /login
303 /login
```

There are four things to notice:

- `login_required` is a decorator. Put it above every page that isn't for everyone.
- "Wrong name **or** password": don't tell strangers which names exist.
- Being signed in isn't enough. `/notes/11` belongs to Bo, so Ana gets a 404. Forgetting this check is one of the most common leaks.
- To keep the example short, the passwords are readable here. In a real app, you'd have a table with users, and `check_password_hash(user.password_hash, request.form["password"])`.

### Forms from another website

You're signed in to your bank. On another tab, you open a page with kittens, and hidden on it is a form that sends money. Your browser adds your cookie, and the bank thinks that it's you. That's **CSRF**. The answer: put something in each of your forms that the other site can't know.

```python "A token in the form"
import secrets

from flask import Flask, abort, render_template_string, request, session

app = Flask(__name__)
app.secret_key = "only for this example"

@app.before_request
def check_token():
    if request.method == "POST":
        token = session.get("token")
        if not token or not secrets.compare_digest(token, request.form.get("token", "")):
            abort(400, "The form has expired. Open the page again.")

@app.get("/pay")
def form():
    session.setdefault("token", secrets.token_hex(16))
    return render_template_string('<form method="post"><input type="hidden" name="token" value="{{ session.token }}">')

@app.post("/pay")
def pay():
    return "paid"

browser = app.test_client()
page = browser.get("/pay").text
token = page.split('value="')[1].split('"')[0]

print(browser.post("/pay", data={"token": token}).text)
print("from another website:", browser.post("/pay", data={}).status_code)
```
```output
paid
from another website: 400
```

With `SameSite="Lax"`, modern browsers already keep back your cookie in such a case. The token is the second lock. Flask-WTF does it for you, and Django has it built in.

### A realistic one: too many attempts

```python "Slow down the guessing"
from collections import defaultdict, deque

class Limiter:
    """At most `count` attempts in `seconds`, for each key."""

    def __init__(self, count, seconds):
        self.count, self.seconds = count, seconds
        self.attempts = defaultdict(deque)

    def allowed(self, key, now):
        recent = self.attempts[key]
        while recent and recent[0] <= now - self.seconds:
            recent.popleft()
        if len(recent) >= self.count:
            return False
        recent.append(now)
        return True

limiter = Limiter(count=3, seconds=60)
for now, name in [(0, "ana"), (5, "ana"), (9, "ana"), (12, "ana"), (12, "bo"), (61, "ana")]:
    print(f"after {now:>2} s, {name}: {'try it' if limiter.allowed(name, now) else 'wait a minute'}")
```
```output
after  0 s, ana: try it
after  5 s, ana: try it
after  9 s, ana: try it
after 12 s, ana: wait a minute
after 12 s, bo: try it
after 61 s, ana: try it
```

A program can try thousands of passwords per second. With a limit, it's three per minute. In a real app you pass `time.monotonic()` as `now`, and use the name together with the address of the visitor as the key. Because the time comes from outside, you can test it without waiting.

> **Try this:** call `limiter.allowed(...)` in the login page, and return status 429 if it isn't.

## The most important rules

1. **Everything from outside is suspect**: forms, addresses, cookies, headers, files.
2. **SQL with placeholders** or an ORM. **HTML with templates.** Never glue texts together.
3. **Passwords only as a hash**, with `scrypt`, `argon2` or `bcrypt`. Not MD5, not SHA-256: those are much too fast.
4. **Check for each page and each item** if this user may do this.
5. **Https everywhere**, and cookies with `Secure`, `HttpOnly` and `SameSite`.
6. **Secrets in environment variables**, not in your code.
7. **Keep your packages up to date.** `python -m pip list --outdated` shows which ones are old.
8. **No `debug`** on a public server.

## Common mistakes

### Trusting a hidden button

```still wrong "Everyone can delete"
{% if user.is_admin %}<button formaction="/delete/7">Delete</button>{% endif %}

@app.post("/delete/<int:number>")
def delete(number):
    ...                       # no check here
```

If you don't show the button, someone can still send the request. The check belongs in the function.

### A password that can be read

If your site can mail people their forgotten password, it's stored in the wrong way. Send a link to choose a new one, with a random code that works once and only for an hour.

### `==` for secrets

`token == typed` stops at the first letter that's different. By measuring the time very precisely, someone could find out how many letters are right. `secrets.compare_digest` always takes equally long.

## Exercises

::: exercise login-required "Only for members"
Write the decorator `members_only`. If there's no `"user"` in the session, it returns the text `"Sign in first"` with status 401. Otherwise it calls the page as usual. It must work for pages with arguments, too.

```starter
from functools import wraps
from flask import Flask, session

app = Flask(__name__)
app.secret_key = "test"

def members_only(view):
    return view

@app.get("/secret/<name>")
@members_only
def secret(name):
    return f"the secret of {len(name)} letters"

@app.get("/enter/<name>")
def enter(name):
    session["user"] = name
    return "welcome"

print(app.test_client().get("/secret/tea").text)
```
hint: `if "user" not in session: return "Sign in first", 401`
hint: The wrapper needs `*args, **kwargs`, and `@wraps(view)`, because Flask uses the name of the function.
```solution
from functools import wraps
from flask import Flask, session

app = Flask(__name__)
app.secret_key = "test"

def members_only(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if "user" not in session:
            return "Sign in first", 401
        return view(*args, **kwargs)
    return wrapper

@app.get("/secret/<name>")
@members_only
def secret(name):
    return f"the secret of {len(name)} letters"

@app.get("/enter/<name>")
def enter(name):
    session["user"] = name
    return "welcome"

print(app.test_client().get("/secret/tea").text)
```

```tests
_b = app.test_client()
# Not signed in
_r = _b.get("/secret/tea")
assert _r.status_code == 401 and _r.text == "Sign in first", f"Without signing in I got {_r.status_code} {_r.text!r}."
# Signed in
_b.get("/enter/ana")
_r = _b.get("/secret/tea")
assert _r.status_code == 200 and _r.text == "the secret of 3 letters", f"After signing in I got {_r.status_code} {_r.text!r}."
# Someone else isn't signed in
assert app.test_client().get("/secret/tea").status_code == 401
# The name of the function is kept
def _x(): pass
assert members_only(_x).__name__ == "_x", "Use @wraps(view). Otherwise a second page gives an error."
```
```wrong
from functools import wraps
from flask import Flask, session

app = Flask(__name__)
app.secret_key = "test"

def members_only(view):
    def secret(name):
        if "user" not in session:
            return "Sign in first", 401
        return view(name)
    return secret

@app.get("/secret/<name>")
@members_only
def secret(name):
    return f"the secret of {len(name)} letters"

@app.get("/enter/<name>")
def enter(name):
    session["user"] = name
    return "welcome"
```
:::

::: exercise own-things "Only your own"
Write `delete_note(notes, number, user)`. `notes` is a dictionary with numbers and `{"owner": ..., "text": ...}`. Return the right status: 404 if the note doesn't exist, 403 if it belongs to someone else, and 204 if it was deleted. The user `"admin"` may delete everything.

```starter
def delete_note(notes, number, user):
    del notes[number]
    return 204

notes = {1: {"owner": "ana", "text": "hi"}}
print(delete_note(notes, 1, "ana"), notes)
```
hint: Check first, and delete only at the end.
```solution
def delete_note(notes, number, user):
    if number not in notes:
        return 404
    if user != "admin" and notes[number]["owner"] != user:
        return 403
    del notes[number]
    return 204

notes = {1: {"owner": "ana", "text": "hi"}}
print(delete_note(notes, 1, "ana"), notes)
```

```tests
_n = {1: {"owner": "ana", "text": "a"}, 2: {"owner": "bo", "text": "b"}}
# Your own
assert delete_note(_n, 1, "ana") == 204 and 1 not in _n
# Someone else's
assert delete_note(_n, 2, "ana") == 403 and 2 in _n, "Ana may not delete Bo's note, and it should still be there."
# Not there
assert delete_note(_n, 9, "ana") == 404
# The admin, and someone who isn't signed in
assert delete_note(_n, 2, None) == 403 and delete_note(_n, 2, "admin") == 204 and _n == {}
```
```wrong
def delete_note(notes, number, user):
    note = notes.pop(number, None)
    if note is None:
        return 404
    if user != "admin" and note["owner"] != user:
        return 403
    return 204
```
:::

::: exercise reset-token "A link that works once"
Write a class `ResetLinks`. `make(user, now)` returns a random code of at least 20 characters. `use(code, now)` returns the user if the code is right and not older than 3600 seconds, and `None` otherwise. A code works only **once**.

```starter
import secrets

class ResetLinks:
    def make(self, user, now):
        return user

    def use(self, code, now):
        return code

links = ResetLinks()
code = links.make("ana", now=0)
print(links.use(code, now=10))
```
hint: `secrets.token_urlsafe(24)` gives a code that fits in an address.
hint: Keep a dictionary with code and `(user, time)`. With `pop(code, None)`, you take it out right away.
```solution
import secrets

class ResetLinks:
    def __init__(self):
        self.codes = {}

    def make(self, user, now):
        code = secrets.token_urlsafe(24)
        self.codes[code] = (user, now)
        return code

    def use(self, code, now):
        user, made = self.codes.pop(code, (None, 0))
        return user if user is not None and now - made <= 3600 else None

links = ResetLinks()
code = links.make("ana", now=0)
print(links.use(code, now=10))
```

```tests
_l = ResetLinks()
_a, _b, _c = _l.make("ana", 0), _l.make("bo", 100), _l.make("ana", 200)
# Codes that nobody can guess
assert len({_a, _b, _c}) == 3 and all(len(_x) >= 20 for _x in (_a, _b, _c)), "Each code should be random, with at least 20 characters."
assert "ana" not in _a, "The code shouldn't say who it's for."
# It works once
assert _l.use(_a, 3600) == "ana", "After exactly an hour, it should still work."
assert _l.use(_a, 3600) is None, "The second time, it shouldn't work any more."
# Too old
assert _l.use(_b, 3701) is None, "After more than an hour, it shouldn't work any more."
# Nonsense
assert _l.use("guess", 200) is None and _l.use(_c, 300) == "ana"
```
```wrong
import secrets

class ResetLinks:
    def __init__(self):
        self.codes = {}

    def make(self, user, now):
        code = secrets.token_urlsafe(24)
        self.codes[code] = (user, now)
        return code

    def use(self, code, now):
        user, made = self.codes.get(code, (None, 0))
        return user if user is not None and now - made <= 3600 else None
```
:::

## Quiz

```quiz
? Why do you store a hash, and not the password?
- It takes up less room :: That has nothing to do with it.
+ If someone steals your database, they still don't have the passwords :: And people use the same one on other sites.
- Then you can mail it to people who forgot it :: That's exactly what you can't do any more.

? What can a visitor do with the session cookie of Flask?
+ Read it, but not change it :: It's signed, not encrypted.
- Nothing :: The content can be read.
- Change it to "user 1" :: Then the signature is no longer right.

? The page `/invoice/1042` is only for people who are signed in. What else do you check?
- Nothing :: Then every customer can read all the invoices, by changing the number.
+ That invoice 1042 belongs to this customer :: Being signed in isn't the same as being allowed.
- That 1042 is a number :: That too, but it isn't enough.
```
