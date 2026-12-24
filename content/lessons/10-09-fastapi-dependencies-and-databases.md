---
id: 10.9
title: FastAPI: dependencies and databases
summary: Let FastAPI hand each function what it needs: a database session, settings, the current user.
before: validating data (lesson 10.8), SQLAlchemy (lesson 10.4) and generators (lesson 6.2)
related: 6.7, 7.13, 10.4, 10.8, 10.10
source: FA002 | FastAPI Documentation | Sebastián Ramírez | Dependencies | https://fastapi.tiangolo.com/tutorial/dependencies/
source: FA003 | Full Stack FastAPI and PostgreSQL | Sebastián Ramírez | the layout of the backend | https://github.com/fastapi/full-stack-fastapi-template
---

## What it is and when to use it

Nearly every page needs a session with the database. Many need to know who's signed in. You could begin each function with the same five lines. In FastAPI, you say what you need, as an argument: "give me a session". FastAPI makes it, passes it, and tidies it up afterwards.

That's **dependency injection**, and you know it already from [[7.13|lesson 7.13]]: hand over from outside what a function needs. The great advantage comes with testing. You tell FastAPI, "in this test, use another database", and you don't have to change a single function.

## The syntax

```syntax
from typing import Annotated
from fastapi import Depends

def get_db():
    with Session(engine) as db:
        yield db

Db = Annotated[Session, Depends(get_db)]

@app.get("/tasks/{number}")
def read(number: int, db: Db):
    return db.get(Task, number)
---
def get_db(): :: A dependency is an ordinary function. FastAPI calls it for each request.
yield db :: What your page gets. The part below the `yield` runs after the answer, as in a context manager.
Db = Annotated[Session, Depends(get_db)] :: A short name: "a Session, and you get it from `get_db`".
db: Db :: And that's all you write in your page.
```

A dependency can have arguments too: a path or query parameter, a header, or another dependency. If two parts of one request need the same dependency, it's called only once.

In a test: `app.dependency_overrides[get_db] = other_function`.

## Examples

### Something that you need everywhere

```python "Pages, for every list"
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.testclient import TestClient
from pydantic import BaseModel

app = FastAPI()

class Page(BaseModel):
    skip: int = 0
    limit: int = 10

def get_page(page: Annotated[int, Query(ge=1)] = 1, size: Annotated[int, Query(ge=1, le=50)] = 2) -> Page:
    return Page(skip=(page - 1) * size, limit=size)

PageDep = Annotated[Page, Depends(get_page)]

@app.get("/teas")
def teas(page: PageDep):
    return ["green", "mint", "black", "ginger", "chai"][page.skip:][:page.limit]

@app.get("/cakes")
def cakes(page: PageDep):
    return ["apple", "carrot", "lemon"][page.skip:][:page.limit]

client = TestClient(app)
print(client.get("/teas?page=2").json(), client.get("/cakes?page=1&size=3").json())
print(client.get("/cakes?page=0").status_code)
```
```output
['black', 'ginger'] ['apple', 'carrot', 'lemon']
422
```

The checks for `page` and `size` are in one place, and both lists have them. They're also in the documentation of both.

### Before and after

```python "The order of things"
from typing import Annotated

from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

app = FastAPI()

def get_db():
    print("open")
    try:
        yield "a connection"
    finally:
        print("close")

@app.get("/")
def home(db: Annotated[str, Depends(get_db)]):
    print("work with", db)
    return "done"

print(TestClient(app).get("/").json())
```
```output
open
work with a connection
close
done
```

With `try` and `finally`, it's closed after an error as well.

### With a real database

```given database.py "The tables"
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column


class Base(DeclarativeBase):
    pass


class Task(Base):
    __tablename__ = "tasks"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    done: Mapped[bool] = mapped_column(default=False)


engine = create_engine("sqlite:///tasks.db")


def get_db():
    with Session(engine) as db:
        yield db
```

