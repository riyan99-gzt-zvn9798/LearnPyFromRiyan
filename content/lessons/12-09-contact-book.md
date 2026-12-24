---
id: 12.9
title: Contact book with a database
summary: Names, addresses and phone numbers that you can find again in a second, even with ten thousand of them.
before: classes (module 5), context managers (lesson 6.7) and databases (lesson 7.5)
related: 4.6, 6.7, 7.5, 7.9, 10.4, 12.6
source: GE011 | Automate the Boring Stuff with Python, 3rd Edition | Al Sweigart | Chapter 16: SQLite Databases | https://automatetheboringstuff.com/3e/chapter16.html
source: GE010 | Architecture Patterns with Python | Harry J.W. Percival and Bob Gregory | Repository Pattern | https://www.cosmicpython.com/book/chapter_02_repository.html
---

## What you'll make

```still "This is how you use it"
with ContactBook("contacts.db") as book:
    book.add("Ana Silva", "ana@example.com", "0123 456")
    for person in book.search("silv"):
        print(person.name, person.phone)
```

Behind it is an SQLite database, but whoever uses the class doesn't notice. There's no SQL outside the class. If you want to store it in another way one day, you change this one class, and nothing else. Such a class, which hides *how* things are kept, is called a **repository**.

## Step by step

### Step 1: open, add, and close

::: exercise contacts-add "The class and its table"
Write the class `ContactBook(path)`. It opens the database, and makes the table `contacts` if it isn't there yet, with `id`, `name`, `email` and `phone`. The email address must be unique. `add(name, email, phone="")` saves someone, and returns the number. The email address is stored in small letters. If it's there already, a `ValueError` says `ana@example.com is in the book already`. `count()` tells how many there are. And it works with `with`: at the end, the database is closed.

```starter
import sqlite3

class ContactBook:
    def __init__(self, path):
        self.db = sqlite3.connect(path)

    def add(self, name, email, phone=""):
        return 0

    def count(self):
        return 0

book = ContactBook(":memory:")
print(book.add("Ana Silva", "Ana@example.com"), book.count())
```
hint: `CREATE TABLE IF NOT EXISTS contacts (id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE, phone TEXT NOT NULL)`
hint: `with self.db:` around the `INSERT` saves it, or undoes it if there's an error. `cursor.lastrowid` is the number.
hint: A second time the same address gives an `sqlite3.IntegrityError`.
```solution
import sqlite3

class ContactBook:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.execute("""CREATE TABLE IF NOT EXISTS contacts (
            id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE, phone TEXT NOT NULL)""")

    def __enter__(self):
        return self

    def __exit__(self, *problem):
        self.db.close()

    def add(self, name, email, phone=""):
        email = email.strip().lower()
        try:
            with self.db:
                return self.db.execute("INSERT INTO contacts (name, email, phone) VALUES (?, ?, ?)", (name.strip(), email, phone)).lastrowid
        except sqlite3.IntegrityError:
            raise ValueError(f"{email} is in the book already") from None

    def count(self):
        return self.db.execute("SELECT COUNT(*) FROM contacts").fetchone()[0]

book = ContactBook(":memory:")
print(book.add("Ana Silva", "Ana@example.com"), book.count())
```

```tests
import os as _os
# Add and count
with ContactBook("_c.db") as _b:
    assert _b.count() == 0, "A new book is empty."
    assert [_b.add("Ana Silva", "Ana@Example.com", "123"), _b.add("Bo", "bo@example.com")] == [1, 2], "add should return the number of the new contact."
    assert _b.count() == 2
    # The address in small letters
    assert _b.db.execute("SELECT name, email, phone FROM contacts WHERE id = 1").fetchone() == ("Ana Silva", "ana@example.com", "123"), "The email address should be stored in small letters."
    # The same address twice
    try:
        _b.add("Another Ana", "ANA@example.com")
    except ValueError as _problem:
        assert str(_problem) == "ana@example.com is in the book already", f"The message is {str(_problem)!r}."
    else:
        raise AssertionError("The same address twice should give a ValueError.")
    assert _b.count() == 2
# It's closed after the with
try:
    _b.count()
except sqlite3.ProgrammingError:
    pass
else:
    raise AssertionError("After the with, the database should be closed.")
# It's still there the next time
with ContactBook("_c.db") as _b:
    assert _b.count() == 2, "After closing and opening again, the contacts are gone."
```
```wrong
import sqlite3

class ContactBook:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.execute("CREATE TABLE IF NOT EXISTS contacts (id INTEGER PRIMARY KEY, name TEXT, email TEXT UNIQUE, phone TEXT)")

    def __enter__(self):
        return self

    def __exit__(self, *problem):
        self.db.close()

    def add(self, name, email, phone=""):
        email = email.lower()
        try:
            return self.db.execute("INSERT INTO contacts (name, email, phone) VALUES (?, ?, ?)", (name, email, phone)).lastrowid
        except sqlite3.IntegrityError:
            raise ValueError(f"{email} is in the book already") from None

    def count(self):
        return self.db.execute("SELECT COUNT(*) FROM contacts").fetchone()[0]
```
:::

