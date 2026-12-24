---
id: 10.10
title: FastAPI: security and tests
summary: Give each user a token, check who may do what, and prove that it works.
before: dependencies and databases (lesson 10.9), and users and security (lesson 10.5)
related: 7.9, 8.7, 10.5, 10.9, 10.15
source: FA002 | FastAPI Documentation | Sebastián Ramírez | Security, and Dependencies | https://fastapi.tiangolo.com/tutorial/security/
source: DJ018 | Django Web Framework (Python) | MDN contributors | Website security | https://developer.mozilla.org/en-US/docs/Learn_web_development/Extensions/Server-side/First_steps/Website_security
---

## What it is and when to use it

On a website, a cookie shows who you are. An API is often used by apps and other programs, and those send a **token** along: a long, random text. It's like a hotel key card. At the desk you show your passport once, and then the card opens your door. If you lose it, they switch off that card, and not your passport.

1. You send your name and password once, to `/login`.
2. The API gives you a token.
3. From then on, you send this header with every request: `Authorization: Bearer <token>`.

For a web page and an API that belong together, a cookie is often the better choice, because scripts can't steal it. For everything else, use tokens.

## The syntax

```syntax
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

bearer = HTTPBearer()

def current_user(sent: Annotated[HTTPAuthorizationCredentials, Depends(bearer)]) -> str:
    user = find_user(sent.credentials)
    if user is None:
        raise HTTPException(401, "invalid token")
    return user

User = Annotated[str, Depends(current_user)]
---
bearer = HTTPBearer() :: Reads the header `Authorization: Bearer ...`. Without it, the answer is a 401. In `/docs`, you get an "Authorize" button.
sent.credentials :: The token itself.
raise HTTPException(401, "invalid token") :: 401: I don't know who you are. (403 means: I know you, and you may not do this.)
User = Annotated[str, Depends(current_user)] :: A page that asks for a `User` is closed to strangers.
```

### Two kinds of tokens

- A **random token**, which you store in the database. Simple, and you can withdraw it at any moment. That's what we use here.
- A **JWT** has the data in it ("user 7, until 15:00"), with a signature. The server doesn't have to look anything up. That's useful with many servers, but you can't withdraw it until it expires. The package is `pyjwt`.

## Examples

### Sign in and use the token

```python "The whole round"
import hashlib
import secrets
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from fastapi.testclient import TestClient
from pydantic import BaseModel

app = FastAPI()
bearer = HTTPBearer()
PASSWORDS = {"ana": "tea4two", "bo": "cake"}         # in a real app: hashes in a database (lesson 10.5)
tokens = {}                                          # hash of the token: user

class Login(BaseModel):
    name: str
    password: str

def fingerprint(token):
    return hashlib.sha256(token.encode()).hexdigest()

@app.post("/login")
def login(data: Login):
    known = PASSWORDS.get(data.name, "")
    if not known or not secrets.compare_digest(known, data.password):
        raise HTTPException(401, "wrong name or password")
    token = secrets.token_urlsafe(32)
    tokens[fingerprint(token)] = data.name
    return {"access_token": token, "token_type": "bearer"}

def current_user(sent: Annotated[HTTPAuthorizationCredentials, Depends(bearer)]) -> str:
    user = tokens.get(fingerprint(sent.credentials))
    if user is None:
        raise HTTPException(401, "invalid token")
    return user

User = Annotated[str, Depends(current_user)]

@app.get("/me")
def me(user: User):
    return {"name": user}

@app.post("/logout", status_code=204)
def logout(sent: Annotated[HTTPAuthorizationCredentials, Depends(bearer)], user: User):
    del tokens[fingerprint(sent.credentials)]

client = TestClient(app)
print(client.get("/me").status_code, client.post("/login", json={"name": "ana", "password": "guess"}).json())
token = client.post("/login", json={"name": "ana", "password": "tea4two"}).json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}
print(client.get("/me", headers=headers).json())
print(client.post("/logout", headers=headers).status_code, client.get("/me", headers=headers).json())
```
```output
401 {'detail': 'wrong name or password'}
{'name': 'ana'}
204 {'detail': 'invalid token'}
```

