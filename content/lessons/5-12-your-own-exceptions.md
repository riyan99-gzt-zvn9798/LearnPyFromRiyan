---
id: 5.12
title: Your own exceptions
summary: Give the errors of your program a name, so that others can catch exactly those.
before: handling and raising errors (lessons 4.1 and 4.2) and inheritance (lesson 5.6)
related: 4.1, 4.2, 5.6, 7.13
source: GE093 | Python documentation | Python Software Foundation | tutorial, sections 8.5 and 8.6 | https://docs.python.org/3/tutorial/errors.html#user-defined-exceptions
source: GE120 | Research Software Engineering with Python | Damien Irving and others | chapter 12, Handling Errors | https://third-bit.com/py-rse/errors.html
source: GE013 | Beyond the Basic Stuff with Python | Al Sweigart | chapter 17, Properties (setters that raise errors) | https://inventwithpython.com/beyond/chapter17.html
---

## What it is and when to use it

`ValueError` says that a value makes no sense. But which one, and what for? If your shop raises a `ValueError` for an unknown product, and `int("x")` does too, the caller can't tell them apart.

So you can make a kind of error of your own: `OutOfStock`, `UnknownProduct`. It's a small class. The name alone says what happened, and others can catch exactly that one.

You'd use it when:

- the caller will want to do something special for this problem
- you want to pass data along with the error, such as how many are left
- you write a module or package for others. Then one shared parent for all your errors is a kindness

For a simple check in a small program, `ValueError` with a good message is enough.

## The syntax

```syntax
class ShopError(Exception):
    """Something went wrong in the shop."""

class OutOfStock(ShopError):
    """There isn't enough of a product."""

raise OutOfStock("only 2 teas left")
---
class ShopError(Exception): :: Inherit from `Exception`. That's all it takes.
"""Something went wrong in the shop.""" :: An explanation. You don't even need `pass`, because this is a line of code already.
class OutOfStock(ShopError): :: A special kind of `ShopError`.
raise OutOfStock("only 2 teas left") :: You raise it like any other error.
```

`except ShopError` catches `ShopError` and everything that inherits from it. So with this little family tree, the caller can choose: everything from the shop, or only one kind.

The names of errors often end in `Error`. If the name is clear without it, as here, you can leave it out.

### How the built-in ones are related

- `LookupError` also catches `IndexError` and `KeyError`.
- `ArithmeticError` also catches `ZeroDivisionError` and `OverflowError`.
- `OSError` also catches `FileNotFoundError`, `PermissionError` and `TimeoutError`.
- `ValueError` also catches `UnicodeDecodeError` and `json.JSONDecodeError`.
- `Exception` catches nearly everything.

## Examples

### A family of errors

```python "Catch one, or all of them"
class ShopError(Exception):
    """Something went wrong in the shop."""

class UnknownProduct(ShopError):
    """We don't sell this."""

class OutOfStock(ShopError):
    """There isn't enough of it."""

STOCK = {"tea": 2, "cake": 0}

def take(product, amount):
    if product not in STOCK:
        raise UnknownProduct(product)
    if STOCK[product] < amount:
        raise OutOfStock(f"{product}: {STOCK[product]} left")
    STOCK[product] -= amount

for product, amount in [("tea", 1), ("cake", 1), ("cola", 1)]:
    try:
        take(product, amount)
        print("Sold:", product)
    except OutOfStock as problem:
        print("Order more of it.", problem)
    except ShopError as problem:
        print(type(problem).__name__, "-", problem)
```
```output
Sold: tea
Order more of it. cake: 0 left
UnknownProduct - cola
```

The special one comes first. If `except ShopError` were on top, it would catch everything, and `OutOfStock` would never get its turn.

### Data in the error

```python "More than a message"
class NotEnoughMoney(Exception):
    def __init__(self, balance, amount):
        super().__init__(f"you have {balance}, and need {amount}")
        self.missing = amount - balance

def pay(balance, amount):
    if amount > balance:
        raise NotEnoughMoney(balance, amount)
    return balance - amount

try:
    pay(20, 50)
except NotEnoughMoney as problem:
    print(problem)
    print(f"{problem.missing} short")
```
```output
you have 20, and need 50
30 short
```

The program can work with `problem.missing`. Never make other code dig a number out of the text of a message.

### Translate errors at the border

```python wrong "The cause is kept"
import json

class ConfigError(Exception):
    """The settings can't be used."""

def read_settings(text):
    try:
        return json.loads(text)
    except json.JSONDecodeError as problem:
        raise ConfigError(f"line {problem.lineno} isn't valid JSON") from problem

print(read_settings('{"theme": "dark"}'))
read_settings('{"theme": }')
```
```output
{'theme': 'dark'}
Traceback (most recent call last):
  File "main.py", line 8, in read_settings
    return json.loads(text)
           ~~~~~~~~~~^^^^^^
  (lines inside Python's libraries left out)
json.decoder.JSONDecodeError: Expecting value: line 1 column 11 (char 10)

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  File "main.py", line 13, in <module>
    read_settings('{"theme": }')
    ~~~~~~~~~~~~~^^^^^^^^^^^^^^^
  File "main.py", line 10, in read_settings
    raise ConfigError(f"line {problem.lineno} isn't valid JSON") from problem
ConfigError: line 1 isn't valid JSON
```