### Step 2: search

People don't remember whole names. `ana sil` should find Ana Silva, and so should `silva ana`, or a part of the email address.

::: exercise contacts-search "Every word counts"
Write `search(db, text)`. It returns a list of `(name, email)`, sorted by name. Someone is found if **each** word that was typed is in the name or in the email address, whatever the capitals. An empty text gives everybody. A `%` or `_` in the text is an ordinary sign.

```starter
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE contacts (id INTEGER PRIMARY KEY, name TEXT, email TEXT, phone TEXT)")
db.executemany("INSERT INTO contacts (name, email, phone) VALUES (?, ?, '')", [
    ("Bo Berg", "bo@example.com"), ("Ana Silva", "ana@example.com"), ("Diana Berg", "d_berg@example.org")])

def search(db, text):
    return db.execute("SELECT name, email FROM contacts WHERE name = ?", (text,)).fetchall()

print(search(db, "berg"))
```
hint: `INSTR(LOWER(name), ?) > 0` is true if the text is in it. Unlike with `LIKE`, `%` has no special meaning there.
hint: For each word, one condition: `(INSTR(LOWER(name || ' ' || email), ?) > 0)`. Join them with ` AND `, and give the words as values. Only the question marks go into the SQL, and never the words themselves.
```solution
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE contacts (id INTEGER PRIMARY KEY, name TEXT, email TEXT, phone TEXT)")
db.executemany("INSERT INTO contacts (name, email, phone) VALUES (?, ?, '')", [
    ("Bo Berg", "bo@example.com"), ("Ana Silva", "ana@example.com"), ("Diana Berg", "d_berg@example.org")])

def search(db, text):
    words = text.lower().split()
    conditions = " AND ".join(["INSTR(LOWER(name || ' ' || email), ?) > 0"] * len(words)) or "1"
    return db.execute(f"SELECT name, email FROM contacts WHERE {conditions} ORDER BY name", words).fetchall()

print(search(db, "berg"))
```

```tests
_names = lambda text: [_n for _n, _e in search(db, text)]
# One word, sorted
assert _names("berg") == ["Bo Berg", "Diana Berg"], f"For 'berg' I got {_names('berg')}."
assert search(db, "silva") == [("Ana Silva", "ana@example.com")]
# Each word, in any order
assert _names("BERG bo") == ["Bo Berg"] and _names("sil ana") == ["Ana Silva"], f"For 'BERG bo' I got {_names('BERG bo')}."
# In the address
assert _names("example.org") == ["Diana Berg"] and _names("ana example.com") == ["Ana Silva"]
# Everybody, and nobody
assert _names("") == ["Ana Silva", "Bo Berg", "Diana Berg"] and _names("zoe") == []
# Special signs
assert _names("%") == [] and _names("d_b") == ["Diana Berg"] and _names("a_a") == [], "% and _ are ordinary signs here."
# An attack
assert _names("' OR 1=1 --") == [], "Put the words in as values, and not into the SQL."
```
```wrong
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE contacts (id INTEGER PRIMARY KEY, name TEXT, email TEXT, phone TEXT)")
db.executemany("INSERT INTO contacts (name, email, phone) VALUES (?, ?, '')", [
    ("Bo Berg", "bo@example.com"), ("Ana Silva", "ana@example.com"), ("Diana Berg", "d_berg@example.org")])

def search(db, text):
    return db.execute("SELECT name, email FROM contacts WHERE name || ' ' || email LIKE ? ORDER BY name", (f"%{text}%",)).fetchall()
```
:::

