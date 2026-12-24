---
id: 7.13
title: Designing larger programs
summary: Keep the rules of your program apart from screens, files and databases.
before: composition and interfaces (lessons 5.7 and 5.13), and testing (lessons 7.9 and 7.10)
related: 4.11, 5.7, 5.13, 7.10, 10.6
source: GE021 | Clean Architectures in Python | Leonardo Giordani | chapter 1, A day in the life of a clean system | https://www.thedigitalcatbooks.com/pycabook-chapter-01/
source: GE010 | Architecture Patterns with Python | Harry Percival and Bob Gregory | chapters 1 to 3 | https://www.cosmicpython.com/book/chapter_03_abstractions.html
source: GE042 | The Hitchhiker's Guide to Python | Kenneth Reitz and others | Structuring Your Project | https://docs.python-guide.org/writing/structure/
---

## What it is and when to use it

Up to a few hundred lines, you can write a program as it comes. After that, something odd happens: every change takes longer. You want another message on the screen, and the prices are suddenly wrong. That's because everything is tied to everything.

Design is about drawing lines between the parts, so that you can change one without touching the others. The most useful line of all is this one:

- **Inside**: the rules of your program. What does something cost? Who has won? May this person book?
- **Outside**: everything it needs from the world. The screen, files, a database, the clock, a website.

The inside doesn't know the outside. It gets its data as arguments, and returns answers. Then you can test it in a second, and use it behind a website, an app and a command line at the same time.

Don't do this for a script of fifty lines. Do it when you notice that changes start to hurt, or when you know that a program will live for years.

## The syntax

There's no new syntax. The layers are ordinary modules, and the arrows of the imports all go **inwards**.

| Layer | Knows about | For example |
|---|---|---|
| 1. domain | nothing else | `Order`, `price`, `ShopError` |
| 2. use cases | the domain | `place_order(store, mail, ...)` |
| 3. outside | everything | files, web pages, SQL |

**Dependency injection** is a big word for something you've done many times: hand over from outside what a function needs, instead of letting it make that itself.

```syntax
def place_order(store, send_mail, customer, items):
    order = Order(customer, items)
    store.save(order)
    send_mail(customer, f"To pay: {order.total()}")
---
store, send_mail :: What it needs from the outside world comes in as an argument.
order = Order(customer, items) :: The rules are in the domain.
store.save(order) :: It doesn't know if that's a file, a database, or a fake in a test.
```

The place where everything is put together, usually `main()`, is the only one that knows which real parts are used.

## See it happen

```picture "Which way do the arrows go?"
---
def layers(marks, arrows, bad=()):
    pic = Picture()
    spots = {"web page": (0, 0), "command line": (150, 0), "place_order": (62, 80), "Order, prices": (54, 160), "database": (0, 240), "mail": (160, 240)}
    size = {name: len(name) * 9 + 14 for name in spots}
    for a, b in arrows:
        (x, y), (x2, y2) = spots[a], spots[b]
        down = y2 > y
        pic.line(x + size[a] / 2, y + (32 if down else 0), x2 + size[b] / 2, y2 + (-2 if down else 34), "bad" if (a, b) in bad else "now", arrow=True)
    for name, (x, y) in spots.items():
        pic.cell(x, y, size[name], 32, name, marks.get(name, ""))
    return pic
inside = {"Order, prices": "good"}
use = {**inside, "place_order": "now"}
steps = [
    layers(inside, []),
    layers(use, [("place_order", "Order, prices")]),
    layers(use, [("place_order", "Order, prices"), ("web page", "place_order"), ("command line", "place_order")]),
    layers(use, [("place_order", "Order, prices"), ("web page", "place_order"), ("command line", "place_order"), ("database", "Order, prices"), ("mail", "Order, prices")]),
    layers({**use, "database": "bad"}, [("place_order", "Order, prices"), ("Order, prices", "database")], bad=[("Order, prices", "database")]),
]
---
- In the middle are the rules. They don't import anything else of the program.
- A use case is one thing that a user can do. It knows the rules.
- The screens know the use cases. A second screen doesn't change anything inside.
- The database and the mail also look inwards: they know what an `Order` is.
- This is the arrow to avoid. If the rules know the database, you can't use or test them without it.
```

