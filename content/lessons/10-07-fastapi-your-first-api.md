---
id: 10.7
title: FastAPI: your first API
summary: Build a service for other programs, with documentation that writes itself.
before: how the web works (lesson 10.1), type hints (lesson 5.9) and decorators (lesson 6.5)
related: 5.9, 6.14, 10.1, 10.2, 10.8
source: FA002 | FastAPI Documentation | Sebastián Ramírez | First Steps, Path Parameters, and Query Parameters | https://fastapi.tiangolo.com/tutorial/first-steps/
---

## What it is and when to use it

An **API** is a website for programs. There are no pages, but data, nearly always JSON. An app on your phone, a web page with a lot of JavaScript, another company: they all ask an API for data.

**FastAPI** is made for that. Its idea: you already write type hints. If a function says `number: int`, then FastAPI knows that the address needs a whole number there. It checks, converts, and gives a clear error if it's wrong. And it makes a page with documentation out of it, on which you can try everything.

When do you take what?

- An API: **FastAPI**.
- Pages for people, made on the server: **Flask** or **Django**.
- A large site with an API on the side: Django, or both next to each other.

### Run it on your own computer

In your virtual environment: `python -m pip install "fastapi[standard]"`. Put your code in `main.py`, and then:

- `fastapi dev main.py`
- open `http://127.0.0.1:8000/docs`: there's your documentation
- stop it with Ctrl+C

In the code boxes on this page, FastAPI's test client plays the part of the other program.

## The syntax

```syntax
from fastapi import FastAPI

app = FastAPI(title="Tea shop")

@app.get("/teas/{number}")
def read_tea(number: int, cups: int = 1):
    return {"number": number, "cups": cups}
---
app = FastAPI(title="Tea shop") :: Your app. The title appears in the documentation.
@app.get("/teas/{number}") :: For GET. Also: `post`, `put`, `patch` and `delete`. Braces mark the part that changes.
number: int :: It's in the address, so it's a **path parameter**. The hint makes it a real number.
cups: int = 1 :: It isn't in the address, so it's a **query parameter**: `/teas/3?cups=2`. It has a default, so it's optional.
return {"number": number, "cups": cups} :: Becomes JSON. Lists, data classes and Pydantic models work too.
```

### def or async def?

- `async def` if you use `await` in it, with libraries that support that.
- `def` for everything else, and also when you're not sure. FastAPI then runs it in a separate thread, so that one slow request doesn't block the others.

Never do something slow in an `async def` without `await`: then everybody waits ([[6.14|lesson 6.14]]).

## Examples

### Hello, API

```python "Two addresses"
from fastapi import FastAPI
from fastapi.testclient import TestClient

app = FastAPI()
TEAS = {1: "Green", 2: "Mint"}

@app.get("/")
def home():
    return {"message": "welcome"}

@app.get("/teas/{number}")
def read_tea(number: int, cups: int = 1):
    return {"tea": TEAS.get(number), "cups": cups, "price": cups * 2.5}

client = TestClient(app)
print(client.get("/").json())
print(client.get("/teas/2?cups=3").json())
```
```output
{'message': 'welcome'}
{'tea': 'Mint', 'cups': 3, 'price': 7.5}
```

### Mistakes are explained

```python "What if it isn't a number?"
from fastapi import FastAPI
from fastapi.testclient import TestClient

app = FastAPI()

@app.get("/teas/{number}")
def read_tea(number: int, cups: int = 1):
    return {"number": number, "cups": cups}

client = TestClient(app)
reply = client.get("/teas/green?cups=2.5")
print(reply.status_code)
for problem in reply.json()["detail"]:
    print(problem["loc"], "-", problem["msg"])
```
```output
422
['path', 'number'] - Input should be a valid integer, unable to parse string as an integer
['query', 'cups'] - Input should be a valid integer, unable to parse string as an integer
```

Status **422** means: I understand your request, but the data isn't right. You didn't write a single check for this. Your function isn't even called.

### Choices, lists and limits

