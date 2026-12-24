---
id: 7.5
title: Databases with SQLite
summary: Store a lot of data in one file, and get out exactly what you need.
before: dictionaries, files (lesson 4.3) and `with` (lesson 6.7)
related: 4.6, 4.7, 6.7, 9.8, 10.4
source: GE093 | Python documentation | Python Software Foundation | library, sqlite3 | https://docs.python.org/3/library/sqlite3.html
source: GE011 | Automate the Boring Stuff with Python | Al Sweigart | chapter 16, SQLite Databases | https://automatetheboringstuff.com/3e/chapter16.html
source: GE100 | Python for Everybody | Charles Severance | chapter 15, Using Databases and SQL | https://www.py4e.com/html3/15-database
---

## What it is and when to use it

With a CSV or JSON file, you read everything, change something, and write it all back. That works until there's a lot of data, or two programs use it at once, or the power goes off halfway.

A **database** keeps the data in order for you. You ask a question, "all orders above 50 euros, newest first", and it finds the answer, also among a million rows. The questions are written in **SQL**, a language that nearly every database understands.

**SQLite** is a small database that comes with Python. The whole database is one file, and there's nothing to install. Your phone is full of them. It's perfect for a program on one computer, and for smaller websites. For a large website with many users at a time, you'd use PostgreSQL, but the SQL stays nearly the same.

## The syntax

```syntax
import sqlite3

db = sqlite3.connect("shop.db")
with db:
    db.execute("INSERT INTO products VALUES (?, ?)", ("tea", 2.5))
rows = db.execute("SELECT name FROM products WHERE price < ?", (5,)).fetchall()
db.close()
---
sqlite3.connect("shop.db") :: Opens the file, or makes it. `":memory:"` is a database that disappears when you're done.
with db: :: A **transaction**: at the end, all changes are saved. After an error, none of them are.
(?, ?)", ("tea", 2.5) :: A `?` for each value, and the values in a tuple. Never put values into the text yourself.
(5,) :: A tuple with one thing in it needs a comma.
.fetchall() :: All the rows, as a list of tuples. You can also loop over the result directly.
db.close() :: Closes the file. `with db:` doesn't do that.
```

### The SQL you need most

| SQL | What it does |
|---|---|
| `CREATE TABLE products (name TEXT, price REAL)` | makes a table |
| `INSERT INTO products VALUES (?, ?)` | adds a row |
| `SELECT name, price FROM products` | reads columns |
| `SELECT * FROM products` | reads all columns |
| `... WHERE price < 5 AND name LIKE 't%'` | only these rows |
| `... ORDER BY price DESC LIMIT 3` | the three highest |
| `UPDATE products SET price = ? WHERE name = ?` | changes rows |
| `DELETE FROM products WHERE name = ?` | deletes rows |

The capitals aren't required. People write them so that you can tell SQL words from names.

The types are `INTEGER`, `REAL` (a float), `TEXT`, and `BLOB` (bytes). A column that's called `id INTEGER PRIMARY KEY` gets a number of its own for each row.

## Examples

### Make a table and fill it

```python "A small shop"
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT NOT NULL, price REAL)")

with db:
    db.execute("INSERT INTO products (name, price) VALUES (?, ?)", ("tea", 2.5))
    db.executemany("INSERT INTO products (name, price) VALUES (?, ?)",
                   [("cake", 18), ("pie", 12), ("juice", 3.2)])

for row in db.execute("SELECT id, name, price FROM products ORDER BY price"):
    print(row)
```
```output
(1, 'tea', 2.5)
(4, 'juice', 3.2)
(3, 'pie', 12.0)
(2, 'cake', 18.0)
```

`executemany` adds a whole list at once. `NOT NULL` means that the name can't be missing.

### Ask questions

```python "Filter, count and add up"
import sqlite3

db = sqlite3.connect(":memory:")
db.row_factory = sqlite3.Row
db.execute("CREATE TABLE orders (customer TEXT, product TEXT, amount INTEGER, price REAL)")
db.executemany("INSERT INTO orders VALUES (?, ?, ?, ?)", [
    ("Ana", "tea", 4, 2.5), ("Bo", "cake", 1, 18), ("Ana", "pie", 1, 12), ("Cleo", "tea", 2, 2.5)])

large = db.execute("SELECT * FROM orders WHERE amount * price > ?", (10,)).fetchall()
print([(row["customer"], row["product"]) for row in large])

query = """
    SELECT customer, COUNT(*) AS orders, SUM(amount * price) AS total
    FROM orders
    GROUP BY customer
    ORDER BY total DESC
"""
for row in db.execute(query):
    print(f"{row['customer']}: {row['orders']} orders, {row['total']:.2f}")
```
```output
[('Bo', 'cake'), ('Ana', 'pie')]
Ana: 2 orders, 22.00
Bo: 1 orders, 18.00
Cleo: 1 orders, 5.00
```