## Examples

### Tied together

```python "Everything in one function"
import json
from pathlib import Path

Path("prices.json").write_text('{"tea": 2.5, "cake": 18}', encoding="utf-8")

def order(product, amount):
    prices = json.loads(Path("prices.json").read_text(encoding="utf-8"))
    if product not in prices:
        print("Unknown product")
        return
    total = prices[product] * amount
    if total > 50:
        total = total * 0.9
    print(f"To pay: {total:.2f}")

order("cake", 3)
```
```output
To pay: 48.60
```

Try to test the discount. You need a file, and you have to catch what's printed. And if you want it on a website, you can start again.

### Taken apart

```python "The rules on their own"
class UnknownProduct(Exception):
    """We don't sell this."""

def total(prices, product, amount):
    """The rules: no files, no screen."""
    if product not in prices:
        raise UnknownProduct(product)
    price = prices[product] * amount
    return price * 0.9 if price > 50 else price

# Now a test is one line:
assert total({"tea": 2}, "tea", 25) == 50
assert total({"tea": 2}, "tea", 30) == 54

def show_order(prices, product, amount):
    """The outside: turns answers into sentences."""
    try:
        return f"To pay: {total(prices, product, amount):.2f}"
    except UnknownProduct as problem:
        return f"Unknown product: {problem}"

prices = {"tea": 2.5, "cake": 18}
print(show_order(prices, "cake", 3))
print(show_order(prices, "pie", 1))
```
```output
To pay: 48.60
Unknown product: pie
```

### A use case with parts from outside

```python "Two stores, one rule"
from dataclasses import dataclass

@dataclass(frozen=True)
class Booking:
    name: str
    seats: int

class Full(Exception):
    """There aren't enough seats."""

def book(store, name, seats, capacity=10):
    """A use case. The store only needs all() and add()."""
    taken = sum(booking.seats for booking in store.all())
    if taken + seats > capacity:
        raise Full(f"{capacity - taken} seats left")
    booking = Booking(name, seats)
    store.add(booking)
    return booking

class MemoryStore:
    def __init__(self):
        self.bookings = []

    def all(self):
        return list(self.bookings)

    def add(self, booking):
        self.bookings.append(booking)

store = MemoryStore()
print(book(store, "Ana", 6))
try:
    book(store, "Bo", 5)
except Full as problem:
    print("Sorry,", problem)
```
```output
Booking(name='Ana', seats=6)
Sorry, 4 seats left
```

A store that uses SQLite has the same two methods. The use case doesn't change by a single letter. This pattern has a name: a **repository**.

### A realistic one: put it all together

```python "Rules, store, and two ways in"
import sqlite3
from dataclasses import dataclass

# --- inside -----------------------------------------------------------
@dataclass(frozen=True)
class Task:
    title: str
    minutes: int

def plan(tasks, available):
    """The shortest tasks first, as long as they fit."""
    chosen = []
    for task in sorted(tasks, key=lambda task: task.minutes):
        if task.minutes <= available:
            chosen.append(task)
            available -= task.minutes
    return chosen

# --- outside: storage -------------------------------------------------
class SqliteTasks:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.execute("CREATE TABLE IF NOT EXISTS tasks (title TEXT, minutes INTEGER)")

    def add(self, task):
        with self.db:
            self.db.execute("INSERT INTO tasks VALUES (?, ?)", (task.title, task.minutes))

    def all(self):
        return [Task(*row) for row in self.db.execute("SELECT title, minutes FROM tasks")]

# --- outside: two ways to show it -------------------------------------
def as_text(tasks):
    return "\n".join(f"{task.minutes:>3} min  {task.title}" for task in tasks)

def as_html(tasks):
    return "<ul>" + "".join(f"<li>{task.title}</li>" for task in tasks) + "</ul>"

# --- the place where everything comes together ------------------------
def main():
    store = SqliteTasks(":memory:")
    for title, minutes in [("paint the door", 90), ("call Bo", 10), ("shop", 40)]:
        store.add(Task(title, minutes))
    today = plan(store.all(), available=60)
    print(as_text(today))
    print(as_html(today))

main()
```
```output
 10 min  call Bo
 40 min  shop
<ul><li>call Bo</li><li>shop</li></ul>
```