```given main.py "The API"
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import Base, Task, engine, get_db

Db = Annotated[Session, Depends(get_db)]


class TaskIn(BaseModel):
    title: str = Field(min_length=1, max_length=100)


class TaskOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    done: bool


@asynccontextmanager
async def lifespan(app):
    Base.metadata.create_all(engine)           # when the server starts
    yield                                      # below this: when it stops


app = FastAPI(lifespan=lifespan)


def get_task(number: int, db: Db) -> Task:
    task = db.get(Task, number)
    if task is None:
        raise HTTPException(404, "no such task")
    return task


TaskDep = Annotated[Task, Depends(get_task)]


@app.post("/tasks", status_code=201)
def add(data: TaskIn, db: Db) -> TaskOut:
    task = Task(title=data.title)
    db.add(task)
    db.commit()
    return task


@app.get("/tasks")
def everything(db: Db, done: bool | None = None) -> list[TaskOut]:
    query = select(Task).order_by(Task.id)
    if done is not None:
        query = query.where(Task.done == done)
    return db.scalars(query).all()


@app.post("/tasks/{number}/done")
def finish(task: TaskDep, db: Db) -> TaskOut:
    task.done = True
    db.commit()
    return task


@app.delete("/tasks/{number}", status_code=204)
def delete(task: TaskDep, db: Db) -> None:
    db.delete(task)
    db.commit()
```

```python "Use it"
from fastapi.testclient import TestClient

from main import app

with TestClient(app) as client:
    for title in ["paint the door", "call Bo"]:
        client.post("/tasks", json={"title": title})
    print(client.post("/tasks/1/done").json())
    print(client.get("/tasks?done=false").json())
    print(client.delete("/tasks/2").status_code, client.post("/tasks/2/done").json())
    print(client.post("/tasks", json={"title": ""}).status_code)
```
```output
{'id': 1, 'title': 'paint the door', 'done': True}
[{'id': 2, 'title': 'call Bo', 'done': False}]
204 {'detail': 'no such task'}
422
```

Look at `get_task`: a dependency that uses another one. It finds the task or gives a 404, so `finish` and `delete` don't have to think about that. The session in `get_task` and the one in `finish` are the same.

`from_attributes=True` lets Pydantic read from an object, and not only from a dictionary. So you can return a `Task`, and it becomes a `TaskOut`. With `with TestClient(app)`, the `lifespan` runs too: the start and the stop of the server.

### A realistic one: test with another database

```python "dependency_overrides"
import pytest
from pathlib import Path

Path("test_tasks.py").write_text('''
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from database import Base, get_db
from main import app


@pytest.fixture
def client(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'test.db'}")
    Base.metadata.create_all(engine)

    def get_test_db():
        with Session(engine) as db:
            yield db

    app.dependency_overrides[get_db] = get_test_db
    yield TestClient(app)
    app.dependency_overrides.clear()
    engine.dispose()


def test_starts_empty(client):
    assert client.get("/tasks").json() == []


def test_add_and_finish(client):
    number = client.post("/tasks", json={"title": "x"}).json()["id"]
    assert client.post(f"/tasks/{number}/done").json()["done"] is True


def test_still_empty_for_the_next_one(client):
    assert client.get("/tasks").json() == []


def test_unknown(client):
    assert client.delete("/tasks/1").status_code == 404
''', encoding="utf-8")

pytest.main(["-q", "--no-header", "test_tasks.py"])
```
```output
....                                                                     [100%]
4 passed in 0.07s
```

Each test gets an empty database of its own, and `main.py` doesn't know about it. You can do the same with a dependency that sends mail or asks another service for something.

> **Try this:** write a test that checks that `?done=true` only gives finished tasks.

## How a larger project looks

```still "Layers, from the outside to the inside"
app/
    main.py          makes the app, and adds the routers
    api/tasks.py     addresses, status codes: an APIRouter, like a blueprint in Flask
    schemas.py       Pydantic: what goes in and out
    crud.py          functions that talk to the database
    models.py        SQLAlchemy: the tables
    core/config.py   settings from environment variables
tests/
```

With `router = APIRouter(prefix="/tasks", tags=["tasks"])` you group addresses, and `app.include_router(router)` adds them. Begin with one file, and split when it gets too full.

## Common mistakes

### Calling the function yourself

```python wrong "Depends wants the function"
from fastapi import Depends, FastAPI

app = FastAPI()

def get_name():
    return "Ana"

@app.get("/")
def home(name=Depends(get_name())):
    return name
```
```output
Traceback (most recent call last):
  File "main.py", line 8, in <module>
    @app.get("/")
     ~~~~~~~^^^^^
  (lines inside Python's libraries left out)
TypeError: 'Ana' is not a callable object
```

