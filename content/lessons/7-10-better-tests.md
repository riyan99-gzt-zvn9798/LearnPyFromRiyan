---
id: 7.10
title: Better tests
summary: Many cases in one test, ready-made data, and stand-ins for the outside world.
before: testing with pytest (lesson 7.9) and decorators (lesson 6.5)
related: 5.13, 6.5, 7.9, 7.13, 10.6
source: GE120 | Research Software Engineering with Python | Damien Irving and others | chapter 11, Testing Software | https://third-bit.com/py-rse/testing.html
source: GE010 | Architecture Patterns with Python | Harry Percival and Bob Gregory | chapter 3, On Coupling and Abstractions | https://www.cosmicpython.com/book/chapter_03_abstractions.html
source: GE093 | Python documentation | Python Software Foundation | library, unittest.mock | https://docs.python.org/3/library/unittest.mock.html
---

## What it is and when to use it

After ten tests, you notice that you're copying: the same three lines at the start, or the same test with another number. And some code is hard to test at all, because it looks at the clock, asks a website, or sends mail.

pytest has an answer to each:

- **parametrize**: one test, many cases
- **fixtures**: ready-made data, for every test that asks for it
- **fakes** and **mocks**: a stand-in for something from the outside world

## The syntax

### Many cases

```syntax
@pytest.mark.parametrize("text, number", [("7", 7), (" 42 ", 42), ("-3", -3)])
def test_parse(text, number):
    assert parse(text) == number
---
"text, number" :: The names of the arguments.
[("7", 7), (" 42 ", 42), ("-3", -3)] :: One tuple for each case. Each one is a test of its own.
def test_parse(text, number): :: Gets the values.
```

### Ready-made data

```syntax
@pytest.fixture
def basket():
    b = Basket()
    b.add("tea", 2.5)
    return b

def test_total(basket):
    assert basket.total() == 2.5
---
@pytest.fixture :: Marks a function that prepares something.
def test_total(basket): :: A test asks for it by using its name as an argument. It gets a new one each time.
```

With `yield` instead of `return`, what comes after it is run at the end, to tidy up. pytest also has fixtures of its own:

| Fixture | Gives |
|---|---|
| `tmp_path` | an empty folder, only for this test |
| `capsys` | what was printed: `capsys.readouterr().out` |
| `monkeypatch` | changes something, and puts it back |

### Stand-ins

```syntax
from unittest.mock import Mock

send = Mock(return_value="ok")
notify(send, "Ana")
send.assert_called_once_with("Ana", "Your order is on its way")
---
Mock(return_value="ok") :: An object that accepts everything, and remembers how it was used.
send.assert_called_once_with( :: Fails if it wasn't called exactly once, with these arguments.
```

## Examples

```given shop.py "What we're testing"
from datetime import date


class Basket:
    def __init__(self):
        self.lines = {}

    def add(self, name, price, amount=1):
        if amount < 1:
            raise ValueError("amount must be 1 or more")
        old_price, old_amount = self.lines.get(name, (price, 0))
        self.lines[name] = (price, old_amount + amount)

    def total(self):
        return sum(price * amount for price, amount in self.lines.values())


def parse_price(text):
    return float(text.replace("€", "").replace(",", ".").strip())


def greeting(today=None):
    today = today or date.today()
    return "Happy new year!" if (today.month, today.day) == (1, 1) else "Hello!"


def save_total(basket, path):
    path.write_text(f"{basket.total():.2f}\n", encoding="utf-8")
```

### One test, five cases

```given test_price.py "parametrize"
import pytest

from shop import parse_price


@pytest.mark.parametrize("text, expected", [
    ("3", 3),
    ("2.50", 2.5),
    ("2,50", 2.5),
    ("€ 12", 12),
    (" 4 € ", 4),
])
def test_prices(text, expected):
    assert parse_price(text) == expected


@pytest.mark.parametrize("text", ["", "free", "1,2,3"])
def test_nonsense(text):
    with pytest.raises(ValueError):
        parse_price(text)
```

```python "Eight tests"
import pytest

pytest.main(["-q", "--no-header", "test_price.py"])
```
```output
........                                                                 [100%]
8 passed in 0.01s
```

If one case fails, the others still run, and pytest says which one it was. A table of cases is also the clearest explanation of what a function should do.

### Fixtures

```given test_basket.py "A basket for everyone"
import pytest

from shop import Basket, save_total


@pytest.fixture
def basket():
    basket = Basket()
    basket.add("tea", 2.5, 4)
    basket.add("pie", 12)
    return basket


def test_total(basket):
    assert basket.total() == 22


def test_adding_the_same_product(basket):
    basket.add("tea", 2.5)
    assert basket.lines["tea"] == (2.5, 5)


def test_every_test_gets_a_new_one(basket):
    assert basket.lines["tea"] == (2.5, 4)


def test_saving(basket, tmp_path):
    path = tmp_path / "total.txt"
    save_total(basket, path)
    assert path.read_text(encoding="utf-8") == "22.00\n"
```