Only the **hash** of a token is stored. If someone steals your database, they still can't use the tokens. Here, SHA-256 is good enough, and doesn't have to be slow: nobody can guess 32 random bytes. For passwords, which people think up, that's different.

### Who may do what?

```python "Roles, and your own things"
from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.testclient import TestClient

app = FastAPI()
USERS = {"token-ana": {"name": "ana", "role": "member"}, "token-cleo": {"name": "cleo", "role": "admin"}}
notes = {1: {"owner": "ana", "text": "call Bo"}, 2: {"owner": "bo", "text": "surprise"}}

def current_user(x_token: Annotated[str, Header()]) -> dict:
    if x_token not in USERS:
        raise HTTPException(401, "invalid token")
    return USERS[x_token]

User = Annotated[dict, Depends(current_user)]

def needs_role(role):
    """Makes a dependency for this role."""
    def check(user: User):
        if user["role"] != role:
            raise HTTPException(403, f"only for {role}s")
        return user
    return check

@app.get("/notes/{number}")
def read(number: int, user: User):
    note = notes.get(number)
    if note is None or user["name"] != note["owner"] and user["role"] != "admin":
        raise HTTPException(404, "no such note")
    return note

@app.get("/statistics", dependencies=[Depends(needs_role("admin"))])
def statistics():
    return {"notes": len(notes)}

client = TestClient(app)
for token in ["token-ana", "token-cleo", "guess"]:
    get = lambda path: client.get(path, headers={"X-Token": token}).status_code
    print(f"{token:11} own note {get('/notes/1')}, someone else's {get('/notes/2')}, statistics {get('/statistics')}")
```
```output
token-ana   own note 200, someone else's 404, statistics 403
token-cleo  own note 200, someone else's 200, statistics 200
guess       own note 401, someone else's 401, statistics 401
```

`needs_role("admin")` makes a dependency, just as a decorator with a setting makes a decorator ([[6.6|lesson 6.6]]). For someone else's note we say 404, and not 403, so that Ana doesn't even find out that it exists. (To keep it short, this example has fixed tokens in a header of its own.)

### Test all the doors

```python "A table of who may do what"
import pytest
from pathlib import Path

Path("api.py").write_text('''
from typing import Annotated
from fastapi import Depends, FastAPI, Header, HTTPException

app = FastAPI()
ROLES = {"t-member": "member", "t-admin": "admin"}

def role(x_token: Annotated[str | None, Header()] = None):
    if x_token not in ROLES:
        raise HTTPException(401)
    return ROLES[x_token]

@app.get("/open")
def open_page():
    return "ok"

@app.get("/members")
def members(role: Annotated[str, Depends(role)]):
    return "ok"

@app.delete("/everything")
def everything(role: Annotated[str, Depends(role)]):
    if role != "admin":
        raise HTTPException(403)
    return "ok"
''', encoding="utf-8")

Path("test_doors.py").write_text('''
import pytest
from fastapi.testclient import TestClient
from api import app

DOORS = [
    # method, path, nobody, member, admin
    ("GET", "/open", 200, 200, 200),
    ("GET", "/members", 401, 200, 200),
    ("DELETE", "/everything", 401, 403, 200),
]

@pytest.mark.parametrize("door", DOORS, ids=lambda door: f"{door[0]} {door[1]}")
def test_who_gets_in(door):
    method, path, *wanted = door
    client = TestClient(app)
    got = [client.request(method, path, headers={"X-Token": t} if t else {}).status_code for t in (None, "t-member", "t-admin")]
    assert got == wanted

def test_no_door_is_forgotten():
    known = {(method, path) for method, path, *_ in DOORS}
    real = {(method.upper(), path) for path, methods in app.openapi()["paths"].items() for method in methods}
    assert known == real
''', encoding="utf-8")

pytest.main(["-q", "--no-header", "test_doors.py"])
```
```output
....                                                                     [100%]
4 passed in 0.03s
```

