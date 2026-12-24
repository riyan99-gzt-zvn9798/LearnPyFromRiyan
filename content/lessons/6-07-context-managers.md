---
id: 6.7
title: Context managers
summary: Write your own `with`, so that tidying up can't be forgotten.
before: files with `with` (lesson 4.3), classes (lesson 5.1) and generators (lesson 6.2)
related: 4.1, 4.3, 6.2, 7.5
source: GE050 | Intermediate Python | Muhammad Yasoob Ullah Khalid | chapter 27, Context Managers | https://book.pythontips.com/en/latest/context_managers.html
source: GE111 | Python 3 Module of the Week | Doug Hellmann | contextlib, Context Manager Utilities | https://pymotw.com/3/contextlib/index.html
source: GE093 | Python documentation | Python Software Foundation | library, contextlib | https://docs.python.org/3/library/contextlib.html
---

## What it is and when to use it

`with open(...) as file:` closes the file at the end of the block, whatever happens. An object that works like that is a **context manager**. It does something at the beginning, and something at the end, also if there's an error in between.

You can make them yourself, for every pair of actions that belong together:

- open and close, connect and disconnect
- change a setting, and put it back
- start a clock, and stop it
- make a temporary folder, and remove it

You could do it with `try` and `finally`. But then you have to remember it every time. With a context manager, you write it once.

## The syntax

### As a class

```syntax
class Timer:
    def __enter__(self):
        self.start = time.perf_counter()
        return self

    def __exit__(self, kind, error, trace):
        self.seconds = time.perf_counter() - self.start
        return False
---
def __enter__(self): :: Runs at the start of the `with` block.
return self :: What `as` gets. That can be any object.
def __exit__(self, kind, error, trace): :: Runs at the end, always. After an error, the arguments tell you which one. Otherwise they're all `None`.
return False :: Lets an error go on. `return True` would swallow it.
```

### As a function

```syntax
from contextlib import contextmanager

@contextmanager
def timer(name):
    start = time.perf_counter()
    try:
        yield
    finally:
        print(name, time.perf_counter() - start)
---
@contextmanager :: Makes a context manager out of a generator.
yield :: Here the `with` block runs. What's above goes before it, and what's below goes after it. `yield value` gives `as` something.
finally: :: Makes sure the end also runs after an error.
```

The second way is shorter, and usually all you need.

## Examples

### Before and after

```python "The order of things"
from contextlib import contextmanager

@contextmanager
def section(title):
    print(f"--- {title}")
    try:
        yield title.upper()
    finally:
        print("--- end")

with section("menu") as name:
    print("soup", name)

try:
    with section("broken"):
        print(1 / 0)
except ZeroDivisionError:
    print("The error came through, but after the end line")
```
```output
--- menu
soup MENU
--- end
--- broken
--- end
The error came through, but after the end line
```

### Change something for a moment

```python "And put it back"
import os
from contextlib import contextmanager
from pathlib import Path

@contextmanager
def working_in(folder):
    before = Path.cwd()
    Path(folder).mkdir(exist_ok=True)
    os.chdir(folder)
    try:
        yield
    finally:
        os.chdir(before)

with working_in("drafts"):
    Path("note.txt").write_text("hi", encoding="utf-8")
    print(Path.cwd().name)

print(Path("drafts/note.txt").exists(), Path("note.txt").exists())
```
```output
drafts
True False
```

Python has this one ready-made: `contextlib.chdir`.

### Ready-made ones

```python "Four that come with Python"
import io
import tempfile
from contextlib import redirect_stdout, suppress
from decimal import Decimal, localcontext
from pathlib import Path

with suppress(FileNotFoundError):
    Path("old.txt").unlink()              # it's fine if it isn't there

with tempfile.TemporaryDirectory() as folder:
    path = Path(folder, "scratch.txt")
    path.write_text("temporary", encoding="utf-8")
print(path.exists())

with redirect_stdout(io.StringIO()) as caught:
    print("hello")
print("Caught:", repr(caught.getvalue()))

with localcontext() as settings:
    settings.prec = 4
    print(Decimal(1) / Decimal(3))
```
```output
False
Caught: 'hello\n'
0.3333
```