```python "Run them"
import pytest

pytest.main(["-q", "--no-header", "test_basket.py"])
```
```output
....                                                                     [100%]
4 passed in 0.01s
```

### What about today?

```python "Hand over the date"
from datetime import date

from shop import greeting

print(greeting(date(2027, 1, 1)))
print(greeting(date(2027, 1, 2)))
```
```output
Happy new year!
Hello!
```

A function that calls `date.today()` itself can only be tested on New Year's Day. `greeting` lets you pass a date. In the real program you leave it out, and in a test you choose. The same trick works for chance, files and the network: **hand it over from outside**. Code that's easy to test is nearly always better code too.

### A realistic one: no real mail, please

```given orders.py "It sends mail"
def ship(order, send_mail, stock):
    """Take the order from the stock, and tell the customer."""
    if stock.get(order["product"], 0) < order["amount"]:
        send_mail(order["email"], "Sorry, we've run out")
        return False
    stock[order["product"]] -= order["amount"]
    send_mail(order["email"], f"{order['amount']} x {order['product']} is on its way")
    return True
```

```given test_orders.py "Two kinds of stand-ins"
from unittest.mock import Mock

import pytest

from orders import ship


class FakeMail:
    """A fake: a simple, working version of our own."""
    def __init__(self):
        self.sent = []

    def __call__(self, address, text):
        self.sent.append((address, text))


@pytest.fixture
def order():
    return {"product": "tea", "amount": 3, "email": "ana@example.com"}


def test_with_a_fake(order):
    mail, stock = FakeMail(), {"tea": 5}
    assert ship(order, mail, stock) is True
    assert stock == {"tea": 2}
    assert mail.sent == [("ana@example.com", "3 x tea is on its way")]


def test_with_a_mock(order):
    mail = Mock()
    assert ship(order, mail, {"tea": 1}) is False
    mail.assert_called_once_with("ana@example.com", "Sorry, we've run out")
```

```python "Nobody gets a real mail"
import pytest

pytest.main(["-q", "--no-header", "test_orders.py"])
```
```output
..                                                                       [100%]
2 passed in 0.03s
```

A **fake** is a small class of your own that really works, but keeps everything in memory. A **mock** only remembers what was done to it. Fakes are more work, and usually clearer. Use a mock if you only need to know *that* something was called.

> **Try this:** what should `ship` do if sending the mail fails? Write a test with `Mock(side_effect=ConnectionError)`.

## Common mistakes

### Testing the mock

```python wrong "What was tested here?"
from unittest.mock import Mock

calculator = Mock()
calculator.add.return_value = 5
assert calculator.add(2, 2) == 5
print("passed")
```
```output
passed
```

Nothing of your own code ran. The more mocks there are in a test, the less it tests. If you need five of them, the function probably does too much.

### A test that knows too much

A test that checks every step *inside* a function breaks as soon as you tidy it up, although the result is still right. Test what comes out, not how it's done.

### Shared data

```python wrong "The second one depends on the first"
items = []

def test_add():
    items.append("tea")
    assert len(items) == 1

def test_empty():
    assert len(items) == 0

test_add()
test_empty()
```
```output
Traceback (most recent call last):
  File "main.py", line 11, in <module>
    test_empty()
    ~~~~~~~~~~^^
  File "main.py", line 8, in test_empty
    assert len(items) == 0
           ^^^^^^^^^^^^^^^
AssertionError
```

Alone, `test_empty` passes. After the other one, it fails. Make the list in a fixture, and each test gets its own.

### Chasing 100 percent

`python -m pytest --cov` (with the package `pytest-cov`) shows which lines are never run by a test. It's useful for finding forgotten corners. But a line that was run isn't yet a line that was checked. A few good tests of the difficult parts are worth more than a perfect score.

## Exercises

::: exercise write-cases "A table of cases"
`is_leap(year)` tells if a year is a leap year: divisible by 4, but not by 100, unless it's divisible by 400. Fill the list `CASES` with at least four pairs `(year, answer)`, so that every part of the rule is tested.

```starter
def is_leap(year):
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)

CASES = [(2024, True)]

def test_leap():
    for year, answer in CASES:
        assert is_leap(year) is answer, year

test_leap()
print(len(CASES), "cases passed")
```
hint: You need an ordinary year, a leap year, a year such as 1900, and a year such as 2000.
```solution
def is_leap(year):
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)

CASES = [(2023, False), (2024, True), (1900, False), (2000, True)]

def test_leap():
    for year, answer in CASES:
        assert is_leap(year) is answer, year

test_leap()
print(len(CASES), "cases passed")
```