The table is the clearest description of your security that you can have. And the last test is the best one: if someone adds an address and forgets to put it in the table, it fails. So nobody can leave a door open by accident.

### A realistic one: a token that expires

```python "Good for an hour"
import secrets
from dataclasses import dataclass, field

@dataclass
class Tokens:
    lifetime: int = 3600
    known: dict = field(default_factory=dict)

    def give(self, user, now):
        token = secrets.token_urlsafe(32)
        self.known[token] = (user, now + self.lifetime)
        return token

    def check(self, token, now):
        user, until = self.known.get(token, (None, 0))
        if user is None or now >= until:
            self.known.pop(token, None)
            return None
        return user

    def withdraw_all(self, user):
        """For 'sign out everywhere', and after a new password."""
        self.known = {t: (u, until) for t, (u, until) in self.known.items() if u != user}

tokens = Tokens()
phone, laptop = tokens.give("ana", now=0), tokens.give("ana", now=1000)
print(tokens.check(phone, now=3599), tokens.check(phone, now=3600), tokens.check(laptop, now=3600))
tokens.withdraw_all("ana")
print(tokens.check(laptop, now=3601), len(tokens.known))
```
```output
ana None ana
None 0
```

A token that works for ever is a risk for ever. Because `now` comes from outside, you can test an hour in a microsecond.

> **Try this:** let every use of a token make it valid for another hour. What's the advantage, and what's the risk?

## Common mistakes

### A token in the address

`/data?token=...` ends up in log files, in the browser history, and with everyone you send the link to. Put it in a header.

### A token in your code, or in Git

The key for signing, and the password of the database, come from environment variables ([[4.11|lesson 4.11]]).

### Only testing what works

The tests that matter most for security are the ones in which something is *refused*: no token, an old token, the token of someone else. If you only test that Ana sees her own note, you don't notice that Bo sees it too.

### CORS, and what it isn't

If a web page on another address may use your API, you allow that with `CORSMiddleware`. That's a rule for browsers. It doesn't keep out other programs. Never see it as protection.

## Exercises

::: exercise bearer-token "Read the header yourself"
Write `read_token(header)`. For `"Bearer abc123"` it returns `"abc123"`. The word may be in small letters, too. For anything else, such as `None`, `"abc123"`, `"Basic abc"` or `"Bearer "`, it returns `None`.

```starter
def read_token(header):
    return header.split()[1]

print(read_token("Bearer abc123"))
```
hint: `kind, _, token = (header or "").partition(" ")`
```solution
def read_token(header):
    kind, _, token = (header or "").partition(" ")
    token = token.strip()
    if kind.lower() != "bearer" or not token or " " in token:
        return None
    return token

print(read_token("Bearer abc123"))
```

```tests
# The right form
assert read_token("Bearer abc123") == "abc123" and read_token("bearer x.y-z") == "x.y-z"
# Everything else
for _h in [None, "", "abc123", "Basic abc", "Bearer ", "Bearer", "Bearer a b"]:
    try:
        _got = read_token(_h)
    except Exception as _problem:
        raise AssertionError(f"For {_h!r} it stops with a {type(_problem).__name__}.") from None
    assert _got is None, f"For {_h!r} I got {_got!r}."
```
```wrong
def read_token(header):
    if header and header.lower().startswith("bearer"):
        return header[7:]
    return None
```
:::

::: exercise admin-only "Only for admins"
Finish `needs(role)`. It makes a dependency: without a known token the answer is 401, with another role 403, and otherwise it returns the name of the user. An admin may also do everything that a member may.