With `row_factory = sqlite3.Row`, you can use the names of the columns, which is much clearer than `row[2]`. `GROUP BY` puts the rows of one customer together, and `COUNT` and `SUM` work on each group. The database does the counting. Don't fetch everything and count it in Python.

### Two tables

```python "Joined by a number"
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("""
    CREATE TABLE authors (id INTEGER PRIMARY KEY, name TEXT);
    CREATE TABLE books (title TEXT, year INTEGER, author_id INTEGER REFERENCES authors(id));
    INSERT INTO authors VALUES (1, 'Lee'), (2, 'Mora');
    INSERT INTO books VALUES ('Rain', 2019, 2), ('Snow', 2021, 1), ('Wind', 2024, 2);
""")

query = """
    SELECT books.title, authors.name
    FROM books JOIN authors ON books.author_id = authors.id
    WHERE books.year > 2020
    ORDER BY books.title
"""
print(db.execute(query).fetchall())
```
```output
[('Snow', 'Lee'), ('Wind', 'Mora')]
```

The name of the author is stored once. The books refer to it with a number. If the author changes their name, you change it in one place. `JOIN` puts the two together again.

### A realistic one: all or nothing

```python "Moving money"
import sqlite3

db = sqlite3.connect("bank.db")
db.execute("CREATE TABLE IF NOT EXISTS accounts (name TEXT PRIMARY KEY, balance INTEGER CHECK (balance >= 0))")
with db:
    db.executemany("INSERT INTO accounts VALUES (?, ?)", [("Ana", 100), ("Bo", 20)])

def pay(sender, receiver, amount):
    with db:
        db.execute("UPDATE accounts SET balance = balance + ? WHERE name = ?", (amount, receiver))
        db.execute("UPDATE accounts SET balance = balance - ? WHERE name = ?", (amount, sender))

def show():
    print(dict(db.execute("SELECT name, balance FROM accounts")))

pay("Ana", "Bo", 30)
show()
try:
    pay("Ana", "Bo", 500)
except sqlite3.IntegrityError as problem:
    print("Refused:", problem)
show()
db.close()
```
```output
{'Ana': 70, 'Bo': 50}
Refused: CHECK constraint failed: balance >= 0
{'Ana': 70, 'Bo': 50}
```

In the second payment, Bo had already received the 500. Then the database refused to let Ana go below zero, and `with db:` undid the first step too. That's the great strength of a transaction. Without it, 500 would have come out of nowhere.

> **Try this:** open `bank.db` again with a new `connect`, and check that the money is really in the file.

## Common mistakes

### Putting values into the text

```python wrong "SQL injection"
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE users (name TEXT, secret TEXT)")
db.executemany("INSERT INTO users VALUES (?, ?)", [("Ana", "blue"), ("Bo", "green")])

typed = "nobody' OR 'a' = 'a"
print(db.execute(f"SELECT * FROM users WHERE name = '{typed}'").fetchall())
```
```output
[('Ana', 'blue'), ('Bo', 'green')]
```

Someone typed a name with a quote and a piece of SQL in it. Now the question is "name is nobody, **or** a is a", and that's always true. All the secrets are on the screen. This is called **SQL injection**, and it's one of the oldest ways to break into a website. Always use `?`:

```python fixed "The value stays a value"
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE users (name TEXT, secret TEXT)")
db.executemany("INSERT INTO users VALUES (?, ?)", [("Ana", "blue"), ("Bo", "green")])

typed = "nobody' OR 'a' = 'a"
print(db.execute("SELECT * FROM users WHERE name = ?", (typed,)).fetchall())
```
```output
[]
```

### Forgetting to save