In a real project, each part would be a module: `domain.py`, `storage.py`, `web.py`. If you want to plan in another way, you only look at `plan`, and you can test it with a plain list of tasks.

> **Try this:** add a third way to show it: as JSON. Which parts do you have to touch?

## Useful patterns

You've already met most of the well-known patterns, under simpler names:

| Pattern | In plain words | Seen in |
|---|---|---|
| Strategy | hand over the part that differs | [[5.7\|5.7]], [[3.10\|3.10]] |
| Decorator | add something around it | [[6.5\|6.5]] |
| Repository | a store with a few simple methods | this lesson |
| Factory | a function that makes the right object | [[5.5\|5.5]] |
| Observer | a list of functions to call when something happens | exercise 2 |

Don't go looking for a place to use a pattern. Solve the problem, and if it turns out to have a name, all the better.

## Common mistakes

### Too much, too soon

Five layers, twelve interfaces, and a program that adds up two numbers. Every line you draw also costs something: more files, more places to look. Begin simple. Draw a line when you feel the need for it.

### Rules in the screen

```python wrong "Where's the rule?"
def show_price(price):
    label = f"{price * 0.9:.2f}" if price > 50 else f"{price:.2f}"
    return "To pay: " + label

print(show_price(60))
```
```output
To pay: 54.00
```

The discount hides in a function that makes text. The invoice, which is made somewhere else, doesn't know about it. Calculate first, and show afterwards.

### Everything global

```still wrong "Who changed it?"
db = connect("shop.db")
current_user = None

def save(order):
    db.insert(order, current_user)
```

Each function can change these, and in a test you can't replace them. Pass them as arguments, or put them in an object.

## Exercises

::: exercise separate-rules "Take the rules out"
`check_in` mixes rules, clock and screen. Write a function `late_fee(due, returned)` with only the rule: 0 if the book is on time, and otherwise 0.25 per day, with a maximum of 5. Both arguments are dates. Then `check_in` returns the sentence, and uses `late_fee`. It gets `today` from outside.

```starter
from datetime import date

def check_in(title, due):
    days = (date.today() - due).days
    if days > 0:
        print(title, "is late. Pay", min(5, days * 0.25))
    else:
        print(title, "is on time")

check_in("Dune", date(2100, 1, 1))
```
hint: `late_fee` returns a number, and prints nothing.
hint: `check_in(title, due, today)` returns `f"{title} is late. Pay {fee}"` or `f"{title} is on time"`.
```solution
from datetime import date

def late_fee(due, returned):
    days = (returned - due).days
    return min(5, days * 0.25) if days > 0 else 0

def check_in(title, due, today):
    fee = late_fee(due, today)
    return f"{title} is late. Pay {fee}" if fee else f"{title} is on time"

print(check_in("Dune", date(2026, 12, 1), date(2026, 12, 5)))
```

```tests
_due = date(2026, 12, 1)
# The rule on its own
assert late_fee(_due, date(2026, 12, 1)) == 0 and late_fee(_due, date(2026, 11, 1)) == 0, "On the day itself, or earlier, there's no fee."
assert late_fee(_due, date(2026, 12, 5)) == 1, f"Four days late gives {late_fee(_due, date(2026, 12, 5))}."
assert late_fee(_due, date(2027, 12, 1)) == 5, f"A year late gives {late_fee(_due, date(2027, 12, 1))}."
# The sentences
assert check_in("Dune", _due, date(2026, 12, 3)) == "Dune is late. Pay 0.5", f"I got {check_in('Dune', _due, date(2026, 12, 3))!r}."
assert check_in("Dune", _due, _due) == "Dune is on time"
```
```wrong
from datetime import date

def late_fee(due, returned):
    return min(5, abs((returned - due).days) * 0.25)

def check_in(title, due, today):
    fee = late_fee(due, today)
    return f"{title} is late. Pay {fee}" if fee else f"{title} is on time"
```
:::

::: exercise observers "Tell everyone who wants to know"
A `Shop` shouldn't know about mail, logs and stock. Let others sign up. `shop.on_sale(function)` adds a function to a list. `shop.sell(product, amount)` calls all of them with those two arguments, in the order in which they signed up.