Write `Depends(get_name)`, without brackets. FastAPI calls it, once for each request.

### One session for everyone

`db = Session(engine)` at the top of your program is shared by all requests, at the same time. Then the changes of one visitor get mixed up with those of another. One session for each request, through a dependency.

### Slow database calls in `async def`

SQLAlchemy as you use it here doesn't know `await`. In an `async def`, each query stops the whole server for a moment. Use plain `def`, as in this lesson. Then FastAPI runs it in a thread.

## Exercises

::: exercise header-dep "A key in the header"
Write a dependency `check_key`. It reads the header `X-Key`, and raises a 401 with the detail `wrong key` if it isn't `"secret"`. Use it for `/report`, which returns `{"sales": 100}`. `/` stays open for everyone.

```starter
from typing import Annotated
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.testclient import TestClient

app = FastAPI()

@app.get("/")
def home():
    return "open"

@app.get("/report")
def report():
    return {"sales": 100}

print(TestClient(app).get("/report").json())
```
hint: `def check_key(x_key: Annotated[str | None, Header()] = None):` FastAPI makes `X-Key` of `x_key`.
hint: If you don't need the result: `@app.get("/report", dependencies=[Depends(check_key)])`.
```solution
import secrets
from typing import Annotated
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.testclient import TestClient

app = FastAPI()

def check_key(x_key: Annotated[str | None, Header()] = None):
    if x_key is None or not secrets.compare_digest(x_key, "secret"):
        raise HTTPException(401, "wrong key")

@app.get("/")
def home():
    return "open"

@app.get("/report", dependencies=[Depends(check_key)])
def report():
    return {"sales": 100}

print(TestClient(app).get("/report", headers={"X-Key": "secret"}).json())
```

```tests
_c = TestClient(app)
# Open for everyone
assert _c.get("/").status_code == 200
# With the right key
assert _c.get("/report", headers={"X-Key": "secret"}).json() == {"sales": 100}
# With a wrong key, or none
for _h in [{"X-Key": "guess"}, {}]:
    _r = _c.get("/report", headers=_h)
    assert _r.status_code == 401 and _r.json() == {"detail": "wrong key"}, f"With the headers {_h} I got {_r.status_code} {_r.text}."
```
```wrong
from typing import Annotated
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.testclient import TestClient

app = FastAPI()

def check_key(x_key: Annotated[str, Header()]):
    if x_key != "secret":
        raise HTTPException(401, "wrong key")

@app.get("/")
def home():
    return "open"

@app.get("/report", dependencies=[Depends(check_key)])
def report():
    return {"sales": 100}
```
:::

::: exercise override-clock "Swap the clock"
`/open` tells if the shop is open: from 9 up to 17 o'clock. It uses the dependency `get_hour`. Write `status_at(hour)`, which asks the app, as if it were that hour, and returns `True` or `False`. Use `dependency_overrides`, and make sure that the app is back to normal afterwards.

```starter
from datetime import datetime
from typing import Annotated
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

app = FastAPI()

def get_hour():
    return datetime.now().hour

@app.get("/open")
def is_open(hour: Annotated[int, Depends(get_hour)]):
    return 9 <= hour < 17

def status_at(hour):
    return TestClient(app).get("/open").json()

print(status_at(12), status_at(3))
```
hint: `app.dependency_overrides[get_hour] = lambda: hour`
hint: `try: ... finally: app.dependency_overrides.clear()`
```solution
from datetime import datetime
from typing import Annotated
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

app = FastAPI()

def get_hour():
    return datetime.now().hour

@app.get("/open")
def is_open(hour: Annotated[int, Depends(get_hour)]):
    return 9 <= hour < 17

def status_at(hour):
    app.dependency_overrides[get_hour] = lambda: hour
    try:
        return TestClient(app).get("/open").json()
    finally:
        app.dependency_overrides.clear()

print(status_at(12), status_at(3))
```