```starter
from typing import Annotated
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.testclient import TestClient

USERS = {"a": ("ana", "member"), "c": ("cleo", "admin")}
app = FastAPI()

def needs(role):
    def check(x_token: Annotated[str | None, Header()] = None):
        return "?"
    return check

@app.get("/club")
def club(name: Annotated[str, Depends(needs("member"))]):
    return {"hello": name}

@app.get("/office")
def office(name: Annotated[str, Depends(needs("admin"))]):
    return {"boss": name}

print(TestClient(app).get("/club", headers={"X-Token": "a"}).json())
```
hint: First 401 if `x_token` isn't in `USERS`.
hint: Then: is it the right role, or an admin? If not, 403.
```solution
from typing import Annotated
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.testclient import TestClient

USERS = {"a": ("ana", "member"), "c": ("cleo", "admin")}
app = FastAPI()

def needs(role):
    def check(x_token: Annotated[str | None, Header()] = None):
        if x_token not in USERS:
            raise HTTPException(401, "who are you?")
        name, has = USERS[x_token]
        if has not in (role, "admin"):
            raise HTTPException(403, f"only for {role}s")
        return name
    return check

@app.get("/club")
def club(name: Annotated[str, Depends(needs("member"))]):
    return {"hello": name}

@app.get("/office")
def office(name: Annotated[str, Depends(needs("admin"))]):
    return {"boss": name}

print(TestClient(app).get("/club", headers={"X-Token": "a"}).json())
```

```tests
_c = TestClient(app, raise_server_exceptions=False)
_get = lambda path, token=None: _c.get(path, headers={"X-Token": token} if token else {})
# The member
assert _get("/club", "a").json() == {"hello": "ana"}, f"Ana in the club gives {_get('/club', 'a').text}."
assert _get("/office", "a").status_code == 403, f"Ana in the office gives {_get('/office', 'a').status_code}."
# The admin may do both
assert _get("/office", "c").json() == {"boss": "cleo"} and _get("/club", "c").json() == {"hello": "cleo"}, "An admin may enter the club too."
# Strangers
assert [_get(_p, _t).status_code for _p in ("/club", "/office") for _t in (None, "x")] == [401] * 4, "Without a known token, it should be 401."
```
```wrong
from typing import Annotated
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.testclient import TestClient

USERS = {"a": ("ana", "member"), "c": ("cleo", "admin")}
app = FastAPI()

def needs(role):
    def check(x_token: Annotated[str | None, Header()] = None):
        name, has = USERS.get(x_token, ("nobody", None))
        if has != role:
            raise HTTPException(403, f"only for {role}s")
        return name
    return check

@app.get("/club")
def club(name: Annotated[str, Depends(needs("member"))]):
    return {"hello": name}

@app.get("/office")
def office(name: Annotated[str, Depends(needs("admin"))]):
    return {"boss": name}
```
:::

::: exercise find-leak "Find the leak"
This API has a mistake: people can read the invoices of others. Write `test_invoices(app)` with a test client. It must pass for a good app, and fail for the leaky one. Ana's token is `ana`, Bo's is `bo`. Invoice 1 belongs to Ana, and invoice 2 to Bo. Then repair the app as well.

