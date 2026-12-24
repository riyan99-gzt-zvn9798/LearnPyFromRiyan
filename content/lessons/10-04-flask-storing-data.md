---
id: 10.4
title: Flask: storing data
summary: Keep orders, users and messages in a database, with SQLAlchemy.
before: databases (lesson 7.5), classes and type hints (module 5), and Flask with forms (lesson 10.3)
related: 5.9, 7.5, 10.3, 10.6, 10.9, 10.12
source: FL004 | The Flask Mega-Tutorial | Miguel Grinberg | Part IV: Database | https://blog.miguelgrinberg.com/post/the-flask-mega-tutorial-part-iv-database
source: FL002 | Flask Documentation | Pallets | Patterns: SQLAlchemy in Flask, and Define and Access the Database | https://flask.palletsprojects.com/en/stable/patterns/sqlalchemy/
---

## What it is and when to use it

A list in your program is empty after a restart. So the data goes into a database. In [[7.5|lesson 7.5]] you wrote SQL yourself, and for small apps that's still fine.

**SQLAlchemy** lets you work with objects instead: a class for each table, an object for each row. That's called an **ORM**, an object-relational mapper. You write `order.customer = "Ana"`, and it makes the SQL. The advantages:

- Your data has a clear form, in one place, and your editor knows it.
- Values can't slip into the SQL, so there's no SQL injection.
- You begin with SQLite on your own computer, and switch to PostgreSQL on the server by changing one line.

You do still have to know what a table, a key and a join are. An ORM saves you typing, not thinking.

Install it with `python -m pip install sqlalchemy`. There's also an extension, Flask-SQLAlchemy, which takes some work off your hands. What you learn here works in the same way there, and in FastAPI too.

## The syntax

### A table is a class

```syntax
from sqlalchemy import ForeignKey, String, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship

class Base(DeclarativeBase):
    pass

class Order(Base):
    __tablename__ = "orders"
    id: Mapped[int] = mapped_column(primary_key=True)
    product: Mapped[str] = mapped_column(String(50))
    note: Mapped[str | None]
    amount: Mapped[int] = mapped_column(default=1)

engine = create_engine("sqlite:///shop.db")
Base.metadata.create_all(engine)
---
class Base(DeclarativeBase): :: All your tables inherit from this one.
__tablename__ = "orders" :: The name of the table in the database.
id: Mapped[int] = mapped_column(primary_key=True) :: Each row gets a number of its own.
product: Mapped[str] :: A column with text. It can't be empty.
note: Mapped[str | None] :: This one may be empty.
create_engine("sqlite:///shop.db") :: Which database? Here a file called `shop.db`. `"sqlite://"` is one in memory.
Base.metadata.create_all(engine) :: Makes the tables that aren't there yet.
```

### Create, read, update, delete

```syntax
with Session(engine) as db:
    db.add(Order(product="tea", amount=2))
    db.commit()

    order = db.get(Order, 1)
    order.amount = 3
    db.commit()

    big = db.scalars(select(Order).where(Order.amount > 2).order_by(Order.product)).all()
    db.delete(order)
    db.commit()
---
with Session(engine) as db: :: A **session**: a conversation with the database.
db.add(Order(product="tea", amount=2)) :: Create: a new row. It isn't saved yet.
db.commit() :: Now it is. Everything since the last commit is saved together, or nothing is.
db.get(Order, 1) :: Read: the row with number 1, or `None`.
order.amount = 3 :: Update: just change the object. The session notices.
select(Order).where(Order.amount > 2) :: Read: all rows that fit. It looks like Python, and it becomes SQL.
db.delete(order) :: Delete.
```

## Examples

### Without Flask first