```python "More from the hints"
from enum import StrEnum
from typing import Annotated

from fastapi import FastAPI, Query
from fastapi.testclient import TestClient

app = FastAPI()

class Size(StrEnum):
    small = "small"
    large = "large"

@app.get("/search")
def search(
    q: Annotated[str, Query(min_length=2)],
    size: Size = Size.small,
    tag: Annotated[list[str], Query()] = [],
    page: Annotated[int, Query(ge=1, le=100)] = 1,
    hot: bool = True,
):
    return {"q": q, "size": size, "tag": tag, "page": page, "hot": hot}

client = TestClient(app)
print(client.get("/search?q=mint&size=large&tag=new&tag=bio&hot=no").json())
for address in ["/search", "/search?q=m", "/search?q=mint&size=huge", "/search?q=mint&page=0"]:
    print(address, "->", client.get(address).json()["detail"][0]["msg"])
```
```output
{'q': 'mint', 'size': 'large', 'tag': ['new', 'bio'], 'page': 1, 'hot': False}
/search -> Field required
/search?q=m -> String should have at least 2 characters
/search?q=mint&size=huge -> Input should be 'small' or 'large'
/search?q=mint&page=0 -> Input should be greater than or equal to 1
```

`Annotated[int, Query(ge=1, le=100)]` is the type with extra rules: at least 1 (**g**reater or **e**qual), at most 100. An enum allows a few choices only, and for a `bool`, words such as yes, no, on and off work too. (A list as a default value is fine here: FastAPI makes a copy for each request.)

### A realistic one: a small service, and its documentation

```python "Read, add, delete"
from itertools import count

from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

app = FastAPI(title="Notes", version="1.0")
notes, numbers = {}, count(1)

@app.get("/notes")
def read_notes(contains: str = "") -> dict[int, str]:
    """All notes, or only those with this text in them."""
    return {number: text for number, text in notes.items() if contains in text}

@app.post("/notes", status_code=201)
def add_note(text: str) -> dict[str, int | str]:
    """Add a note."""
    number = next(numbers)
    notes[number] = text
    return {"number": number, "text": text}

@app.delete("/notes/{number}", status_code=204)
def delete_note(number: int) -> None:
    """Delete a note."""
    if number not in notes:
        raise HTTPException(404, f"there's no note {number}")
    del notes[number]

client = TestClient(app)
client.post("/notes", params={"text": "call Bo"})
print(client.post("/notes", params={"text": "buy tea"}).json())
print(client.get("/notes?contains=tea").json())
print(client.delete("/notes/1").status_code, client.delete("/notes/1").json())

docs = client.get("/openapi.json").json()
for path, methods in docs["paths"].items():
    for method, about in methods.items():
        print(f"{method:6} {path:16} {about['description']}")
```
```output
{'number': 2, 'text': 'buy tea'}
{'2': 'buy tea'}
204 {'detail': "there's no note 1"}
get    /notes           All notes, or only those with this text in them.
post   /notes           Add a note.
delete /notes/{number}  Delete a note.
```

Your docstrings are in the documentation. `/openapi.json` describes the whole API in a standard form, **OpenAPI**. The page `/docs` is made from it, and other tools can make a client from it, in any language.

For errors, you *raise* an `HTTPException`. So it also works from a function that's called by your function.

> **Try this:** a text in the address isn't the right place for a long note. In the [[10.8|next lesson]], it goes in the body.

## Common mistakes

### The order of the addresses

```python wrong "me isn't a number"
from fastapi import FastAPI
from fastapi.testclient import TestClient

app = FastAPI()

@app.get("/users/{number}")
def read_user(number: int):
    return {"user": number}

@app.get("/users/me")
def read_me():
    return {"user": "you"}

print(TestClient(app).get("/users/me").json()["detail"][0]["msg"])
```
```output
Input should be a valid integer, unable to parse string as an integer
```

FastAPI takes the first one that fits, and `/users/{number}` fits. Put the fixed address `/users/me` first.

### Forgetting the hint

Without a hint, `number` in `def read_tea(number):` is a text: `"2"`. Then `TEAS.get(number)` finds nothing. Always write the types.

### Data in a variable

It's the same story as with Flask: `notes = {}` is empty after a restart, and each server process has its own. [[10.9|Lesson 10.9]] uses a database.