```python wrong "Gone"
import sqlite3

db = sqlite3.connect("notes.db")
db.execute("CREATE TABLE notes (text TEXT)")
db.execute("INSERT INTO notes VALUES ('call Bo')")
db.close()

db = sqlite3.connect("notes.db")
print(db.execute("SELECT * FROM notes").fetchall())
```
```output
[]
```

Changes are only saved after `db.commit()`, or at the end of a `with db:` block.

### Forgetting the comma

```python wrong "Four values?"
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE products (name TEXT)")
db.execute("INSERT INTO products VALUES (?)", ("cake"))
```
```output
Traceback (most recent call last):
  File "main.py", line 5, in <module>
    db.execute("INSERT INTO products VALUES (?)", ("cake"))
    ~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
sqlite3.ProgrammingError: Incorrect number of bindings supplied. The current statement uses 1, and there are 4 supplied.
```

`("cake")` is just a text, and a text is a row of four letters. A tuple with one item is `("cake",)`.

### UPDATE without WHERE

`UPDATE products SET price = 0` changes **every** row, and `DELETE FROM products` empties the table. Write the `WHERE` first, and try it with a `SELECT`.

## Exercises

::: exercise add-and-list "Add and list"
Write `add_movie(db, title, year)` and `movies_since(db, year)`. The second one returns a list of titles from that year or later, oldest first. The table is there already.

```starter
import sqlite3

def add_movie(db, title, year):
    pass

def movies_since(db, year):
    return []

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE movies (title TEXT, year INTEGER)")
add_movie(db, "Up", 2009)
print(movies_since(db, 2000))
```
hint: `INSERT INTO movies VALUES (?, ?)`, in a `with db:` block.
hint: `SELECT title FROM movies WHERE year >= ? ORDER BY year`. Each row is a tuple with one item.
```solution
import sqlite3

def add_movie(db, title, year):
    with db:
        db.execute("INSERT INTO movies VALUES (?, ?)", (title, year))

def movies_since(db, year):
    rows = db.execute("SELECT title FROM movies WHERE year >= ? ORDER BY year", (year,))
    return [title for (title,) in rows]

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE movies (title TEXT, year INTEGER)")
add_movie(db, "Up", 2009)
print(movies_since(db, 2000))
```

```tests
_db = sqlite3.connect(":memory:")
_db.execute("CREATE TABLE movies (title TEXT, year INTEGER)")
# In the right order
for _t, _y in [("C", 2020), ("A", 1999), ("B", 2010)]:
    add_movie(_db, _t, _y)
assert movies_since(_db, 2010) == ["B", "C"], f"Since 2010 I got {movies_since(_db, 2010)}."
# A title with a quote in it
add_movie(_db, "Ocean's Eleven", 2001)
assert "Ocean's Eleven" in movies_since(_db, 2001), "A title with a quote gets lost. Use ? for the values."
# It's saved
assert not _db.in_transaction, "The new row isn't saved yet. Use `with db:`."
```
```wrong
import sqlite3

def add_movie(db, title, year):
    db.execute("INSERT INTO movies VALUES (?, ?)", (title, year))

def movies_since(db, year):
    return [row[0] for row in db.execute("SELECT title FROM movies WHERE year >= ?", (year,))]
```
:::

::: exercise best-customers "The best customers"
The table `orders` has the columns `customer` and `total`. Write `best(db, count)`. It returns the customers with the highest sum, as a list of `(customer, sum)`, highest first. Let the database do the work.

```starter
import sqlite3

def best(db, count):
    return db.execute("SELECT customer, total FROM orders").fetchall()

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE orders (customer TEXT, total INTEGER)")
db.executemany("INSERT INTO orders VALUES (?, ?)", [("Ana", 20), ("Bo", 50), ("Ana", 40)])
print(best(db, 1))
```
hint: `SELECT customer, SUM(total) FROM orders GROUP BY customer`
hint: Then `ORDER BY SUM(total) DESC LIMIT ?`.
```solution
import sqlite3

def best(db, count):
    query = """
        SELECT customer, SUM(total) AS spent FROM orders
        GROUP BY customer ORDER BY spent DESC LIMIT ?
    """
    return db.execute(query, (count,)).fetchall()

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE orders (customer TEXT, total INTEGER)")
db.executemany("INSERT INTO orders VALUES (?, ?)", [("Ana", 20), ("Bo", 50), ("Ana", 40)])
print(best(db, 1))
```

