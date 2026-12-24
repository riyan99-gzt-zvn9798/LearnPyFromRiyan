---
id: 10.8
title: FastAPI: validating data
summary: Describe what your data looks like, and let Pydantic check everything that comes in.
before: your first API (lesson 10.7), classes (module 5) and type hints (lessons 5.9 and 6.8)
related: 5.10, 6.8, 10.7, 10.9
source: FA002 | FastAPI Documentation | Sebastián Ramírez | Request Body, Response Model, and Handling Errors | https://fastapi.tiangolo.com/tutorial/body/
---

## What it is and when to use it

Someone sends an order to your API as JSON. Is the name there? Is the amount a number, and is it above zero? Is the address complete? You could write twenty `if`s. With **Pydantic**, you describe once what an order looks like, in a class with type hints. Then you get for free:

- checking, and clear messages about what's wrong
- the right types: `"2026-12-24"` becomes a real `date`
- documentation

It looks like a data class ([[5.10|lesson 5.10]]). The difference: a data class believes you, and Pydantic checks. So use it at the edge of your program, where data comes in from outside. You can also use it without FastAPI, for a settings file, for instance.

## The syntax

```syntax
from pydantic import BaseModel, Field, field_validator

class Order(BaseModel):
    product: str = Field(min_length=2, max_length=50)
    amount: int = Field(default=1, ge=1, le=100)
    note: str | None = None

    @field_validator("product")
    @classmethod
    def clean(cls, value):
        return value.strip().lower()

@app.post("/orders", status_code=201)
def add(order: Order) -> Order:
    return order
---
class Order(BaseModel): :: The description. Each line is a field with a type.
Field(min_length=2, max_length=50) :: Extra rules. For numbers: `gt`, `ge`, `lt` and `le`. For text also `pattern=`.
note: str | None = None :: With a default, the field may be missing.
@field_validator("product") :: Your own check, or a clean-up. Raise a `ValueError` to refuse a value.
def add(order: Order) :: A model as an argument: FastAPI takes it from the **body**, as JSON.
-> Order :: The answer has this form. What isn't in it, isn't sent.
```

| Code | What it does |
|---|---|
| `Order(product="tea")` | makes one, and checks it |
| `Order.model_validate(data)` | the same, from a dictionary |
| `order.model_dump()` | back to a dictionary |
| `order.model_dump_json()` | to JSON text |
| `order.model_copy(update={...})` | a copy with changes |

## Examples

### Pydantic on its own

```python "It checks and converts"
from datetime import date

from pydantic import BaseModel, Field, ValidationError

class Booking(BaseModel):
    name: str = Field(min_length=1)
    day: date
    people: int = Field(ge=1, le=8)
    vegetarian: bool = False

booking = Booking(name="Ana", day="2026-12-24", people="4")
print(booking)
print(booking.day.year, booking.model_dump(mode="json"))

try:
    Booking(name="", day="tomorrow", people=20)
except ValidationError as problem:
    for error in problem.errors():
        print(error["loc"], "-", error["msg"])
```
```output
name='Ana' day=datetime.date(2026, 12, 24) people=4 vegetarian=False
2026 {'name': 'Ana', 'day': '2026-12-24', 'people': 4, 'vegetarian': False}
('name',) - String should have at least 1 character
('day',) - Input should be a valid date or datetime, input is too short
('people',) - Input should be less than or equal to 8
```

`"4"` became a 4, because nothing is lost by that. You get *all* the mistakes at once, not only the first. That's kind to whoever has to repair them.

### In the body of a request