```tests
def _notices(broken):
    return any(broken(year) is not answer for year, answer in CASES)
# The cases are right
assert all(is_leap(_y) is _a for _y, _a in CASES), "One of your cases has a wrong answer."
assert len(CASES) >= 4, f"There are {len(CASES)} cases. I'd like at least 4."
# They notice a wrong rule
assert _notices(lambda y: True), "Your cases don't notice when every year is a leap year. Add an ordinary year."
assert _notices(lambda y: y % 4 == 0), "Your cases don't notice when the rule about 100 is missing."
assert _notices(lambda y: y % 4 == 0 and y % 100 != 0), "Your cases don't notice when the rule about 400 is missing."
```
```wrong
def is_leap(year):
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)

CASES = [(2023, False), (2024, True), (2020, True), (2021, False), (1900, False)]

def test_leap():
    for year, answer in CASES:
        assert is_leap(year) is answer, year
```
:::

::: exercise hand-over "Make it testable"
`lucky_number()` picks a number with `random`, and `is_open()` looks at the clock. So you can't test them. Change them: `lucky_number(source=random)` uses `source.randint(1, 10)`, and `is_open(now=None)` uses `now` if it's given. The shop is open from 9 to 17 o'clock (17:00 is closed).

```starter
import random
from datetime import datetime

def lucky_number():
    return random.randint(1, 10)

def is_open():
    return 9 <= datetime.now().hour < 17

print(1 <= lucky_number() <= 10)
```
hint: A module can be a default value too: `def lucky_number(source=random):`.
hint: `now = now or datetime.now()`
```solution
import random
from datetime import datetime

def lucky_number(source=random):
    return source.randint(1, 10)

def is_open(now=None):
    now = now or datetime.now()
    return 9 <= now.hour < 17

print(1 <= lucky_number() <= 10)
print(is_open(datetime(2026, 12, 24, 16, 59)))
```

```tests
class _Source:
    def randint(self, low, high):
        return (low, high)
# The number comes from the source
assert lucky_number(_Source()) == (1, 10), f"With a stand-in as the source I got {lucky_number(_Source())}."
# Open and closed
_at = lambda h, m=0: is_open(datetime(2026, 12, 24, h, m))
assert [_at(8, 59), _at(9), _at(16, 59), _at(17)] == [False, True, True, False], f"At 8:59, 9:00, 16:59 and 17:00 I got {[_at(8, 59), _at(9), _at(16, 59), _at(17)]}."
# Without arguments, they still work
assert 1 <= lucky_number() <= 10 and is_open() in (True, False)
```
```wrong
import random
from datetime import datetime

def lucky_number(source=random):
    return random.randint(1, 10)

def is_open(now=datetime.now()):
    return 9 <= now.hour <= 17
```
:::

::: exercise fake-store "Write a fake"
`remember(store, name, text)` uses a store with two methods: `load(name)` gives the text or `None`, and `save(name, text)`. The real one writes to a server. Write a class `FakeStore` that keeps everything in a dictionary, and counts the calls of `save` in `saves`.

```starter
def remember(store, name, text):
    """Add a line, unless it's there already."""
    old = store.load(name) or ""
    if text not in old.splitlines():
        store.save(name, old + text + "\n")

class FakeStore:
    pass
```
hint: In `__init__`: `self.data = {}` and `self.saves = 0`.
```solution
def remember(store, name, text):
    """Add a line, unless it's there already."""
    old = store.load(name) or ""
    if text not in old.splitlines():
        store.save(name, old + text + "\n")

class FakeStore:
    def __init__(self):
        self.data = {}
        self.saves = 0

    def load(self, name):
        return self.data.get(name)

    def save(self, name, text):
        self.data[name] = text
        self.saves += 1

store = FakeStore()
remember(store, "todo", "call Bo")
remember(store, "todo", "call Bo")
print(store.data, store.saves)
```

```tests
_s = FakeStore()
# Something that isn't there
assert _s.load("x") is None, "load should give None for an unknown name."
# Two lines
remember(_s, "todo", "call Bo")
remember(_s, "todo", "buy milk")
assert _s.load("todo") == "call Bo\nbuy milk\n", f"The store has {_s.load('todo')!r}."
# The count
remember(_s, "todo", "call Bo")
assert _s.saves == 2, f"After two new lines and one double, saves is {_s.saves}."
# A second store starts empty
assert FakeStore().load("todo") is None and FakeStore().saves == 0
```
```wrong
def remember(store, name, text):
    old = store.load(name) or ""
    if text not in old.splitlines():
        store.save(name, old + text + "\n")

class FakeStore:
    data = {}
    saves = 0

    def load(self, name):
        return self.data.get(name)

    def save(self, name, text):
        self.data[name] = text
        self.saves += 1
```
:::

## Quiz

```quiz
? What does a fixture do?
- It repairs broken tests :: Only you can do that.
+ It makes something ready for each test that asks for it :: Always a new one, so tests can't get in each other's way.
- It runs all tests at the same time :: That's another plug-in.

? How do you test a function that depends on today's date?
- Run the test on the right day :: That's once a year.
+ Let the function accept a date, and pass one in the test :: Hand it over from outside.
- You can't :: You can, with a small change.

? What's the danger of a lot of mocks?
- They're slow :: They're very fast.
+ In the end, you're only testing the mocks :: If everything is a stand-in, what's real?
- pytest doesn't allow it :: It does.
```