```tests
_db = sqlite3.connect(":memory:")
_db.execute("CREATE TABLE orders (customer TEXT, total INTEGER)")
_db.executemany("INSERT INTO orders VALUES (?, ?)", [("Ana", 20), ("Bo", 50), ("Ana", 40), ("Cleo", 5)])
# The best one
assert best(_db, 1) == [("Ana", 60)], f"best(db, 1) gives {best(_db, 1)}."
# The order
assert best(_db, 5) == [("Ana", 60), ("Bo", 50), ("Cleo", 5)], f"best(db, 5) gives {best(_db, 5)}."
```
```wrong
import sqlite3

def best(db, count):
    return db.execute("SELECT customer, MAX(total) FROM orders GROUP BY customer ORDER BY MAX(total) DESC LIMIT ?", (count,)).fetchall()
```
:::

::: exercise sell-safely "Never below zero"
Write `sell(db, product, amount)`. It lowers `amount` in the table `stock`, and writes a row in the table `sales`. If there isn't enough, or the product doesn't exist, it raises a `ValueError`, and **nothing** changes in either table.

```starter
import sqlite3

def sell(db, product, amount):
    with db:
        db.execute("INSERT INTO sales VALUES (?, ?)", (product, amount))
        db.execute("UPDATE stock SET amount = amount - ? WHERE product = ?", (amount, product))

db = sqlite3.connect(":memory:")
db.executescript("CREATE TABLE stock (product TEXT, amount INTEGER); CREATE TABLE sales (product TEXT, amount INTEGER);")
```
hint: Make the condition part of the update: `... WHERE product = ? AND amount >= ?`.
hint: `cursor = db.execute(...)` has a `rowcount`: how many rows were changed. If that's 0, raise the error inside the `with` block, and everything is undone.
```solution
import sqlite3

def sell(db, product, amount):
    with db:
        db.execute("INSERT INTO sales VALUES (?, ?)", (product, amount))
        changed = db.execute(
            "UPDATE stock SET amount = amount - ? WHERE product = ? AND amount >= ?", (amount, product, amount))
        if changed.rowcount == 0:
            raise ValueError(f"can't sell {amount} x {product}")

db = sqlite3.connect(":memory:")
db.executescript("CREATE TABLE stock (product TEXT, amount INTEGER); CREATE TABLE sales (product TEXT, amount INTEGER);")
```

```tests
_db = sqlite3.connect(":memory:")
_db.executescript("CREATE TABLE stock (product TEXT, amount INTEGER); CREATE TABLE sales (product TEXT, amount INTEGER); INSERT INTO stock VALUES ('tea', 5), ('pie', 1);")
_look = lambda: (_db.execute("SELECT * FROM stock").fetchall(), _db.execute("SELECT * FROM sales").fetchall())
# A normal sale
sell(_db, "tea", 3)
assert _look() == ([("tea", 2), ("pie", 1)], [("tea", 3)]), f"After selling 3 teas: {_look()}."
# Too many, and something unknown
for _p, _n in [("tea", 3), ("cola", 1)]:
    try:
        sell(_db, _p, _n)
    except ValueError:
        pass
    else:
        assert False, f"Selling {_n} x {_p} should raise a ValueError."
    assert _look() == ([("tea", 2), ("pie", 1)], [("tea", 3)]), f"After a refused sale, something changed: {_look()}."
```
```wrong
import sqlite3

def sell(db, product, amount):
    with db:
        db.execute("INSERT INTO sales VALUES (?, ?)", (product, amount))
    changed = db.execute(
        "UPDATE stock SET amount = amount - ? WHERE product = ? AND amount >= ?", (amount, product, amount))
    if changed.rowcount == 0:
        raise ValueError("no")
```
:::

## Quiz

```quiz
? Why do you write `WHERE name = ?` and pass the value separately?
- It's shorter :: It's about safety.
+ A value can then never become part of the SQL :: Whatever someone types, it stays a value.
- The database doesn't know text :: It does.

? What does `with db:` do?
- It opens the database :: `connect` does that.
- It closes the database at the end :: It stays open.
+ It saves everything at the end, or undoes everything after an error :: One transaction.

? You need the total per customer of a million orders. What's best?
- Fetch all rows, and add them up in Python :: That moves a million rows for nothing.
+ `SELECT customer, SUM(total) ... GROUP BY customer` :: The database is made for this.
- A separate database for each customer :: Then you can't ask anything about all of them.
```