### Step 3: all or nothing

Your old address book gives you a CSV file with two hundred names. If something is wrong in line 150, you don't want half of them.

::: exercise contacts-import "Bring in a file"
Write `import_lines(db, lines)`. Each line is `name;email;phone`. All go into the table, or none at all. If a line doesn't have three parts, or has no `@` in the second one, raise a `ValueError` with `line 2: ...` and the line itself. (The first line has number 1.) If someone with that address is in the table already, their name and phone number are replaced. Return how many lines there were. Empty lines are skipped, but they count for the numbers.

```starter
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE contacts (id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE, phone TEXT NOT NULL)")
db.commit()

def import_lines(db, lines):
    return 0

print(import_lines(db, ["Ana Silva;ana@example.com;123", "Bo;bo@example.com;456"]))
```
hint: `with db:` around the whole loop. If an exception comes out of it, everything is undone.
hint: `INSERT INTO contacts (name, email, phone) VALUES (?, ?, ?) ON CONFLICT (email) DO UPDATE SET name = excluded.name, phone = excluded.phone`
```solution
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE contacts (id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE, phone TEXT NOT NULL)")
db.commit()

def import_lines(db, lines):
    count = 0
    with db:
        for number, line in enumerate(lines, start=1):
            if not line.strip():
                continue
            parts = [part.strip() for part in line.split(";")]
            if len(parts) != 3 or "@" not in parts[1]:
                raise ValueError(f"line {number}: {line}")
            name, email, phone = parts
            db.execute("""INSERT INTO contacts (name, email, phone) VALUES (?, ?, ?)
                ON CONFLICT (email) DO UPDATE SET name = excluded.name, phone = excluded.phone""", (name, email.lower(), phone))
            count += 1
    return count

print(import_lines(db, ["Ana Silva;ana@example.com;123", "Bo;bo@example.com;456"]))
```

```tests
db.execute("DELETE FROM contacts"); db.commit()
_all = lambda: db.execute("SELECT name, email, phone FROM contacts ORDER BY email").fetchall()
# A good file
assert import_lines(db, ["Ana;ana@example.com;1", "", " Bo ; bo@example.com ; 2 "]) == 2, "There were two lines with a name."
assert _all() == [("Ana", "ana@example.com", "1"), ("Bo", "bo@example.com", "2")], f"The table is {_all()}."
# Someone who's there already
assert import_lines(db, ["Ana Silva;ANA@example.com;9"]) == 1 and _all()[0] == ("Ana Silva", "ana@example.com", "9") and len(_all()) == 2, f"Ana should have a new name and number. The table is {_all()}."
# A mistake: nothing changes
for _bad in ["Cleo", "Cleo;cleo;3", "a;b@c;d;e"]:
    try:
        import_lines(db, ["Dan;dan@example.com;4", "", _bad])
    except ValueError as _problem:
        assert str(_problem) == f"line 3: {_bad}", f"The message is {str(_problem)!r}."
    else:
        raise AssertionError(f"The line {_bad!r} should give a ValueError.")
    assert len(_all()) == 2, "After a mistake in line 3, line 1 shouldn't be in the table either."
```
```wrong
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE contacts (id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE, phone TEXT NOT NULL)")
db.commit()

def import_lines(db, lines):
    count = 0
    for number, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        parts = [part.strip() for part in line.split(";")]
        if len(parts) != 3 or "@" not in parts[1]:
            raise ValueError(f"line {number}: {line}")
        db.execute("INSERT OR REPLACE INTO contacts (name, email, phone) VALUES (?, ?, ?)", (parts[0], parts[1].lower(), parts[2]))
        db.commit()
        count += 1
    return count
```
:::

## The whole program