Whoever calls `read_settings` doesn't have to know that there's JSON inside. If you change to another format one day, they still catch `ConfigError`. `from problem` keeps the original error for whoever has to repair it.

### A realistic one: check a booking

```python "All the problems, each with its place"
class BookingError(Exception):
    """A booking can't be accepted."""

class FieldError(BookingError):
    def __init__(self, field, message):
        super().__init__(f"{field}: {message}")
        self.field = field

def check(booking):
    problems = []
    if not booking.get("name"):
        problems.append(FieldError("name", "is empty"))
    if not booking.get("guests", "").isdigit():
        problems.append(FieldError("guests", "must be a number"))
    if booking.get("day") not in {"fri", "sat"}:
        problems.append(FieldError("day", "we're only open on fri and sat"))
    return problems

def accept(booking):
    problems = check(booking)
    if problems:
        raise ExceptionGroup("the booking has mistakes", problems)
    return "See you " + booking["day"]

print(accept({"name": "Ana", "guests": "2", "day": "fri"}))
try:
    accept({"name": "", "guests": "two", "day": "sat"})
except* FieldError as group:
    for problem in group.exceptions:
        print("Please repair", problem)
```
```output
See you fri
Please repair name: is empty
Please repair guests: must be a number
```

An error is an object like any other: you can make it, and put it in a list, before anyone raises it. An `ExceptionGroup` holds several errors at once, and you catch those with `except*`. You'll meet it again in [[6.14|lesson 6.14]], where several tasks can fail at the same time.

> **Try this:** add a field `phone`, and count how many problems a completely empty booking has.

## Common mistakes

### Inheriting from `BaseException`

`BaseException` is the parent of `KeyboardInterrupt` and `SystemExit` too, and those aren't really errors. Someone who writes `except Exception` expects to catch your error with it. Inherit from `Exception`.

### Losing the message

```python wrong "An error without a word"
class NoSeats(Exception):
    def __init__(self, wanted):
        self.wanted = wanted

    def __str__(self):
        return ""

try:
    raise NoSeats(4)
except NoSeats as problem:
    print("Problem:", problem)
```
```output
Problem: 
```

Give the message to the parent, as in `super().__init__(f"no {wanted} seats left")`. Then you don't need a `__str__` at all.

### A class for everything

```python wrong "What's the difference?"
class PriceIsNegativeError(Exception): pass
class PriceIsTooHighError(Exception): pass
class PriceIsNotANumberError(Exception): pass

for kind in [PriceIsNegativeError, PriceIsTooHighError]:
    print(kind.__name__)
```
```output
PriceIsNegativeError
PriceIsTooHighError
```

Nobody will treat these three differently. One `InvalidPrice` with a good message does the job. Make a new class when somebody will catch it on its own.

## Exercises

::: exercise door-errors "Two errors at the door"
Make `DoorError`, and two kinds of it: `DoorLocked` and `DoorOpen`. Then write `open_door(state)`. It returns `"open"` if the state is `"closed"`, raises `DoorLocked` for `"locked"` and `DoorOpen` for `"open"`.

```starter
class DoorError(Exception):
    """A problem with the door."""

def open_door(state):
    return "open"
```
hint: `class DoorLocked(DoorError):` with a line of explanation in it.
```solution
class DoorError(Exception):
    """A problem with the door."""

class DoorLocked(DoorError):
    """You need a key."""

class DoorOpen(DoorError):
    """It's open already."""

def open_door(state):
    if state == "locked":
        raise DoorLocked("find the key first")
    if state == "open":
        raise DoorOpen("just walk in")
    return "open"

print(open_door("closed"))
```

```tests
# A closed door opens
assert open_door("closed") == "open"
# The family is right
assert issubclass(DoorLocked, DoorError) and issubclass(DoorOpen, DoorError), "Both should inherit from DoorError."
# Each state has its own error
def _kind(state):
    try:
        open_door(state)
    except DoorError as problem:
        return type(problem)
assert _kind("locked") is DoorLocked, f"For a locked door I got {_kind('locked')}."
assert _kind("open") is DoorOpen, f"For an open door I got {_kind('open')}."
```
```wrong
class DoorError(Exception):
    """A problem with the door."""

class DoorLocked(DoorError):
    """You need a key."""

class DoorOpen(DoorError):
    """It's open already."""

def open_door(state):
    if state != "closed":
        raise DoorLocked("no")
    return "open"
```
:::