```tests
# Open and closed
assert [status_at(_h) for _h in (8, 9, 16, 17)] == [False, True, True, False], f"At 8, 9, 16 and 17 I got {[status_at(_h) for _h in (8, 9, 16, 17)]}."
# Through the app
assert app.routes and TestClient(app).get("/open").status_code == 200
# Back to normal
assert app.dependency_overrides == {}, "After status_at, the app still uses the pretended hour."
assert "dependency_overrides" in _source, "Use app.dependency_overrides."
```
```wrong
from datetime import datetime
from typing import Annotated
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

app = FastAPI()

def get_hour():
    return datetime.now().hour

@app.get("/open")
def is_open(hour: Annotated[int, Depends(get_hour)]):
    return 9 <= hour < 17

def status_at(hour):
    app.dependency_overrides[get_hour] = lambda: hour
    return TestClient(app).get("/open").json()
```
:::

::: exercise own-items "Find it, or 404"
Write the dependency `get_item`. It takes `number` from the address, and returns the item, or raises a 404. Use it for `GET /items/{number}`, which gives the item, and for `DELETE /items/{number}`, which removes it and answers with status 204.

```starter
from typing import Annotated
from fastapi import Depends, FastAPI, HTTPException
from fastapi.testclient import TestClient

app = FastAPI()
items = {1: {"id": 1, "name": "tea"}, 2: {"id": 2, "name": "pie"}}

@app.get("/items/{number}")
def read(number: int):
    return items[number]

print(TestClient(app).get("/items/1").json())
```
hint: `def get_item(number: int) -> dict:` FastAPI fills in `number` from the address of the page.
hint: `Item = Annotated[dict, Depends(get_item)]`, and then `def read(item: Item):`.
```solution
from typing import Annotated
from fastapi import Depends, FastAPI, HTTPException
from fastapi.testclient import TestClient

app = FastAPI()
items = {1: {"id": 1, "name": "tea"}, 2: {"id": 2, "name": "pie"}}

def get_item(number: int) -> dict:
    if number not in items:
        raise HTTPException(404, "no such item")
    return items[number]

Item = Annotated[dict, Depends(get_item)]

@app.get("/items/{number}")
def read(item: Item):
    return item

@app.delete("/items/{number}", status_code=204)
def delete(item: Item):
    del items[item["id"]]

print(TestClient(app).get("/items/1").json())
```

```tests
items.clear(); items.update({1: {"id": 1, "name": "tea"}, 2: {"id": 2, "name": "pie"}})
_c = TestClient(app, raise_server_exceptions=False)
assert "get_item" in globals(), "Write a function get_item."
# Read
assert _c.get("/items/2").json() == {"id": 2, "name": "pie"}
# Delete, once
assert _c.delete("/items/2").status_code == 204 and 2 not in items, "After DELETE, the item should be gone."
assert _c.delete("/items/2").status_code == 404, "Deleting it again should give a 404."
# Not there
assert _c.get("/items/9").status_code == 404 and _c.get("/items/tea").status_code == 422
# Both use the dependency
app.dependency_overrides[get_item] = lambda: {"id": 1, "name": "test"}
_name = _c.get("/items/77").json()
app.dependency_overrides.clear()
assert _name == {"id": 1, "name": "test"}, "GET doesn't use the dependency get_item."
```
```wrong
from typing import Annotated
from fastapi import Depends, FastAPI, HTTPException
from fastapi.testclient import TestClient

app = FastAPI()
items = {1: {"id": 1, "name": "tea"}, 2: {"id": 2, "name": "pie"}}

def get_item(number: int) -> dict:
    if number not in items:
        raise HTTPException(404, "no such item")
    return items[number]

@app.get("/items/{number}")
def read(number: int):
    return get_item(number)

@app.delete("/items/{number}", status_code=204)
def delete(number: int):
    get_item(number)
    del items[number]
```
:::

## Quiz

```quiz
? What does `Depends(get_db)` do?
- It calls `get_db` once, when the server starts :: It's called for each request.
+ It tells FastAPI to call `get_db` for each request, and pass the result :: And to tidy up after the `yield`.
- It opens the database file :: Your own function does that.

? How do you let a test use another database?
- Change `database.py` before each test :: And then change it back?
+ `app.dependency_overrides[get_db] = get_test_db` :: The app itself doesn't change.
- That isn't possible :: It's one of the best things about dependencies.

? Why `def`, and not `async def`, for pages with this kind of database call?
- `async def` doesn't work with a database :: It does, with special libraries.
+ In an `async def`, a slow query would hold up all the other requests :: A plain `def` runs in a thread.
- `def` is shorter to type :: That's true, but it isn't the reason.
```