```python "All four, one after the other"
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

class Base(DeclarativeBase):
    pass

class Order(Base):
    __tablename__ = "orders"
    id: Mapped[int] = mapped_column(primary_key=True)
    customer: Mapped[str]
    product: Mapped[str]
    amount: Mapped[int] = mapped_column(default=1)

    def __repr__(self):
        return f"<{self.id}: {self.amount} x {self.product} for {self.customer}>"

engine = create_engine("sqlite://")
Base.metadata.create_all(engine)

with Session(engine) as db:
    db.add_all([Order(customer="Ana", product="tea", amount=4), Order(customer="Bo", product="cake"), Order(customer="Ana", product="pie")])
    db.commit()

    print(db.scalars(select(Order).where(Order.customer == "Ana")).all())
    order = db.get(Order, 2)
    order.amount += 1
    db.delete(db.get(Order, 3))
    db.commit()

    print(db.scalars(select(Order).order_by(Order.amount)).all())
    print("cups and slices:", db.scalar(select(func.sum(Order.amount))))
    print(select(Order.customer).where(Order.amount > 2))
```
```output
[<1: 4 x tea for Ana>, <3: 1 x pie for Ana>]
[<2: 2 x cake for Bo>, <1: 4 x tea for Ana>]
cups and slices: 6
SELECT orders.customer 
FROM orders 
WHERE orders.amount > :amount_1
```

The last line shows the SQL that it makes. Where your value belongs, there's a placeholder: that's the protection against SQL injection.

### Two tables that belong together

```python "A customer has orders"
from sqlalchemy import ForeignKey, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship

class Base(DeclarativeBase):
    pass

class Customer(Base):
    __tablename__ = "customers"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(unique=True)
    orders: Mapped[list["Order"]] = relationship(back_populates="customer", cascade="all, delete-orphan")

class Order(Base):
    __tablename__ = "orders"
    id: Mapped[int] = mapped_column(primary_key=True)
    product: Mapped[str]
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"))
    customer: Mapped[Customer] = relationship(back_populates="orders")

engine = create_engine("sqlite://")
Base.metadata.create_all(engine)

with Session(engine) as db:
    ana = Customer(name="Ana", orders=[Order(product="tea"), Order(product="pie")])
    db.add_all([ana, Customer(name="Bo")])
    db.commit()

    for customer in db.scalars(select(Customer).order_by(Customer.name)):
        print(customer.name, [order.product for order in customer.orders])

    names = select(Customer.name).join(Customer.orders).where(Order.product == "pie")
    print("who ordered pie?", db.scalars(names).all())

    db.delete(ana)
    db.commit()
    print("orders left:", len(db.scalars(select(Order)).all()))
```
```output
Ana ['tea', 'pie']
Bo []
who ordered pie? ['Ana']
orders left: 0
```

`ForeignKey` is the column that refers to the other table. `relationship` isn't a column, but a convenience: `customer.orders` is a list, and `order.customer` an object. With `cascade`, the orders disappear together with the customer. Without it, you'd get an error, or orders without an owner.

### In Flask: one session for each request

```python "A list that survives a restart"
from flask import Flask, g, redirect, render_template_string, request, url_for
from sqlalchemy import create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

class Base(DeclarativeBase):
    pass

class Task(Base):
    __tablename__ = "tasks"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    done: Mapped[bool] = mapped_column(default=False)

def create_app():
    app = Flask(__name__)
    engine = create_engine("sqlite:///tasks.db")
    Base.metadata.create_all(engine)

    @app.before_request
    def open_session():
        g.db = Session(engine)

    @app.teardown_request
    def close_session(error):
        g.db.close()

    @app.get("/")
    def show():
        tasks = g.db.scalars(select(Task).order_by(Task.done, Task.id))
        return render_template_string("{% for t in tasks %}{{ t.id }} {{ t.title }}{{ ' (done)' if t.done }}; {% endfor %}", tasks=tasks)

    @app.post("/tasks")
    def add():
        g.db.add(Task(title=request.form["title"]))
        g.db.commit()
        return redirect(url_for("show"), 303)

    @app.post("/tasks/<int:number>/done")
    def finish(number):
        task = g.db.get(Task, number)
        if task is None:
            return "no such task", 404
        task.done = True
        g.db.commit()
        return redirect(url_for("show"), 303)

    return app

browser = create_app().test_client()
for title in ["paint the door", "call Bo"]:
    browser.post("/tasks", data={"title": title})
browser.post("/tasks/1/done")
print(browser.get("/").text)
print(browser.post("/tasks/99/done").status_code)

print("After a restart:", create_app().test_client().get("/").text)
```
```output
2 call Bo; 1 paint the door (done); 
404
After a restart: 2 call Bo; 1 paint the door (done); 
```