```python "contacts.py"
import csv
import io
import sqlite3
from dataclasses import dataclass


@dataclass(frozen=True)
class Contact:
    id: int
    name: str
    email: str
    phone: str


class ContactBook:
    """People and their addresses, in an SQLite database. Use it with `with`."""

    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.execute("""CREATE TABLE IF NOT EXISTS contacts (
            id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE, phone TEXT NOT NULL)""")

    def __enter__(self):
        return self

    def __exit__(self, *problem):
        self.db.close()

    def __len__(self):
        return self.db.execute("SELECT COUNT(*) FROM contacts").fetchone()[0]

    def add(self, name, email, phone=""):
        email = email.strip().lower()
        try:
            with self.db:
                cursor = self.db.execute("INSERT INTO contacts (name, email, phone) VALUES (?, ?, ?)", (name.strip(), email, phone))
        except sqlite3.IntegrityError:
            raise ValueError(f"{email} is in the book already") from None
        return cursor.lastrowid

    def search(self, text=""):
        """Everybody with each of these words in the name or the address."""
        words = text.lower().split()
        conditions = " AND ".join(["INSTR(LOWER(name || ' ' || email), ?) > 0"] * len(words)) or "1"
        rows = self.db.execute(f"SELECT id, name, email, phone FROM contacts WHERE {conditions} ORDER BY name", words)
        return [Contact(*row) for row in rows]

    def change(self, number, **new):
        """change(3, phone="456") changes only the phone number."""
        if not new or not new.keys() <= {"name", "email", "phone"}:
            raise ValueError("you can change name, email and phone")
        with self.db:
            names = ", ".join(f"{name} = ?" for name in new)
            if not self.db.execute(f"UPDATE contacts SET {names} WHERE id = ?", (*new.values(), number)).rowcount:
                raise LookupError(f"there's no contact {number}")

    def remove(self, number):
        with self.db:
            return self.db.execute("DELETE FROM contacts WHERE id = ?", (number,)).rowcount == 1

    def import_lines(self, lines):
        """Lines of name;email;phone. All of them, or none at all."""
        count = 0
        with self.db:
            for number, row in enumerate(csv.reader(lines, delimiter=";"), start=1):
                if not row:
                    continue
                if len(row) != 3 or "@" not in row[1]:
                    raise ValueError(f"line {number}: {';'.join(row)}")
                name, email, phone = (part.strip() for part in row)
                self.db.execute("""INSERT INTO contacts (name, email, phone) VALUES (?, ?, ?)
                    ON CONFLICT (email) DO UPDATE SET name = excluded.name, phone = excluded.phone""", (name, email.lower(), phone))
                count += 1
        return count


OLD_BOOK = """\
Ana Silva;ana@example.com;0123 456
Bo Berg;bo@example.com;0987 654
Diana Berg;diana@example.org;
"""

with ContactBook("contacts.db") as book:
    print(book.import_lines(io.StringIO(OLD_BOOK)), "people brought in")
    book.add("Cleo Sand", "Cleo@example.com", "0555 123")
    book.change(3, phone="0777 000")
    for person in book.search("berg"):
        print(person)
    try:
        book.import_lines(["Eva;eva@example.com;1", "Dan;no address;2"])
    except ValueError as problem:
        print("not brought in -", problem)
    print(len(book), "people:", *(person.name for person in book.search()))

with ContactBook("contacts.db") as book:
    print("the next day:", book.search("ana silv")[0].phone)
```
```output
3 people brought in
Contact(id=2, name='Bo Berg', email='bo@example.com', phone='0987 654')
Contact(id=3, name='Diana Berg', email='diana@example.org', phone='0777 000')
not brought in - line 2: Dan;no address;2
4 people: Ana Silva Bo Berg Cleo Sand Diana Berg
the next day: 0123 456
```

In `change`, names of columns are put into the SQL. That can't be done with question marks. So it's only allowed because they were compared with a fixed list first. Without that check, it would be a hole.

## Go further

- Write tests for the class, each with a new database: `ContactBook(":memory:")` or `tmp_path`.
- Add a second table for groups, such as family and football ([[7.5|lesson 7.5]] on joins). One person can be in several groups.
- Keep birthdays, and show whose it is this week ([[7.2|lesson 7.2]]).
- Give it commands for the terminal, as in [[12.7|the to-do list]], or put it on the web with [[10.4|Flask]].