```python "An order"
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field, field_validator

app = FastAPI()

class Line(BaseModel):
    product: str
    amount: int = Field(default=1, ge=1)

class Order(BaseModel):
    customer: str
    lines: list[Line] = Field(min_length=1)

    @field_validator("customer")
    @classmethod
    def no_empty_name(cls, value):
        if not value.strip():
            raise ValueError("who is it for?")
        return value.strip()

@app.post("/orders", status_code=201)
def add(order: Order):
    return {"for": order.customer, "items": sum(line.amount for line in order.lines)}

client = TestClient(app)
print(client.post("/orders", json={"customer": " Ana ", "lines": [{"product": "tea", "amount": 3}, {"product": "pie"}]}).json())

for bad in [{"customer": " ", "lines": []}, {"customer": "Bo", "lines": [{"product": "tea"}, {"amount": 0}]}]:
    reply = client.post("/orders", json=bad)
    print(reply.status_code, [(".".join(map(str, e["loc"][1:])), e["msg"]) for e in reply.json()["detail"]])
```
```output
{'for': 'Ana', 'items': 4}
422 [('customer', 'Value error, who is it for?'), ('lines', 'List should have at least 1 item after validation, not 0')]
422 [('lines.1.product', 'Field required'), ('lines.1.amount', 'Input should be greater than or equal to 1')]
```

Models fit in each other. The place of the mistake is precise: `lines.1.product` is the second line of the order.

### In, stored, and out

```python "Not everything goes out"
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel

app = FastAPI()

class UserIn(BaseModel):
    name: str
    password: str

class UserOut(BaseModel):
    id: int
    name: str

users = {}

@app.post("/users", status_code=201)
def register(user: UserIn) -> UserOut:
    number = len(users) + 1
    users[number] = {"id": number, "name": user.name, "password_hash": "scrypt:..."}
    return users[number]

@app.get("/users/{number}")
def read(number: int) -> UserOut:
    return users[number]

client = TestClient(app)
print(client.post("/users", json={"name": "ana", "password": "tea4two"}).json())
print(client.get("/users/1").json())
```
```output
{'id': 1, 'name': 'ana'}
{'id': 1, 'name': 'ana'}
```

The function returns the whole dictionary, with the hash. But the answer has the form of `UserOut`, so FastAPI leaves the rest out. Separate models for what comes in and what goes out are a simple protection against leaks.

### A realistic one: change only a part

```python "PATCH, and your own errors"
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field, model_validator

app = FastAPI()

class Event(BaseModel):
    title: str
    start: int = Field(ge=0, le=23)
    end: int = Field(ge=1, le=24)

    @model_validator(mode="after")
    def in_order(self):
        if self.end <= self.start:
            raise ValueError("the end must be after the start")
        return self

class EventPatch(BaseModel):
    title: str | None = None
    start: int | None = None
    end: int | None = None

class Overlap(Exception):
    def __init__(self, other):
        self.other = other

@app.exception_handler(Overlap)
def overlap(request: Request, problem: Overlap):
    return JSONResponse({"detail": f"overlaps with {problem.other.title}"}, status_code=409)

events = {1: Event(title="lunch", start=12, end=13), 2: Event(title="meeting", start=14, end=15)}

@app.patch("/events/{number}")
def change(number: int, patch: EventPatch) -> Event:
    if number not in events:
        raise HTTPException(404, "no such event")
    data = events[number].model_dump() | patch.model_dump(exclude_unset=True)
    try:
        new = Event.model_validate(data)
    except ValueError as problem:
        raise HTTPException(422, problem.errors()[0]["msg"]) from None
    for other_number, other in events.items():
        if other_number != number and new.start < other.end and other.start < new.end:
            raise Overlap(other)
    events[number] = new
    return new

client = TestClient(app)
for patch in [{"title": "long lunch"}, {"end": 14}, {"end": 15}, {"start": 20}]:
    reply = client.patch("/events/1", json=patch)
    print(patch, "->", reply.status_code, reply.json())
```
```output
{'title': 'long lunch'} -> 200 {'title': 'long lunch', 'start': 12, 'end': 13}
{'end': 14} -> 200 {'title': 'long lunch', 'start': 12, 'end': 14}
{'end': 15} -> 409 {'detail': 'overlaps with meeting'}
{'start': 20} -> 422 {'detail': 'Value error, the end must be after the start'}
```

`exclude_unset=True` gives only what was really sent. So you can tell "not mentioned" from "make it empty". The rules between fields are in `model_validator`, and the rule between events, with its own kind of error, is in the function. An `exception_handler` translates that error to a status in one place.

> **Try this:** let someone set the title to `null`. What happens now, and what would you want?

## Common mistakes

### Everything optional, to be safe

`name: str | None = None` for every field means that nothing is checked any more. Make required what you really need.