`g` is a place for things that belong to one request. Each request gets a session, and `teardown_request` closes it, also after an error. The second app is a new program that opens the same file, and the tasks are still there.

### A realistic one: pages, and a search

```python "A few at a time"
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

class Base(DeclarativeBase):
    pass

class Product(Base):
    __tablename__ = "products"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(index=True)
    price: Mapped[float]

engine = create_engine("sqlite://")
Base.metadata.create_all(engine)

def find(db, text="", page=1, size=3):
    """Returns (products, number of pages)."""
    query = select(Product)
    if text:
        query = query.where(Product.name.icontains(text, autoescape=True))
    total = db.scalar(select(func.count()).select_from(query.subquery()))
    rows = db.scalars(query.order_by(Product.price.desc(), Product.name).offset((page - 1) * size).limit(size)).all()
    return rows, -(-total // size)

with Session(engine) as db:
    for n, name in enumerate(["Green tea", "Mint tea", "Black tea", "Teapot", "Cake", "Iced tea", "Pie"]):
        db.add(Product(name=name, price=2 + n % 3))
    db.commit()

    for page in [1, 2]:
        rows, pages = find(db, "tea", page)
        print(f"page {page} of {pages}:", [f"{p.name} {p.price:.0f}" for p in rows])
```
```output
page 1 of 2: ['Black tea 4', 'Iced tea 4', 'Mint tea 3']
page 2 of 2: ['Green tea 2', 'Teapot 2']
```

You can build a query in steps. The database is only asked when you want the results. `limit` and `offset` fetch one page, so it doesn't matter if there are a million products. `index=True` makes searching for a name fast, just as the index at the back of a book.

> **Try this:** let `find` also accept a maximum price.

## Common mistakes

### Forgetting `commit`

```python wrong "Where's the tea?"
from sqlalchemy import create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

class Base(DeclarativeBase):
    pass

class Order(Base):
    __tablename__ = "orders"
    id: Mapped[int] = mapped_column(primary_key=True)
    product: Mapped[str]

engine = create_engine("sqlite:///shop.db")
Base.metadata.create_all(engine)

with Session(engine) as db:
    db.add(Order(product="tea"))

with Session(engine) as db:
    print(db.scalars(select(Order)).all())
```
```output
[]
```

Without `db.commit()`, everything is thrown away when the session closes.

### A query for each row

```still wrong "101 questions instead of one"
orders = db.scalars(select(Order)).all()          # 1 query
for order in orders:
    print(order.customer.name)                    # and one more for each order
```

The first time you ask for `order.customer`, SQLAlchemy gets it from the database. In a list of 100 orders, that's 100 small questions. Get them together: `select(Order).options(joinedload(Order.customer))`. This is called the **N+1 problem**, and it's the most common reason for slow pages. `create_engine(..., echo=True)` shows every query, so you can see it happen.

### Changing a table that exists already

`create_all` only makes *missing* tables. If you add a column to your class, nothing happens to the table that's there. While you're learning, delete the file and begin again. With real data, you use **migrations**: small scripts that change the table. The tool for that is Alembic (in Flask: Flask-Migrate). Django has it built in ([[10.12|lesson 10.12]]).

## Exercises

In these exercises, the tests make a database in memory, and pass a session to your function.

::: exercise crud-notes "Add, find, delete"
Write three functions. `add(db, text)` saves a note, and returns its number. `search(db, word)` returns a list with the texts that contain the word, in order of number. `delete(db, number)` deletes one, and returns `True`, or `False` if it isn't there.