### Returning an error with status 200

```still wrong "All is well?"
if number not in notes:
    return {"error": "not found"}
```

The other program sees status 200, and thinks that all went well. Raise an `HTTPException` with the right status.

## Exercises

::: exercise convert-api "An API that converts"
Make an `app` with the address `/to-fahrenheit/{celsius}`. It takes a decimal number, and returns `{"celsius": ..., "fahrenheit": ...}`. With the query parameter `digits` (0 to 5, and 1 by default) you choose how many decimals the answer has.

```starter
from typing import Annotated
from fastapi import FastAPI, Query
from fastapi.testclient import TestClient

app = FastAPI()

print(TestClient(app).get("/to-fahrenheit/21.5").json())
```
hint: `celsius: float` in the function, and `{celsius}` in the address.
hint: `digits: Annotated[int, Query(ge=0, le=5)] = 1`
```solution
from typing import Annotated
from fastapi import FastAPI, Query
from fastapi.testclient import TestClient

app = FastAPI()

@app.get("/to-fahrenheit/{celsius}")
def convert(celsius: float, digits: Annotated[int, Query(ge=0, le=5)] = 1):
    return {"celsius": celsius, "fahrenheit": round(celsius * 9 / 5 + 32, digits)}

print(TestClient(app).get("/to-fahrenheit/21.5").json())
```

```tests
_c = TestClient(app)
# Above and below zero
assert _c.get("/to-fahrenheit/21.5").json() == {"celsius": 21.5, "fahrenheit": 70.7}, f"I got {_c.get('/to-fahrenheit/21.5').json()}."
assert _c.get("/to-fahrenheit/-40").json()["fahrenheit"] == -40
# Another number of decimals
assert _c.get("/to-fahrenheit/36.66?digits=2").json()["fahrenheit"] == 97.99, f"With digits=2 I got {_c.get('/to-fahrenheit/36.66?digits=2').json()}."
# Wrong input
assert _c.get("/to-fahrenheit/warm").status_code == 422, "'warm' isn't a number, so the status should be 422."
assert _c.get("/to-fahrenheit/1?digits=9").status_code == 422, "digits=9 should be refused."
```
```wrong
from typing import Annotated
from fastapi import FastAPI, Query
from fastapi.testclient import TestClient

app = FastAPI()

@app.get("/to-fahrenheit/{celsius}")
def convert(celsius: float, digits: int = 1):
    return {"celsius": celsius, "fahrenheit": round(celsius * 9 / 5 + 32, digits)}
```
:::

::: exercise find-product "Found, or 404"
Make the address `/products/{code}`. It returns the product as `{"code": ..., "name": ..., "price": ...}`. The code may be typed in small or capital letters. If it doesn't exist, the answer is a 404 with the detail `no product XYZ` (with the code in capitals).

```starter
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

app = FastAPI()
PRODUCTS = {"GRN": ("Green tea", 2.5), "MNT": ("Mint tea", 3.0)}

@app.get("/products/{code}")
def product(code: str):
    return PRODUCTS[code]

print(TestClient(app).get("/products/GRN").json())
```
hint: `code = code.upper()` first.
hint: `raise HTTPException(404, f"no product {code}")`
```solution
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

app = FastAPI()
PRODUCTS = {"GRN": ("Green tea", 2.5), "MNT": ("Mint tea", 3.0)}

@app.get("/products/{code}")
def product(code: str):
    code = code.upper()
    if code not in PRODUCTS:
        raise HTTPException(404, f"no product {code}")
    name, price = PRODUCTS[code]
    return {"code": code, "name": name, "price": price}

print(TestClient(app).get("/products/grn").json())
```