### Using one model for everything

One `User` with a password, an id and a flag `is_admin` for coming in *and* going out. Then someone sends `{"name": "x", "is_admin": true}`, and is an admin. Make a model for each purpose.

### Text that becomes a number

```python "Strict, if you need it"
from pydantic import BaseModel, ConfigDict, ValidationError

class Loose(BaseModel):
    code: int

class Strict(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    code: int

print(Loose(code="007", other=1))
try:
    Strict(code="007", other=1)
except ValidationError as problem:
    print([(e["loc"], e["msg"]) for e in problem.errors()])
```
```output
code=7
[(('code',), 'Input should be a valid integer'), (('other',), 'Extra inputs are not permitted')]
```

Normally, `"007"` becomes 7, and fields that aren't known are ignored. With `strict`, only a real number is accepted. With `extra="forbid"`, a typing mistake in the name of a field is noticed.

### Trusting that it's true

Pydantic checks the *form*. `"nobody@nowhere.xx"` looks like an address, and nobody lives there. Whether the product exists and whether this user may order it, you still have to check yourself.

## Exercises

::: exercise model-product "Describe a product"
Write the model `Product`: `name` (1 to 40 characters), `price` (more than 0), `tags` (a list of texts, empty by default) and `available` (true by default).

```starter
from pydantic import BaseModel, Field

class Product(BaseModel):
    name: str

print(Product(name="tea"))
```
hint: `price: float = Field(gt=0)`
hint: `tags: list[str] = []` is fine in Pydantic: each object gets its own list.
```solution
from pydantic import BaseModel, Field

class Product(BaseModel):
    name: str = Field(min_length=1, max_length=40)
    price: float = Field(gt=0)
    tags: list[str] = []
    available: bool = True

print(Product(name="tea", price=2.5))
```

```tests
from pydantic import ValidationError as _VE
def _fails(**data):
    try:
        Product(**data)
    except _VE as problem:
        return {e["loc"][0] for e in problem.errors()}
    return set()
# A good one, with the defaults
_p = Product(name="tea", price="2.5")
assert _p.model_dump() == {"name": "tea", "price": 2.5, "tags": [], "available": True}, f"I got {_p.model_dump()}."
# Bad ones
assert _fails(name="", price=1) == {"name"} and _fails(name="x" * 41, price=1) == {"name"}, "The name must have 1 to 40 characters."
assert _fails(name="tea", price=0) == {"price"} and _fails(name="tea", price=-1) == {"price"}, "The price must be more than 0."
assert _fails(name="tea") == {"price"}, "The price is required."
# Each product has its own tags
_p.tags.append("new")
assert Product(name="pie", price=1).tags == []
```
```wrong
from pydantic import BaseModel, Field

class Product(BaseModel):
    name: str = Field(max_length=40)
    price: float = Field(ge=0)
    tags: list[str] = []
    available: bool = True
```
:::

::: exercise password-rules "Your own check"
Write the model `Account` with `name` and `password`. The name is stored in small letters, without spaces around it. The password must have at least 8 characters and at least one digit. Use `field_validator`. The message for a password without a digit is `use at least one digit`.

```starter
from pydantic import BaseModel, Field, field_validator

class Account(BaseModel):
    name: str
    password: str

print(Account(name=" Ana ", password="tea"))
```
hint: `Field(min_length=8)` takes care of the length.
hint: In a validator, `raise ValueError("use at least one digit")`. And don't forget to return the value.
```solution
from pydantic import BaseModel, Field, field_validator

class Account(BaseModel):
    name: str
    password: str = Field(min_length=8)

    @field_validator("name")
    @classmethod
    def tidy(cls, value):
        return value.strip().lower()

    @field_validator("password")
    @classmethod
    def has_digit(cls, value):
        if not any(sign.isdigit() for sign in value):
            raise ValueError("use at least one digit")
        return value

print(Account(name=" Ana ", password="teatime42").name)
```