```starter
from sqlalchemy import create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

class Base(DeclarativeBase):
    pass

class Note(Base):
    __tablename__ = "notes"
    id: Mapped[int] = mapped_column(primary_key=True)
    text: Mapped[str]

def add(db, text):
    return 0

def search(db, word):
    return []

def delete(db, number):
    return False
```
hint: After `db.commit()`, `note.id` has the number that the database gave it.
hint: `select(Note.text).where(Note.text.contains(word)).order_by(Note.id)`, with `db.scalars(...).all()`.
```solution
from sqlalchemy import create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

class Base(DeclarativeBase):
    pass

class Note(Base):
    __tablename__ = "notes"
    id: Mapped[int] = mapped_column(primary_key=True)
    text: Mapped[str]

def add(db, text):
    note = Note(text=text)
    db.add(note)
    db.commit()
    return note.id

def search(db, word):
    return db.scalars(select(Note.text).where(Note.text.contains(word)).order_by(Note.id)).all()

def delete(db, number):
    note = db.get(Note, number)
    if note is None:
        return False
    db.delete(note)
    db.commit()
    return True
```

```tests
_e = create_engine("sqlite:///_test.db")
Base.metadata.create_all(_e)
_db = Session(_e)
# Adding gives a number
assert [add(_db, _t) for _t in ["buy tea", "call Bo", "more tea"]] == [1, 2, 3], "add should return the number of the new note."
# Searching
assert list(search(_db, "tea")) == ["buy tea", "more tea"] and list(search(_db, "cola")) == [], f"For 'tea' I got {list(search(_db, 'tea'))}."
# Deleting
assert delete(_db, 1) is True and delete(_db, 1) is False, "The first time it should return True, and the second time False."
assert list(search(_db, "tea")) == ["more tea"]
# It's really saved
_other = Session(_e)
assert len(_other.scalars(select(Note)).all()) == 2, "Another session doesn't see the changes. Did you call commit?"
_db.close(); _other.close(); _e.dispose()
```
```wrong
from sqlalchemy import create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

class Base(DeclarativeBase):
    pass

class Note(Base):
    __tablename__ = "notes"
    id: Mapped[int] = mapped_column(primary_key=True)
    text: Mapped[str]

def add(db, text):
    note = Note(text=text)
    db.add(note)
    db.flush()
    return note.id

def search(db, word):
    return db.scalars(select(Note.text).where(Note.text.contains(word)).order_by(Note.id)).all()

def delete(db, number):
    note = db.get(Note, number)
    if note is None:
        return False
    db.delete(note)
    db.flush()
    return True
```
:::

::: exercise total-per-customer "Total per customer"
The class `Order` has `customer`, `amount` and `price`. Write `totals(db)`, which returns a list of `(customer, total)`, highest total first. Let the database do the adding up.

```starter
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

class Base(DeclarativeBase):
    pass

class Order(Base):
    __tablename__ = "orders"
    id: Mapped[int] = mapped_column(primary_key=True)
    customer: Mapped[str]
    amount: Mapped[int]
    price: Mapped[float]

def totals(db):
    return []
```
hint: `func.sum(Order.amount * Order.price)` with `.group_by(Order.customer)`.
hint: With several columns, use `db.execute(...)` instead of `db.scalars(...)`. Each row is like a tuple.
```solution
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

class Base(DeclarativeBase):
    pass

class Order(Base):
    __tablename__ = "orders"
    id: Mapped[int] = mapped_column(primary_key=True)
    customer: Mapped[str]
    amount: Mapped[int]
    price: Mapped[float]

def totals(db):
    total = func.sum(Order.amount * Order.price)
    query = select(Order.customer, total).group_by(Order.customer).order_by(total.desc())
    return [tuple(row) for row in db.execute(query)]
```