```starter
class Shop:
    def sell(self, product, amount):
        print(f"mail: sold {amount} x {product}")

shop = Shop()
shop.sell("tea", 2)
```
hint: Keep a list of functions in `__init__`.
hint: In `sell`, loop over the list, and call each one: `listener(product, amount)`.
```solution
class Shop:
    def __init__(self):
        self.listeners = []

    def on_sale(self, function):
        self.listeners.append(function)

    def sell(self, product, amount):
        for listener in self.listeners:
            listener(product, amount)

shop = Shop()
shop.on_sale(lambda product, amount: print(f"mail: sold {amount} x {product}"))
shop.on_sale(lambda product, amount: print(f"stock: {product} -{amount}"))
shop.sell("tea", 2)
```
This is the observer pattern. The shop doesn't have to change when someone new wants to know about sales.

```tests
_seen = []
_shop = Shop()
# Nobody has signed up yet
_shop.sell("tea", 1)
# Two listeners, in order
_shop.on_sale(lambda p, a: _seen.append(("first", p, a)))
_shop.on_sale(lambda p, a: _seen.append(("second", p, a)))
_shop.sell("pie", 3)
assert _seen == [("first", "pie", 3), ("second", "pie", 3)], f"The listeners got {_seen}."
# Another shop has its own list
_seen.clear()
Shop().sell("tea", 1)
assert _seen == [], "A second shop calls the listeners of the first one."
```
```wrong
class Shop:
    listeners = []

    def on_sale(self, function):
        self.listeners.append(function)

    def sell(self, product, amount):
        for listener in self.listeners:
            listener(product, amount)
```
:::

::: exercise use-case "A use case with a store"
Write the use case `rename(store, old, new)` for a list of contacts. The store has `get(name)` (the number, or `None`), `put(name, number)` and `delete(name)`. Raise a `LookupError` if `old` doesn't exist, and a `ValueError` if `new` is taken already. In both cases, nothing changes. Don't look inside the store.

```starter
def rename(store, old, new):
    pass
```
hint: First check both, and only then change something.
```solution
def rename(store, old, new):
    number = store.get(old)
    if number is None:
        raise LookupError(f"there's no {old}")
    if store.get(new) is not None:
        raise ValueError(f"{new} exists already")
    store.put(new, number)
    store.delete(old)
```

```tests
class _Store:
    def __init__(self, **data): self._d = data
    def get(self, name): return self._d.get(name)
    def put(self, name, number): self._d[name] = number
    def delete(self, name): del self._d[name]
# It renames
_s = _Store(Ana="111", Bo="222")
rename(_s, "Ana", "Anna")
assert _s._d == {"Bo": "222", "Anna": "111"}, f"After renaming, the store has {_s._d}."
# An unknown name, and a name that's taken
for _old, _new, _kind in [("Eli", "X", LookupError), ("Bo", "Anna", ValueError)]:
    try:
        rename(_s, _old, _new)
    except _kind:
        pass
    else:
        assert False, f"rename(store, {_old!r}, {_new!r}) should raise a {_kind.__name__}."
    assert _s._d == {"Bo": "222", "Anna": "111"}, f"After a refused rename, the store has {_s._d}."
```
```wrong
def rename(store, old, new):
    number = store.get(old)
    if number is None:
        raise LookupError(old)
    store.delete(old)
    if store.get(new) is not None:
        raise ValueError(new)
    store.put(new, number)
```
:::

## Quiz

```quiz
? Which part should know as little as possible about the others?
+ The rules of the program :: They're the heart. Screens and databases come and go.
- The web page :: It has to know the rules, to show the answers.
- `main()` :: That's the one that knows everything.

? What is dependency injection?
- A way to install packages :: That's pip.
+ Passing in what a function needs, instead of making it inside :: Then you can pass something else in a test.
- A kind of security problem :: You're thinking of SQL injection.

? You've got a script of 40 lines that works. Should you split it into three layers?
- Yes, always :: It would only get longer.
+ No, not until changes start to hurt :: Good design fits the size of the program.
- Only if it uses classes :: That has nothing to do with it.
```