```tests
from pydantic import ValidationError as _VE
# The name is tidied up
_a = Account(name=" Ana ", password="teatime42")
assert _a.name == "ana" and _a.password == "teatime42", f"I got {_a!r}."
def _message(password):
    try:
        Account(name="x", password=password)
    except _VE as problem:
        return problem.errors()[0]["msg"]
# Too short
assert _message("tea42") is not None, "'tea42' is too short, but it's accepted."
# No digit
assert "use at least one digit" in (_message("teateatea") or ""), f"For a password without a digit, the message is {_message('teateatea')!r}."
```
```wrong
from pydantic import BaseModel, Field, field_validator

class Account(BaseModel):
    name: str
    password: str = Field(min_length=8)

    @field_validator("password")
    @classmethod
    def has_digit(cls, value):
        if not any(sign.isdigit() for sign in value):
            raise ValueError("use at least one digit")
```
:::

::: exercise in-and-out "Don't leak"
`POST /reviews` receives `{"text": ..., "stars": ..., "email": ...}`, with 1 to 5 stars. It saves everything in `reviews`, and answers with status 201 and only `id`, `text` and `stars`. `GET /reviews` gives a list in the same form. The email address must never go out.

```starter
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field

app = FastAPI()
reviews = []

@app.post("/reviews")
def add(review: dict):
    reviews.append(review)
    return review

print(TestClient(app).post("/reviews", json={"text": "nice", "stars": 5, "email": "ana@example.com"}).json())
```
hint: Two models: `ReviewIn` and `ReviewOut`.
hint: `-> ReviewOut` and `-> list[ReviewOut]` behind the functions.
```solution
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field

app = FastAPI()
reviews = []

class ReviewIn(BaseModel):
    text: str
    stars: int = Field(ge=1, le=5)
    email: str

class ReviewOut(BaseModel):
    id: int
    text: str
    stars: int

@app.post("/reviews", status_code=201)
def add(review: ReviewIn) -> ReviewOut:
    saved = {"id": len(reviews) + 1, **review.model_dump()}
    reviews.append(saved)
    return saved

@app.get("/reviews")
def everything() -> list[ReviewOut]:
    return reviews

print(TestClient(app).post("/reviews", json={"text": "nice", "stars": 5, "email": "ana@example.com"}).json())
```

```tests
reviews.clear()
_c = TestClient(app)
_r = _c.post("/reviews", json={"text": "nice", "stars": 5, "email": "ana@example.com"})
# Added
assert _r.status_code == 201, f"The status is {_r.status_code}."
assert _r.json() == {"id": 1, "text": "nice", "stars": 5}, f"The answer is {_r.json()}."
# The list, without the address
assert _c.get("/reviews").json() == [{"id": 1, "text": "nice", "stars": 5}], f"The list is {_c.get('/reviews').text}."
# But it is saved
assert "ana@example.com" in str(reviews), "The address should be saved in `reviews`."
# Six stars
assert _c.post("/reviews", json={"text": "wow", "stars": 6, "email": "x@example.com"}).status_code == 422
assert len(reviews) == 1
```
```wrong
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field

app = FastAPI()
reviews = []

class ReviewIn(BaseModel):
    text: str
    stars: int = Field(ge=1, le=5)
    email: str

@app.post("/reviews", status_code=201)
def add(review: ReviewIn):
    saved = {"id": len(reviews) + 1, **review.model_dump()}
    reviews.append(saved)
    return {"id": saved["id"], "text": review.text, "stars": review.stars}

@app.get("/reviews")
def everything():
    return reviews
```
:::

## Quiz

```quiz
? What's the difference between a data class and a Pydantic model?
- A model is faster :: Checking takes a little time.
+ A model checks and converts the values :: `Booking(people="4")` gives the number 4, and `"many"` an error.
- A data class can't have a default :: It can.

? Why a separate model for the answer?
- FastAPI requires it :: It works without one too.
+ So that things such as a password hash or an email address can't go out by accident :: Only the fields of that model are sent.
- To make the JSON smaller :: That's a small extra.

? With `PATCH`, someone sends `{"end": 15}`. What does `model_dump(exclude_unset=True)` give?
- All fields, with `None` for the others :: That's what you'd get without `exclude_unset`.
+ `{"end": 15}` :: Only what was really sent, so the rest stays as it was.
- An empty dictionary :: `end` was set.
```