```tests
_e = create_engine("sqlite://")
Base.metadata.create_all(_e)
_db = Session(_e)
_db.add_all([Order(customer="Ana", amount=2, price=5), Order(customer="Bo", amount=1, price=18), Order(customer="Ana", amount=1, price=12)])
_db.commit()
# Highest first
assert [tuple(_r) for _r in totals(_db)] == [("Ana", 22), ("Bo", 18)], f"I got {totals(_db)}."
# In one query
from sqlalchemy import event as _event
_seen = []
_event.listen(_e, "before_cursor_execute", lambda conn, cursor, statement, *rest: _seen.append(statement))
totals(_db)
assert len(_seen) == 1 and "sum" in _seen[0].lower(), "Ask one question, with a sum in it."
```
```wrong
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

class Base(DeclarativeBase):
    pass

class Order(Base):
    __tablename__ = "orders"
    id: Mapped[int] = mapped_column(primary_key=True)
    customer: Mapped[str]
    amount: Mapped[int]
    price: Mapped[float]

def totals(db):
    result = {}
    for order in db.scalars(select(Order)):
        result[order.customer] = result.get(order.customer, 0) + order.amount * order.price
    return sorted(result.items(), key=lambda pair: -pair[1])
```
:::

::: exercise relation "Books and authors"
Write the classes `Author` (`id`, `name`) and `Book` (`id`, `title`, and a reference to its author). `author.books` is a list of books, and `book.author` is the author.

```starter
from sqlalchemy import ForeignKey, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship

class Base(DeclarativeBase):
    pass

class Author(Base):
    __tablename__ = "authors"
    id: Mapped[int] = mapped_column(primary_key=True)

class Book(Base):
    __tablename__ = "books"
    id: Mapped[int] = mapped_column(primary_key=True)
```
hint: In `Book`: `author_id: Mapped[int] = mapped_column(ForeignKey("authors.id"))`.
hint: And in both a `relationship(back_populates=...)`, with the name of the attribute on the other side.
```solution
from sqlalchemy import ForeignKey, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship

class Base(DeclarativeBase):
    pass

class Author(Base):
    __tablename__ = "authors"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    books: Mapped[list["Book"]] = relationship(back_populates="author")

class Book(Base):
    __tablename__ = "books"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    author_id: Mapped[int] = mapped_column(ForeignKey("authors.id"))
    author: Mapped[Author] = relationship(back_populates="books")
```

```tests
_e = create_engine("sqlite://")
Base.metadata.create_all(_e)
_db = Session(_e)
# Save an author with two books
_lee = Author(name="Lee", books=[Book(title="Rain"), Book(title="Snow")])
_db.add(_lee)
_db.commit()
_db.expire_all()
assert [_b.title for _b in _db.get(Author, 1).books] == ["Rain", "Snow"], "author.books should give both books."
# From the book to the author
assert _db.get(Book, 2).author.name == "Lee", "book.author should give the author."
# Adding from the side of the book
_db.add(Book(title="Wind", author=_lee))
_db.commit()
assert len(_lee.books) == 3, "A new book with author=lee should also be in lee.books."
# The tables are connected with a foreign key
assert Book.__table__.foreign_keys, "Book needs a column with a ForeignKey."
```
```wrong
from sqlalchemy import ForeignKey, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship

class Base(DeclarativeBase):
    pass

class Author(Base):
    __tablename__ = "authors"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    books: Mapped[list["Book"]] = relationship()

class Book(Base):
    __tablename__ = "books"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    author_id: Mapped[int] = mapped_column(ForeignKey("authors.id"))
```
:::

## Quiz

```quiz
? When is a new row really in the database?
- After `db.add(...)` :: Then it's only on the list.
+ After `db.commit()` :: Everything since the last commit is saved in one go.
- After closing the session :: Without a commit, it's thrown away then.

? What does an ORM do?
- It replaces the database :: There's still a real database below it.
+ It translates between objects in Python and rows in a table :: You work with objects, and it makes the SQL.
- It makes backups :: You have to take care of those yourself.

? A page with 50 orders is slow, and you see 51 queries. What's going on?
- The database is too small :: It has to do too much.
+ The customer of each order is fetched separately :: Get them in one go, with `joinedload`.
- 51 is quite normal :: Two would do.
```