```tests
_c = TestClient(app, raise_server_exceptions=False)
# Capitals and small letters
for _code in ["GRN", "grn"]:
    assert _c.get(f"/products/{_code}").json() == {"code": "GRN", "name": "Green tea", "price": 2.5}, f"For {_code} I got {_c.get(f'/products/{_code}').text}."
# Not there
_r = _c.get("/products/xyz")
assert _r.status_code == 404, f"For an unknown code I got status {_r.status_code}."
assert _r.json() == {"detail": "no product XYZ"}, f"The answer is {_r.json()}."
```
```wrong
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

app = FastAPI()
PRODUCTS = {"GRN": ("Green tea", 2.5), "MNT": ("Mint tea", 3.0)}

@app.get("/products/{code}")
def product(code: str):
    code = code.upper()
    if code not in PRODUCTS:
        return {"detail": f"no product {code}"}
    name, price = PRODUCTS[code]
    return {"code": code, "name": name, "price": price}
```
:::

::: exercise paged-list "A list in pages"
Make the address `/items`. There are 25 items, `0` to `24`. With the query parameters `skip` (0 or more, 0 by default) and `limit` (1 to 10, 5 by default), it returns `{"items": [...], "total": 25, "next": ...}`. `next` is the value of `skip` for the next page, or `null` if this is the last page.

```starter
from typing import Annotated
from fastapi import FastAPI, Query
from fastapi.testclient import TestClient

app = FastAPI()
ITEMS = list(range(25))

@app.get("/items")
def items():
    return {"items": ITEMS}

print(TestClient(app).get("/items").json())
```
hint: `ITEMS[skip:skip + limit]`
hint: There's a next page if `skip + limit < len(ITEMS)`. In JSON, `None` becomes `null`.
```solution
from typing import Annotated
from fastapi import FastAPI, Query
from fastapi.testclient import TestClient

app = FastAPI()
ITEMS = list(range(25))

@app.get("/items")
def items(skip: Annotated[int, Query(ge=0)] = 0, limit: Annotated[int, Query(ge=1, le=10)] = 5):
    end = skip + limit
    return {"items": ITEMS[skip:end], "total": len(ITEMS), "next": end if end < len(ITEMS) else None}

print(TestClient(app).get("/items").json())
```

```tests
_c = TestClient(app)
# The first page
assert _c.get("/items").json() == {"items": [0, 1, 2, 3, 4], "total": 25, "next": 5}, f"I got {_c.get('/items').json()}."
# In the middle and at the end
assert _c.get("/items?skip=10&limit=3").json() == {"items": [10, 11, 12], "total": 25, "next": 13}
assert _c.get("/items?skip=20").json()["next"] is None, "At skip=20 with 5 per page, there's no next page."
# Following the pages gives everything, once
_all, _next = [], 0
for _ in range(20):
    if _next is None: break
    _r = _c.get(f"/items?skip={_next}&limit=10").json()
    _all += _r["items"]; _next = _r["next"]
assert _all == list(range(25)), f"If I follow all the pages, I get {_all}."
# Limits
assert [_c.get(f"/items?{_q}").status_code for _q in ("skip=-1", "limit=0", "limit=11")] == [422, 422, 422], "skip=-1, limit=0 and limit=11 should be refused."
```
```wrong
from typing import Annotated
from fastapi import FastAPI, Query
from fastapi.testclient import TestClient

app = FastAPI()
ITEMS = list(range(25))

@app.get("/items")
def items(skip: Annotated[int, Query(ge=0)] = 0, limit: Annotated[int, Query(ge=1, le=10)] = 5):
    return {"items": ITEMS[skip:skip + limit], "total": len(ITEMS), "next": skip + limit}
```
:::

## Quiz

```quiz
? In `@app.get("/shops/{city}")` with `def shops(city: str, open_now: bool = False)`, what is `open_now`?
- A part of the address :: Only `city` is between braces.
+ A query parameter: `/shops/oslo?open_now=yes` :: What isn't in the address comes from the query.
- Something for the body :: A simple type never comes from the body by itself.

? Someone asks for `/teas/green`, and your function has `number: int`. What happens?
- Your function gets the text "green" :: The hint counts here.
+ They get a 422 with an explanation, and your function isn't called :: FastAPI checks it first.
- Your program stops :: One wrong request never stops the server.

? Where does the page `/docs` come from?
- You write it in HTML :: You don't have to do anything.
+ FastAPI makes it, from your addresses, hints and docstrings :: So it's never out of date.
- From a website with documentation :: It's made by your own app.
```
