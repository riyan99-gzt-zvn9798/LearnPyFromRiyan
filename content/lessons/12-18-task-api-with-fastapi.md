---
id: 12.18
title: A task API with FastAPI
summary: A service that an app on your phone could use: with users, tokens, filters, and tests for everything.
before: FastAPI (lessons 10.7 to 10.10)
related: 7.10, 7.13, 10.8, 10.9, 10.10, 10.15, 12.7
source: FA003 | Full Stack FastAPI and PostgreSQL | Sebastián Ramírez | the layout of the backend | https://github.com/fastapi/full-stack-fastapi-template
source: FA002 | FastAPI Documentation | Sebastián Ramírez | Request Body, and Dependencies | https://fastapi.tiangolo.com/tutorial/dependencies/
source: GE010 | Architecture Patterns with Python | Harry J.W. Percival and Bob Gregory | Our First Use Case: Flask API and Service Layer | https://www.cosmicpython.com/book/chapter_04_service_layer.html
---

## What you'll make

```still "What another program can do with it"
POST   /users                   make an account, and get a token
POST   /tasks                   add a task
GET    /tasks?done=false&tag=home&sort=due
PATCH  /tasks/7                 change a part of it
DELETE /tasks/7
GET    /summary                 how many, how many done, how many too late
```

It's the to-do list from [[12.7|project 12.7]] again, but this time as a service: for many users at once, and for every kind of app. Each user only sees their own tasks.

An API is a promise to other programmers. They can't see your code, only what goes in and what comes out. So this project is about being precise: which data is good, which error comes when, and tests that show it.

| File | What's in it |
|---|---|
| `models.py` | the tables (SQLAlchemy) |
| `schemas.py` | what goes in and comes out (Pydantic) |
| `service.py` | the rules: what can you do with tasks? |
| `main.py` | addresses, status codes, who are you? |

`service.py` doesn't know anything about HTTP. It could just as well be used by a program for the terminal.

## Step by step

### Step 1: what's a good task?

::: exercise api-schema "The model for new tasks"
Write the Pydantic model `TaskIn`:

- `title`: a text. Spaces around it are taken off, and after that it has 1 to 100 characters.
- `due`: a date, or `None` (that's also the default)
- `tags`: a list of texts, empty by default. They become small letters without spaces around them, without doubles, and sorted. Empty ones are left out. At most 5 are allowed.
- Fields that aren't known are refused.

```starter
from datetime import date
from pydantic import BaseModel, ConfigDict, Field, field_validator

class TaskIn(BaseModel):
    title: str

print(TaskIn(title=" Paint the door ", due="2027-03-01", tags=["Home", "home "]))
```
hint: `model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)` does two of these things at once, before the length is checked.
hint: `@field_validator("tags")` with `sorted({tag.strip().lower() for tag in tags} - {""})`, and a `ValueError` if there are more than 5.
```solution
from datetime import date
from pydantic import BaseModel, ConfigDict, Field, field_validator

class TaskIn(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=100)
    due: date | None = None
    tags: list[str] = []

    @field_validator("tags")
    @classmethod
    def tidy(cls, tags):
        tidied = sorted({tag.strip().lower() for tag in tags} - {""})
        if len(tidied) > 5:
            raise ValueError("at most 5 tags")
        return tidied

print(TaskIn(title=" Paint the door ", due="2027-03-01", tags=["Home", "home "]))
```

```tests
from pydantic import ValidationError as _VE
def _wrong(**data):
    try:
        return f"no error, but {TaskIn(**data)}"
    except _VE as _problem:
        return {_e["loc"][0] for _e in _problem.errors()}
# Only a title
_t = TaskIn(title="  tea ")
assert _t.model_dump() == {"title": "tea", "due": None, "tags": []}, f"I got {_t.model_dump()}."
# The title
assert _wrong(title="   ") == {"title"}, f"A title of only spaces isn't a title. I got {_wrong(title='   ')}."
assert _wrong(title="x" * 101) == {"title"} and TaskIn(title=" " + "x" * 100 + " ").title == "x" * 100 and _wrong() == {"title"}
# The date
assert TaskIn(title="a", due="2027-03-01").due == date(2027, 3, 1) and _wrong(title="a", due="soon") == {"due"}
# Tags
assert TaskIn(title="a", tags=["Work", " home", "HOME", "", "work"]).tags == ["home", "work"], f"I got {TaskIn(title='a', tags=['Work', ' home', 'HOME', '', 'work']).tags}."
assert _wrong(title="a", tags=list("abcdef")) == {"tags"} and len(TaskIn(title="a", tags=["a", "A", "b", "c", "d", "e"]).tags) == 5, "6 tags of which 2 are the same are 5 tags, and that's allowed."
assert TaskIn(title="a").tags is not TaskIn(title="b").tags
# Unknown fields
assert _wrong(title="a", done=True) == {"done"}, "A field that isn't known, such as `done`, should be refused."
```
```wrong
from datetime import date
from pydantic import BaseModel, Field, field_validator

class TaskIn(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    due: date | None = None
    tags: list[str] = Field(default=[], max_length=5)

    @field_validator("title")
    @classmethod
    def strip(cls, title):
        return title.strip()

    @field_validator("tags")
    @classmethod
    def tidy(cls, tags):
        return sorted({tag.strip().lower() for tag in tags})
```
:::

### Step 2: find what's asked for

::: exercise api-find "Filters that work together"
Write `find(db, owner, done=None, text="", sort="id")`. It returns a list with the tasks of this owner. With `done=True` or `done=False`, only those. With a `text`, only tasks that have it in the title, whatever the capitals. `sort="due"` puts the earliest date first, and tasks without a date at the end. With the same date, and with `sort="id"`, the lowest number comes first. Do it all in one query.

```starter
from datetime import date
from sqlalchemy import create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

class Base(DeclarativeBase):
    pass

class Task(Base):
    __tablename__ = "tasks"
    id: Mapped[int] = mapped_column(primary_key=True)
    owner: Mapped[str]
    title: Mapped[str]
    due: Mapped[date | None]
    done: Mapped[bool] = mapped_column(default=False)

def find(db, owner, done=None, text="", sort="id"):
    return db.scalars(select(Task)).all()
```
hint: Begin with `query = select(Task).where(Task.owner == owner)`, and make it longer with each filter.
hint: `Task.title.icontains(text, autoescape=True)` doesn't look at capitals.
hint: `query.order_by(Task.due.is_(None), Task.due, Task.id)`: `False` comes before `True`.
```solution
from datetime import date
from sqlalchemy import create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

class Base(DeclarativeBase):
    pass

class Task(Base):
    __tablename__ = "tasks"
    id: Mapped[int] = mapped_column(primary_key=True)
    owner: Mapped[str]
    title: Mapped[str]
    due: Mapped[date | None]
    done: Mapped[bool] = mapped_column(default=False)

def find(db, owner, done=None, text="", sort="id"):
    query = select(Task).where(Task.owner == owner)
    if done is not None:
        query = query.where(Task.done == done)
    if text:
        query = query.where(Task.title.icontains(text, autoescape=True))
    if sort == "due":
        query = query.order_by(Task.due.is_(None), Task.due)
    return db.scalars(query.order_by(Task.id)).all()
```

```tests
from sqlalchemy import event as _event
_e = create_engine("sqlite://"); Base.metadata.create_all(_e); _db = Session(_e)
_db.add_all([Task(owner="ana", title="Paint the door", due=date(2027, 3, 1)), Task(owner="ana", title="call Bo", done=True), Task(owner="bo", title="Paint a cat"),
             Task(owner="ana", title="Buy paint", due=date(2027, 2, 1)), Task(owner="ana", title="100% tea", due=date(2027, 3, 1), done=True)])
_db.commit()
_ids = lambda *a, **k: [_t.id for _t in find(_db, *a, **k)]
# Only your own
assert _ids("ana") == [1, 2, 4, 5] and _ids("bo") == [3] and _ids("cleo") == [], f"The tasks of ana are {_ids('ana')}."
# Done or not
assert _ids("ana", done=True) == [2, 5] and _ids("ana", done=False) == [1, 4], f"With done=False I got {_ids('ana', done=False)}. Note that False is something else than None."
# A text
assert _ids("ana", text="PAINT") == [1, 4], f"For PAINT I got {_ids('ana', text='PAINT')}."
assert _ids("ana", text="%") == [5], "A % in the text is an ordinary sign."
# The order
assert _ids("ana", sort="due") == [4, 1, 5, 2], f"Sorted by date I got {_ids('ana', sort='due')}. Tasks without a date come last."
# Everything together, in one query
_seen = []
_event.listen(_e, "before_cursor_execute", lambda c, cur, statement, *rest: _seen.append(statement))
assert _ids("ana", done=False, text="paint", sort="due") == [4, 1] and len(_seen) == 1, f"It should take one query, and you asked {len(_seen)}."
```
```wrong
from datetime import date
from sqlalchemy import create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

class Base(DeclarativeBase):
    pass

class Task(Base):
    __tablename__ = "tasks"
    id: Mapped[int] = mapped_column(primary_key=True)
    owner: Mapped[str]
    title: Mapped[str]
    due: Mapped[date | None]
    done: Mapped[bool] = mapped_column(default=False)

def find(db, owner, done=None, text="", sort="id"):
    query = select(Task).where(Task.owner == owner)
    if done:
        query = query.where(Task.done == done)
    if text:
        query = query.where(Task.title.like(f"%{text}%"))
    query = query.order_by(Task.due if sort == "due" else Task.id)
    return db.scalars(query).all()
```
:::

### Step 3: who are you?

::: exercise api-token "Tokens"
Write the class `Tokens`. `give(name)` makes an account for that name, and returns a new random token. If the name exists already, it raises a `ValueError`. `who(token)` returns the name, or `None`. The tokens themselves may not be kept: only their fingerprint, with SHA-256.

```starter
import hashlib
import secrets

class Tokens:
    def __init__(self):
        self.names = {}

    def give(self, name):
        return name

    def who(self, token):
        return self.names.get(token)

tokens = Tokens()
token = tokens.give("ana")
print(tokens.who(token), tokens.who("guess"))
```
hint: `hashlib.sha256(token.encode()).hexdigest()` is the fingerprint. Use it as the key in the dictionary.
```solution
import hashlib
import secrets

class Tokens:
    def __init__(self):
        self.names = {}

    @staticmethod
    def fingerprint(token):
        return hashlib.sha256(token.encode()).hexdigest()

    def give(self, name):
        if name in self.names.values():
            raise ValueError(f"{name} exists already")
        token = secrets.token_urlsafe(32)
        self.names[self.fingerprint(token)] = name
        return token

    def who(self, token):
        return self.names.get(self.fingerprint(token))

tokens = Tokens()
token = tokens.give("ana")
print(tokens.who(token), tokens.who("guess"))
```

```tests
_t = Tokens()
_a, _b = _t.give("ana"), _t.give("bo")
# The right name
assert _t.who(_a) == "ana" and _t.who(_b) == "bo", "who should find the name that belongs to the token."
assert _t.who("guess") is None and _t.who("") is None and _t.who("ana") is None
# Tokens that nobody can guess
assert len(_a) >= 32 and _a != _b and Tokens().give("ana") != _a, "Each token should be random, with at least 32 characters."
# A name only once
try:
    _t.give("ana")
except ValueError:
    pass
else:
    raise AssertionError("The name ana exists already. That should give a ValueError.")
# The tokens aren't kept
assert _a not in str(vars(_t)), "If someone steals your data, they have all the tokens. Only keep the fingerprints."
assert all(len(_k) == 64 for _k in _t.names) or len(_t.names) == 2
```
```wrong
import secrets

class Tokens:
    def __init__(self):
        self.names = {}

    def give(self, name):
        token = secrets.token_urlsafe(32)
        self.names[token] = name
        return token

    def who(self, token):
        return self.names.get(token)
```
:::

## The whole program

Install `"fastapi[standard]"`, `sqlalchemy` and `pytest`. Then make these files, and next to them in `tasks` an empty file `__init__.py`, which makes it a package:

```project tasks/__init__.py "Empty"
```

```project tasks/models.py "The tables"
from datetime import date

from sqlalchemy import JSON, ForeignKey, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(40), unique=True)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    tasks: Mapped[list["Task"]] = relationship(back_populates="owner", cascade="all, delete-orphan")


class Task(Base):
    __tablename__ = "tasks"
    id: Mapped[int] = mapped_column(primary_key=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    title: Mapped[str] = mapped_column(String(100))
    due: Mapped[date | None]
    done: Mapped[bool] = mapped_column(default=False)
    tags: Mapped[list[str]] = mapped_column(JSON, default=list)
    owner: Mapped[User] = relationship(back_populates="tasks")
```

```project tasks/schemas.py "What goes in and comes out"
from datetime import date
from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, ConfigDict, Field


def tidy(tags: list[str]) -> list[str]:
    """Small letters, sorted, no doubles, and not too many."""
    tidied = sorted({tag.strip().lower() for tag in tags} - {""})
    if len(tidied) > 5:
        raise ValueError("at most 5 tags")
    return tidied


Title = Annotated[str, Field(min_length=1, max_length=100)]
Tags = Annotated[list[str], AfterValidator(tidy)]


class In(BaseModel):
    """For everything that comes from outside: strict about what it doesn't know."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class UserIn(In):
    name: str = Field(pattern=r"^[a-z][a-z0-9_-]{1,39}$", examples=["ana"])


class TaskIn(In):
    title: Title
    due: date | None = None
    tags: Tags = []


class TaskChange(In):
    """All fields may be left out. What isn't sent, stays as it is."""

    title: Title = ""
    due: date | None = None
    tags: Tags = []
    done: bool = False


class TaskOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    due: date | None
    done: bool
    tags: list[str]


class Token(BaseModel):
    token: str


class Summary(BaseModel):
    total: int
    done: int
    too_late: int


class Filters(In):
    """The query parameters of GET /tasks."""

    done: bool | None = None
    text: str = ""
    tag: str = ""
    sort: Literal["id", "due"] = "id"
    skip: int = Field(default=0, ge=0)
    limit: int = Field(default=20, ge=1, le=100)
```

```project tasks/service.py "The rules"
"""What you can do with users and tasks. Nothing here knows about HTTP."""
import hashlib
import secrets
from datetime import date

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .models import Task, User
from .schemas import Filters, Summary, TaskChange, TaskIn


class NotFound(Exception):
    pass


class NameTaken(Exception):
    pass


def fingerprint(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def register(db: Session, name: str) -> str:
    """Makes an account. Returns the token, which is shown only this once."""
    token = secrets.token_urlsafe(32)
    db.add(User(name=name, token_hash=fingerprint(token)))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise NameTaken(name) from None
    return token


def user_of(db: Session, token: str) -> User | None:
    return db.scalar(select(User).where(User.token_hash == fingerprint(token)))


def add(db: Session, user: User, data: TaskIn) -> Task:
    task = Task(owner=user, **data.model_dump())
    db.add(task)
    db.commit()
    return task


def get(db: Session, user: User, number: int) -> Task:
    """Only your own. Someone else's task doesn't exist, as far as you know."""
    task = db.scalar(select(Task).where(Task.id == number, Task.owner == user))
    if task is None:
        raise NotFound(number)
    return task


def find(db: Session, user: User, filters: Filters) -> list[Task]:
    query = select(Task).where(Task.owner == user)
    if filters.done is not None:
        query = query.where(Task.done == filters.done)
    if filters.text:
        query = query.where(Task.title.icontains(filters.text, autoescape=True))
    if filters.tag:
        query = query.where(func.json(Task.tags).contains(f'"{filters.tag.lower()}"', autoescape=True))
    if filters.sort == "due":
        query = query.order_by(Task.due.is_(None), Task.due)
    return list(db.scalars(query.order_by(Task.id).offset(filters.skip).limit(filters.limit)))


def change(db: Session, user: User, number: int, data: TaskChange) -> Task:
    task = get(db, user, number)
    for name, value in data.model_dump(exclude_unset=True).items():
        setattr(task, name, value)
    db.commit()
    return task


def delete(db: Session, user: User, number: int) -> None:
    db.delete(get(db, user, number))
    db.commit()


def summary(db: Session, user: User, today: date) -> Summary:
    late = Task.due < today
    total, done, too_late = db.execute(
        select(func.count(), func.count().filter(Task.done), func.count().filter(late, ~Task.done)).where(Task.owner == user)).one()
    return Summary(total=total, done=done, too_late=too_late)
```

```project tasks/main.py "The addresses"
import os
from contextlib import asynccontextmanager
from datetime import date
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query, Request
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from . import service
from .models import Base, Task, User
from .schemas import Filters, Summary, TaskChange, TaskIn, TaskOut, Token, UserIn

engine = create_engine(os.environ.get("DATABASE_URL", "sqlite:///tasks.db"))


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)
    yield


app = FastAPI(title="Tasks", version="1.0", lifespan=lifespan)


# ----- what the pages need ----------------------------------------------------

def get_db():
    with Session(engine) as db:
        yield db


def get_today() -> date:
    return date.today()


Db = Annotated[Session, Depends(get_db)]


def current_user(db: Db, sent: Annotated[HTTPAuthorizationCredentials, Depends(HTTPBearer())]) -> User:
    user = service.user_of(db, sent.credentials)
    if user is None:
        raise HTTPException(401, "unknown token")
    return user


Me = Annotated[User, Depends(current_user)]


@app.exception_handler(service.NotFound)
def not_found(request: Request, problem: service.NotFound):
    return JSONResponse({"detail": "no such task"}, status_code=404)


@app.exception_handler(service.NameTaken)
def name_taken(request: Request, problem: service.NameTaken):
    return JSONResponse({"detail": f"the name {problem} is taken"}, status_code=409)


# ----- the pages --------------------------------------------------------------

@app.post("/users", status_code=201)
def register(user: UserIn, db: Db) -> Token:
    """Make an account. Keep the token: you can't ask for it again."""
    return Token(token=service.register(db, user.name))


@app.post("/tasks", status_code=201, response_model=TaskOut)
def add(data: TaskIn, me: Me, db: Db) -> Task:
    return service.add(db, me, data)


@app.get("/tasks", response_model=list[TaskOut])
def find(filters: Annotated[Filters, Query()], me: Me, db: Db) -> list[Task]:
    return service.find(db, me, filters)


@app.get("/tasks/{number}", response_model=TaskOut)
def read(number: int, me: Me, db: Db) -> Task:
    return service.get(db, me, number)


@app.patch("/tasks/{number}", response_model=TaskOut)
def change(number: int, data: TaskChange, me: Me, db: Db) -> Task:
    """Change only the fields that you send."""
    return service.change(db, me, number, data)


@app.delete("/tasks/{number}", status_code=204)
def delete(number: int, me: Me, db: Db) -> None:
    service.delete(db, me, number)


@app.get("/summary")
def summary(me: Me, db: Db, today: Annotated[date, Depends(get_today)]) -> Summary:
    return service.summary(db, me, today)
```

- The errors `NotFound` and `NameTaken` are from the service. In one place, `main.py` says which status belongs to them. So not a single page has to think about it.
- `get_today` looks like an unnecessary function. But in a test you can replace it, and then it's 1 March for ever.
- `change` uses `exclude_unset`: with `{"due": null}` you take the date away, and without `due` it stays.

And the tests:

```project tests/test_api.py "Two users, who don't see each other's things"
from datetime import date

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from tasks.main import app, get_db, get_today
from tasks.models import Base


@pytest.fixture
def api(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'test.db'}")
    Base.metadata.create_all(engine)

    def test_db():
        with Session(engine) as db:
            yield db

    app.dependency_overrides = {get_db: test_db, get_today: lambda: date(2027, 3, 1)}
    yield TestClient(app)
    app.dependency_overrides = {}
    engine.dispose()


@pytest.fixture
def login(api):
    def make(name):
        client = TestClient(app)
        client.headers["Authorization"] = f"Bearer {api.post('/users', json={'name': name}).json()['token']}"
        return client
    return make


def test_add_and_read(login):
    ana = login("ana")
    reply = ana.post("/tasks", json={"title": " Paint the door ", "due": "2027-03-05", "tags": ["Home", "home"]})
    assert reply.status_code == 201
    assert reply.json() == {"id": 1, "title": "Paint the door", "due": "2027-03-05", "done": False, "tags": ["home"]}
    assert ana.get("/tasks/1").json() == reply.json()


@pytest.mark.parametrize("data", [{}, {"title": ""}, {"title": "x", "due": "soon"}, {"title": "x", "owner_id": 2}])
def test_bad_tasks(login, data):
    assert login("ana").post("/tasks", json=data).status_code == 422


def test_change_only_what_was_sent(login):
    ana = login("ana")
    ana.post("/tasks", json={"title": "a", "due": "2027-03-05", "tags": ["x"]})
    assert ana.patch("/tasks/1", json={"done": True}).json() == {"id": 1, "title": "a", "due": "2027-03-05", "done": True, "tags": ["x"]}
    assert ana.patch("/tasks/1", json={"due": None}).json()["due"] is None
    assert ana.patch("/tasks/1", json={"title": ""}).status_code == 422


def test_filters(login):
    ana = login("ana")
    for title, due, tags in [("Paint door", "2027-03-09", ["home"]), ("Call Bo", None, ["work", "home"]), ("Buy paint", "2027-03-02", [])]:
        ana.post("/tasks", json={"title": title, "due": due, "tags": tags})
    ana.patch("/tasks/2", json={"done": True})

    def numbers(query):
        return [task["id"] for task in ana.get(f"/tasks?{query}").json()]

    assert numbers("") == [1, 2, 3]
    assert numbers("sort=due") == [3, 1, 2]
    assert numbers("done=false") == [1, 3]
    assert numbers("text=PAINT&sort=due") == [3, 1]
    assert numbers("tag=home") == [1, 2] and numbers("tag=hom") == []
    assert numbers("skip=1&limit=1") == [2]
    assert ana.get("/tasks?sort=title").status_code == 422


def test_summary(login):
    ana = login("ana")
    for due in ["2027-02-28", "2027-02-28", "2027-03-01", None]:
        ana.post("/tasks", json={"title": "x", "due": due})
    ana.patch("/tasks/1", json={"done": True})
    assert ana.get("/summary").json() == {"total": 4, "done": 1, "too_late": 1}


def test_other_people(api, login):
    ana, bo = login("ana"), login("bo")
    ana.post("/tasks", json={"title": "a secret"})
    assert bo.get("/tasks").json() == []
    assert bo.get("/summary").json()["total"] == 0
    for reply in [bo.get("/tasks/1"), bo.patch("/tasks/1", json={"done": True}), bo.delete("/tasks/1")]:
        assert reply.status_code == 404
    assert ana.get("/tasks/1").json()["done"] is False


def test_every_page_but_one_needs_a_token(api):
    for path, methods in app.openapi()["paths"].items():
        for method in methods:
            if path != "/users":
                reply = api.request(method, path.replace("{number}", "1"), headers={"Authorization": "Bearer guess"})
                assert reply.status_code == 401, (method, path)


def test_a_name_only_once(api):
    assert api.post("/users", json={"name": "ana"}).status_code == 201
    assert api.post("/users", json={"name": "ana"}).status_code == 409
    assert api.post("/users", json={"name": "Not a name!"}).status_code == 422
```

```terminal project "Run the tests"
$ python -m pytest -q
...........                                                              [100%]
11 passed in 1.18s
```

Start it with `python -m uvicorn tasks.main:app --reload`, and open `http://127.0.0.1:8000/docs`. There you can try everything: first make a user, then click on *Authorize*, and paste the token.

```download 12-18-task-api-with-fastapi "All the files"
Unpack them, and run the tests first.
```

## Go further

- A page or an app that uses it. Even [[12.7|the to-do command]] could: with `httpx` instead of a file.
- Tasks that come back each week. What happens if you tick one off?
- Share a task with someone else. Think about the rules first: who may change it, who may delete it?
- A new token, for when you've lost the old one. How do you know that it's really you?
- Change a table without losing data, with Alembic.