### A realistic one: all or nothing

```python "Undo when something fails"
class Transaction:
    """Changes to a dictionary. If anything goes wrong, all of them are undone."""

    def __init__(self, data):
        self.data = data

    def __enter__(self):
        self.backup = dict(self.data)
        return self.data

    def __exit__(self, kind, error, trace):
        if kind is not None:
            self.data.clear()
            self.data.update(self.backup)
            print("Undone, because of", kind.__name__)
        return False

accounts = {"Ana": 100, "Bo": 20}

def pay(sender, receiver, amount):
    with Transaction(accounts) as data:
        data[sender] -= amount
        if data[sender] < 0:
            raise ValueError("not enough money")
        data[receiver] += amount

pay("Ana", "Bo", 30)
print(accounts)
try:
    pay("Bo", "Ana", 500)
except ValueError as problem:
    print("Failed:", problem)
print(accounts)
```
```output
{'Ana': 70, 'Bo': 50}
Undone, because of ValueError
Failed: not enough money
{'Ana': 70, 'Bo': 50}
```

Databases work like this: either everything is saved, or nothing is. You'll see that in [[7.5|lesson 7.5]].

> **Try this:** write the same thing with `@contextmanager`. Where does the undoing go?

## Common mistakes

### Forgetting `try` and `finally`

```python wrong "The end doesn't come"
from contextlib import contextmanager

@contextmanager
def lights():
    print("lights on")
    yield
    print("lights off")

try:
    with lights():
        raise ValueError("oops")
except ValueError:
    print("Is it dark?")
```
```output
lights on
Is it dark?
```

The error appears at the `yield`, so the line below it never runs. Put the `yield` in a `try`, and the last part in `finally`:

```python fixed "Always off"
from contextlib import contextmanager

@contextmanager
def lights():
    print("lights on")
    try:
        yield
    finally:
        print("lights off")

try:
    with lights():
        raise ValueError("oops")
except ValueError:
    print("Is it dark?")
```
```output
lights on
lights off
Is it dark?
```

### Swallowing errors by accident

```python wrong "Nobody hears about it"
class Quiet:
    def __enter__(self):
        return self

    def __exit__(self, *details):
        return "done"

with Quiet():
    print(1 / 0)
print("All fine?")
```
```output
All fine?
```

If `__exit__` returns something that counts as true, the error disappears. Return nothing, or `False`.

### Using it after the end

```python wrong "Too late"
with open("a.txt", "w", encoding="utf-8") as file:
    file.write("first")
file.write("second")
```
```output
Traceback (most recent call last):
  File "main.py", line 3, in <module>
    file.write("second")
    ~~~~~~~~~~^^^^^^^^^^
ValueError: I/O operation on closed file.
```

The name `file` still exists after the block, but the file is closed.

## Exercises

::: exercise tag-block "A block between tags"
Write a context manager `element(name)` that prints `<name>` before the block, and `</name>` after it, also if there's an error in the block.

```starter
from contextlib import contextmanager

def element(name):
    pass

print("<p>")
print("hello")
print("</p>")
```
hint: A generator with `@contextmanager` above it.
hint: `print`, then `try: yield`, then `finally: print`.
```solution
from contextlib import contextmanager

@contextmanager
def element(name):
    print(f"<{name}>")
    try:
        yield
    finally:
        print(f"</{name}>")

with element("p"):
    print("hello")
```

```tests
# Before and after
import contextlib as _c, io as _io
def _printed(fail=False):
    screen = _io.StringIO()
    with _c.redirect_stdout(screen):
        try:
            with element("li"):
                print("x")
                if fail:
                    raise KeyError
        except KeyError:
            print("caught")
    return screen.getvalue().split()
assert _printed() == ["<li>", "x", "</li>"], f"I got {_printed()}."
# With an error in the block
assert _printed(True) == ["<li>", "x", "</li>", "caught"], f"With an error in the block, I got {_printed(True)}."
```
```wrong
from contextlib import contextmanager

@contextmanager
def element(name):
    print(f"<{name}>")
    yield
    print(f"</{name}>")
```
:::