```starter
from typing import Annotated
from fastapi import FastAPI, Header, HTTPException
from fastapi.testclient import TestClient

INVOICES = {1: {"owner": "ana", "total": 10}, 2: {"owner": "bo", "total": 99}}
app = FastAPI()

@app.get("/invoices/{number}")
def invoice(number: int, x_token: Annotated[str, Header()]):
    if x_token not in ("ana", "bo"):
        raise HTTPException(401)
    if number not in INVOICES:
        raise HTTPException(404)
    return INVOICES[number]

def test_invoices(app):
    client = TestClient(app)
    assert client.get("/invoices/1", headers={"X-Token": "ana"}).json()["total"] == 10
```
hint: What should Ana get for `/invoices/2`? Test that it isn't 200.
hint: In the app: `INVOICES[number]["owner"] != x_token` is a reason for a 404.
```solution
from typing import Annotated
from fastapi import FastAPI, Header, HTTPException
from fastapi.testclient import TestClient

INVOICES = {1: {"owner": "ana", "total": 10}, 2: {"owner": "bo", "total": 99}}
app = FastAPI()

@app.get("/invoices/{number}")
def invoice(number: int, x_token: Annotated[str, Header()]):
    if x_token not in ("ana", "bo"):
        raise HTTPException(401)
    if number not in INVOICES or INVOICES[number]["owner"] != x_token:
        raise HTTPException(404)
    return INVOICES[number]

def test_invoices(app):
    client = TestClient(app)
    assert client.get("/invoices/1", headers={"X-Token": "ana"}).json()["total"] == 10
    assert client.get("/invoices/2", headers={"X-Token": "ana"}).status_code == 404
    assert client.get("/invoices/1", headers={"X-Token": "bo"}).status_code == 404
    assert client.get("/invoices/1", headers={"X-Token": "guess"}).status_code == 401

test_invoices(app)
```

```tests
def _leaky(kind):
    made = FastAPI()
    @made.get("/invoices/{number}")
    def invoice(number: int, x_token: Annotated[str, Header()]):
        if x_token not in ("ana", "bo") and kind != "strangers":
            raise HTTPException(401)
        if number not in INVOICES:
            raise HTTPException(404)
        if kind == "strangers" and x_token in ("ana", "bo") and INVOICES[number]["owner"] != x_token:
            raise HTTPException(404)
        return INVOICES[number]
    return made
def _notices(made):
    try:
        test_invoices(made)
    except Exception:
        return True
    return False
_c = TestClient(app)
_get = lambda n, t: _c.get(f"/invoices/{n}", headers={"X-Token": t}).status_code
# The app is repaired
assert _get(1, "ana") == 200 and _get(2, "bo") == 200, "People should still see their own invoices."
assert _get(2, "ana") in (403, 404) and _get(1, "bo") in (403, 404), "Ana can still read Bo's invoice."
# Your test passes for the repaired app
test_invoices(app)
# And it notices the leak
assert _notices(_leaky("members")), "Your test passes for an app in which Ana can read Bo's invoice."
assert _notices(_leaky("strangers")), "Your test passes for an app in which strangers can read invoices."
```
```wrong
from typing import Annotated
from fastapi import FastAPI, Header, HTTPException
from fastapi.testclient import TestClient

INVOICES = {1: {"owner": "ana", "total": 10}, 2: {"owner": "bo", "total": 99}}
app = FastAPI()

@app.get("/invoices/{number}")
def invoice(number: int, x_token: Annotated[str, Header()]):
    if x_token not in ("ana", "bo"):
        raise HTTPException(401)
    if number not in INVOICES or INVOICES[number]["owner"] != x_token:
        raise HTTPException(404)
    return INVOICES[number]

def test_invoices(app):
    client = TestClient(app)
    assert client.get("/invoices/1", headers={"X-Token": "ana"}).json()["total"] == 10
    assert client.get("/invoices/2", headers={"X-Token": "bo"}).json()["total"] == 99
    assert client.get("/invoices/9", headers={"X-Token": "ana"}).status_code == 404
```
:::

## Quiz

```quiz
? What's the difference between 401 and 403?
- They mean the same :: The other program has to react differently.
+ 401: I don't know who you are. 403: I know you, and you may not do this :: With 401, signing in helps.
- 401 is for pages, 403 for APIs :: Both are for both.

? Someone steals the database with tokens. Why is it good that you only stored hashes?
- Then the tokens expire :: They don't do that by themselves.
+ From a hash, nobody can work out the token :: So the stolen list opens no doors.
- Hashes are smaller :: That's not what it's for.

? Which test says the most about your security?
- "Ana can read her own note" :: Also true if everyone can read everything.
+ "Bo can't read Ana's note" :: Test what has to be refused.
- "The page loads within a second" :: That's about speed.
```