::: exercise limit-error "An error that knows more"
Make `TooHeavy`, an error that is made with `TooHeavy(weight, limit)`. Its text is `12 kg, but the limit is 10 kg`, and it has an attribute `extra` with the difference. Then write `lift(weight, limit=10)`, which returns `"lifted"` or raises that error.

```starter
class TooHeavy(Exception):
    pass

def lift(weight, limit=10):
    return "lifted"

print(lift(5))
```
hint: In `__init__(self, weight, limit)`, give the text to `super().__init__(...)`.
hint: `self.extra = weight - limit`
```solution
class TooHeavy(Exception):
    def __init__(self, weight, limit):
        super().__init__(f"{weight} kg, but the limit is {limit} kg")
        self.extra = weight - limit

def lift(weight, limit=10):
    if weight > limit:
        raise TooHeavy(weight, limit)
    return "lifted"

print(lift(5))
```

```tests
# Up to the limit it works
assert lift(5) == "lifted" and lift(10) == "lifted"
# Above it, there's an error with a text
try:
    lift(12)
except TooHeavy as _problem:
    assert str(_problem) == "12 kg, but the limit is 10 kg", f"The text is {str(_problem)!r}."
    # And it knows how much too heavy
    assert _problem.extra == 2, f"extra is {_problem.extra}."
else:
    assert False, "lift(12) should raise TooHeavy."
# Another limit
try:
    lift(30, limit=25)
except TooHeavy as _problem:
    assert _problem.extra == 5 and "25" in str(_problem)
else:
    assert False, "lift(30, limit=25) should raise TooHeavy."
```
```wrong
class TooHeavy(Exception):
    def __init__(self, weight, limit):
        super().__init__(f"{weight} kg, but the limit is 10 kg")
        self.extra = weight - limit

def lift(weight, limit=10):
    if weight > limit:
        raise TooHeavy(weight, limit)
    return "lifted"
```
:::

::: exercise translate-error "Translate the error"
`load_scores(name)` reads a number from a file. Two things can go wrong: the file isn't there, or it doesn't hold a number. In both cases, raise a `ScoreError` with the name of the file in the message. Keep the original error as its cause.

```starter
class ScoreError(Exception):
    """The score can't be read."""

def load_scores(name):
    with open(name, encoding="utf-8") as file:
        return int(file.read())
```
hint: `except (FileNotFoundError, ValueError) as problem:`
hint: `raise ScoreError(f"can't read {name}") from problem`
```solution
class ScoreError(Exception):
    """The score can't be read."""

def load_scores(name):
    try:
        with open(name, encoding="utf-8") as file:
            return int(file.read())
    except (FileNotFoundError, ValueError) as problem:
        raise ScoreError(f"can't read {name}") from problem
```

```tests
# A good file
with open("_good.txt", "w", encoding="utf-8") as _file:
    _file.write("12")
assert load_scores("_good.txt") == 12
# A file that isn't there
def _error(name):
    try:
        load_scores(name)
    except ScoreError as problem:
        return problem
    except Exception as problem:
        raise AssertionError(f"For {name} there's still a {type(problem).__name__}.") from None
_e = _error("_none.txt")
assert "_none.txt" in str(_e) and isinstance(_e.__cause__, FileNotFoundError), "The message needs the name, and `from problem` keeps the cause."
# A file with something else in it
with open("_bad.txt", "w", encoding="utf-8") as _file:
    _file.write("many")
_e = _error("_bad.txt")
assert "_bad.txt" in str(_e) and isinstance(_e.__cause__, ValueError), "The same goes for a file without a number."
```
```wrong
class ScoreError(Exception):
    """The score can't be read."""

def load_scores(name):
    try:
        with open(name, encoding="utf-8") as file:
            return int(file.read())
    except FileNotFoundError as problem:
        raise ScoreError(f"can't read {name}") from problem
```
:::

## Quiz

```quiz
? What does this print?
| class AppError(Exception): pass
| class SaveError(AppError): pass
|
| try:
|     raise SaveError("disk full")
| except AppError as e:
|     print(type(e).__name__, e)
- `AppError disk full` :: The error keeps its own type.
+ `SaveError disk full` :: `except AppError` also catches its subclasses.
- Nothing, and the program stops :: A `SaveError` is an `AppError`, so it's caught.

? In which order do you write these two?
+ First `except SaveError`, then `except AppError` :: The special one goes first.
- First `except AppError`, then `except SaveError` :: Then the first one catches everything.
- The order doesn't matter :: Python takes the first one that fits.

? Your error needs to say how many seats are left. What's best?
- Only in the message :: Then the program has to read a text to find a number.
+ As an attribute, and in the message too :: One for the program, one for people.
- In a global variable :: Then two errors at once would mix things up.
```