::: exercise change-setting "Only for a moment"
Write `changed(settings, **new)`. In the block, the dictionary `settings` has the new values. After it, everything is as it was, also keys that weren't there before.

```starter
from contextlib import contextmanager

@contextmanager
def changed(settings, **new):
    settings.update(new)
    yield settings

options = {"theme": "light"}
with changed(options, theme="dark", size=12):
    print(options)
print(options)
```
hint: Keep a copy first: `before = dict(settings)`.
hint: At the end: `settings.clear()` and `settings.update(before)`, in `finally`.
```solution
from contextlib import contextmanager

@contextmanager
def changed(settings, **new):
    before = dict(settings)
    settings.update(new)
    try:
        yield settings
    finally:
        settings.clear()
        settings.update(before)

options = {"theme": "light"}
with changed(options, theme="dark", size=12):
    print(options)
print(options)
```

```tests
# In the block
_o = {"theme": "light"}
with changed(_o, theme="dark", size=12):
    _inside = dict(_o)
assert _inside == {"theme": "dark", "size": 12}, f"In the block it's {_inside}."
# After the block
assert _o == {"theme": "light"}, f"After the block it's {_o}."
# After an error
try:
    with changed(_o, theme="dark"):
        raise RuntimeError
except RuntimeError:
    pass
assert _o == {"theme": "light"}, f"After an error in the block it's {_o}."
```
```wrong
from contextlib import contextmanager

@contextmanager
def changed(settings, **new):
    before = dict(settings)
    settings.update(new)
    try:
        yield settings
    finally:
        settings.update(before)
```
:::

::: exercise counter-class "Who's inside?"
Write a class `Room` that you can use with `with`. `room.people` is the number of blocks that are busy right now. It starts at 0, goes up at the start of a block and down at the end. `with room as r` gives the room itself.

```starter
class Room:
    def __init__(self):
        self.people = 0

room = Room()
print(room.people)
```
hint: `__enter__` adds one and returns `self`.
hint: `__exit__` has four parameters: `self`, and three for an error.
```solution
class Room:
    def __init__(self):
        self.people = 0

    def __enter__(self):
        self.people += 1
        return self

    def __exit__(self, kind, error, trace):
        self.people -= 1
        return False

room = Room()
with room:
    print(room.people)
print(room.people)
```

```tests
# One, two, and back to none
_r = Room()
assert hasattr(Room, "__enter__") and hasattr(Room, "__exit__"), "The class needs __enter__ and __exit__."
with _r as _same:
    assert _same is _r, "`with room as r` should give the room."
    assert _r.people == 1, f"In one block, people is {_r.people}."
    with _r:
        assert _r.people == 2, f"In a block in a block, people is {_r.people}."
assert _r.people == 0, f"At the end, people is {_r.people}."
# Errors go through, and the number is still right
try:
    with _r:
        raise KeyError("x")
except KeyError:
    pass
else:
    assert False, "An error in the block should come out again."
assert _r.people == 0, f"After an error, people is {_r.people}."
```
```wrong
class Room:
    def __init__(self):
        self.people = 0

    def __enter__(self):
        self.people = 1
        return self

    def __exit__(self, kind, error, trace):
        self.people = 0
        return False
```
:::

## Quiz

```quiz
? What does this print?
| from contextlib import contextmanager
|
| @contextmanager
| def step():
|     print("a")
|     yield
|     print("c")
|
| with step():
|     print("b")
- `b` and then `a` :: The part above `yield` runs before the block.
+ `a` and then `b` and then `c` :: Above the `yield`, the block, below the `yield`.
- `a` and then `c` and then `b` :: The block runs at the `yield`, in the middle.

? What does it mean if `__exit__` returns `True`?
- Everything went well :: It isn't about that.
+ An error in the block is swallowed :: The program goes on as if nothing happened.
- The block runs again :: A `with` block runs once.

? When does the end part run?
- Only if there was no error :: Then `with` would be of little use.
- Only if there was an error :: It also runs after a normal end.
+ Always, also after `return`, `break` or an error :: That's what it's for.
```
