---
id: 5.13
title: Interfaces
summary: Agree on what an object can do, not on what it is.
before: inheritance, composition and type hints (lessons 5.6, 5.7 and 5.9)
related: 5.6, 5.7, 5.8, 6.8, 7.13
source: GE093 | Python documentation | Python Software Foundation | library, abc, and library, typing.Protocol | https://docs.python.org/3/library/abc.html
source: GE142 | Think Python, 3rd edition | Allen B. Downey | chapter 17, Inheritance (polymorphism) | https://allendowney.github.io/ThinkPython/chap17.html
source: GE010 | Architecture Patterns with Python | Harry Percival and Bob Gregory | chapter 2, Repository Pattern (abstract classes, duck typing and protocols) | https://www.cosmicpython.com/book/chapter_02_repository.html
---

## What it is and when to use it

`print(..., file=x)` writes to `x`. What must `x` be? A file, you'd say. But anything with a method `write` will do. `print` doesn't ask what it is, only calls `x.write(...)`. If it walks like a duck and quacks like a duck, it's treated as a duck. That's why this is called **duck typing**.

The list of methods that something needs is its **interface**. Python lets you do three things with it, from loose to strict:

1. **Say nothing.** Just call the method. If it isn't there, you get an error at that moment. Fine for most programs.
2. **A protocol.** You write down which methods are needed. Type checkers check it, before the program runs. The classes themselves don't have to know about it.
3. **An abstract base class.** A parent with empty places. Python refuses to make an object if a method is missing.

You need 2 or 3 when several people write the parts, or when parts are made later: ways to pay, places to store things, plug-ins.

## The syntax

### A protocol

```syntax
from typing import Protocol

class Notifier(Protocol):
    def send(self, text: str) -> None: ...

def warn(notifier: Notifier) -> None:
    notifier.send("The oven is still on")
---
class Notifier(Protocol): :: Describes what's needed. You never make a `Notifier` object.
def send(self, text: str) -> None: ... :: The method, with its hints. The three dots are really written there: they mean "nothing here".
notifier: Notifier :: Anything with such a `send` method is fine, whatever its class.
```

### An abstract base class

```syntax
from abc import ABC, abstractmethod

class Store(ABC):
    @abstractmethod
    def save(self, name, text):
        """Keep the text under this name."""

    def save_all(self, items):
        for name, text in items.items():
            self.save(name, text)
---
class Store(ABC): :: `ABC` is short for abstract base class.
@abstractmethod :: Every subclass must write this method itself.
def save_all(self, items): :: An ordinary method. Subclasses get this one as a present.
```

### Which one?

| | Protocol | Abstract base class |
|---|---|---|
| Must a class inherit from it? | no | yes |
| Who checks? | a type checker | Python, when you make an object |
| Can it hold shared code? | better not | yes |

## Examples

### Duck typing

```python "Anything with a write method"
class Shouter:
    def __init__(self):
        self.heard = []

    def write(self, text):
        self.heard.append(text.upper())

ear = Shouter()
print("tea is ready", file=ear)
print(ear.heard)
```
```output
['TEA IS READY', '\n']
```

`Shouter` isn't a file, and doesn't inherit from anything. `print` doesn't mind. You see that it calls `write` twice: for the text and for the end of the line.

### A missing piece, found at once

```python wrong "The half-finished class"
from abc import ABC, abstractmethod

class Store(ABC):
    @abstractmethod
    def save(self, name, text): ...

    @abstractmethod
    def load(self, name): ...

class MemoryStore(Store):
    def __init__(self):
        self.data = {}

    def save(self, name, text):
        self.data[name] = text

store = MemoryStore()
```
```output
Traceback (most recent call last):
  File "main.py", line 17, in <module>
    store = MemoryStore()
TypeError: Can't instantiate abstract class MemoryStore without an implementation for abstract method 'load'
```

`load` is missing, and Python says so right when you try to make a `MemoryStore`, not three days later when someone wants to load something.

### Two classes, one agreement

```python "With a protocol"
from typing import Protocol

class Shape(Protocol):
    def area(self) -> float: ...

class Square:
    def __init__(self, side: float):
        self.side = side

    def area(self) -> float:
        return self.side ** 2

class Garden:
    def __init__(self, beds: list[float]):
        self.beds = beds

    def area(self) -> float:
        return sum(self.beds)

def seeds_needed(shape: Shape) -> float:
    return shape.area() * 25

print(seeds_needed(Square(2)), seeds_needed(Garden([1.5, 2])))
```
```output
100 87.5
```

`Square` and `Garden` have nothing to do with each other, and neither mentions `Shape`. If you'd pass a text to `seeds_needed`, mypy would complain, because a text has no `area`.

### A realistic one: change the storage

```python "One program, two kinds of storage"
from abc import ABC, abstractmethod
from pathlib import Path

class Store(ABC):
    @abstractmethod
    def save(self, name: str, text: str) -> None: ...

    @abstractmethod
    def load(self, name: str) -> str | None: ...

    def add_line(self, name: str, line: str) -> None:
        self.save(name, (self.load(name) or "") + line + "\n")

class MemoryStore(Store):
    def __init__(self):
        self.data = {}

    def save(self, name, text):
        self.data[name] = text

    def load(self, name):
        return self.data.get(name)

class FolderStore(Store):
    def __init__(self, folder):
        self.folder = Path(folder)
        self.folder.mkdir(exist_ok=True)

    def save(self, name, text):
        (self.folder / name).write_text(text, encoding="utf-8")

    def load(self, name):
        path = self.folder / name
        return path.read_text(encoding="utf-8") if path.exists() else None

def diary(store: Store):
    store.add_line("today", "rain")
    store.add_line("today", "soup")
    return store.load("today").splitlines()

print(diary(MemoryStore()))
print(diary(FolderStore("notes")))
print(Path("notes/today").exists())
```
```output
['rain', 'soup']
['rain', 'soup']
True
```

`diary` works with both, and with a third one that stores things in a database, which doesn't even exist yet. In a test you use `MemoryStore`: fast, and nothing to clean up. `add_line` is written once, on top of the two methods that every store must have.

> **Try this:** write a `LoudStore` that contains another store, prints every `save`, and passes everything on.

## Common mistakes

### Checking the type when you don't need to

```python wrong "Only lists are welcome"
def total(numbers):
    if type(numbers) is not list:
        raise TypeError("I need a list")
    return sum(numbers)

print(total([1, 2]))
print(total((1, 2)))
```
```output
3
Traceback (most recent call last):
  File "main.py", line 7, in <module>
    print(total((1, 2)))
          ~~~~~^^^^^^^^
  File "main.py", line 3, in total
    raise TypeError("I need a list")
TypeError: I need a list
```

A tuple, a set and a range would all have worked. Just use it. If you must check, `isinstance(x, SomeClass)` also accepts subclasses, and `type(x) is ...` doesn't.

### An interface with everything in it

If `Store` asks for twelve methods, every new store has to write twelve methods, also if only two are used. Keep interfaces small. One or two methods is normal.

### Making them too early

With one kind of storage and no plans for another, you don't need an abstract class. Write the class. When the second one comes, you'll see what they have in common, and that's a much better moment.

## Exercises

::: exercise duck-timer "Three ducks"
Write `run_all(jobs)`. Each job has a method `run()` that returns a text. Return a list of all the texts. A job without a `run` method gives the text `"skipped"` instead of an error.

```starter
class Mail:
    def run(self):
        return "mail sent"

def run_all(jobs):
    return []

print(run_all([Mail(), 5]))
```
hint: `hasattr(job, "run")` tells you if there is one. Or `try` it, and catch the `AttributeError`.
hint: With `try`, an `AttributeError` *inside* a job would be hidden too. `hasattr` is better here.
```solution
class Mail:
    def run(self):
        return "mail sent"

def run_all(jobs):
    return [job.run() if hasattr(job, "run") else "skipped" for job in jobs]

print(run_all([Mail(), 5]))
```

```tests
# Any object with a run method
class _Backup:
    def run(self):
        return "copied"
assert run_all([Mail(), _Backup()]) == ["mail sent", "copied"], f"I got {run_all([Mail(), _Backup()])}."
# A job without one
assert run_all([5, Mail()]) == ["skipped", "mail sent"], f"With a number in the list, I got {run_all([5, Mail()])}."
# Mistakes inside a job aren't hidden
class _Broken:
    def run(self):
        return self.nothing
try:
    run_all([_Broken()])
except AttributeError:
    pass
else:
    assert False, "A mistake inside run() should still give an error."
```
```wrong
class Mail:
    def run(self):
        return "mail sent"

def run_all(jobs):
    texts = []
    for job in jobs:
        try:
            texts.append(job.run())
        except AttributeError:
            texts.append("skipped")
    return texts
```
:::

::: exercise abstract-animal "An abstract instrument"
Make an abstract class `Instrument` with an abstract method `sound()` and an ordinary method `play(times)`, which returns the sound that many times, with spaces in between. Then make `Drum`, with the sound `"boom"`.

```starter
from abc import ABC, abstractmethod

class Instrument:
    pass

class Drum:
    pass
```
hint: `class Instrument(ABC):`, and `@abstractmethod` above `sound`.
hint: `" ".join([self.sound()] * times)`
```solution
from abc import ABC, abstractmethod

class Instrument(ABC):
    @abstractmethod
    def sound(self):
        """The sound of one beat or note."""

    def play(self, times):
        return " ".join([self.sound()] * times)

class Drum(Instrument):
    def sound(self):
        return "boom"

print(Drum().play(3))
```

```tests
# The drum plays
assert Drum().play(3) == "boom boom boom", f"I got {Drum().play(3)!r}."
# You can't make an Instrument itself
try:
    Instrument()
except TypeError:
    pass
else:
    assert False, "Instrument() should be refused, because sound is abstract."
# Another instrument only needs a sound
class _Bell(Instrument):
    def sound(self):
        return "ding"
assert _Bell().play(2) == "ding ding", "play should use self.sound()."
```
```wrong
from abc import ABC, abstractmethod

class Instrument:
    def sound(self):
        raise NotImplementedError

    def play(self, times):
        return " ".join([self.sound()] * times)

class Drum(Instrument):
    def sound(self):
        return "boom"
```
:::

::: exercise payment "Two ways to pay"
Write a protocol `Payment` with one method, `fee(amount: float) -> float`. Then write `Card` (2 percent) and `Cash` (no fee, so 0). Neither of them inherits from `Payment`. Finally, write `checkout(amount, payment)`, which returns the amount plus the fee, rounded to 2 decimals.

```starter
from typing import Protocol

class Payment(Protocol):
    pass

def checkout(amount: float, payment: Payment) -> float:
    return amount
```
hint: In the protocol: `def fee(self, amount: float) -> float: ...`
hint: `checkout` doesn't ask which one it is. It calls `payment.fee(amount)`.
```solution
from typing import Protocol

class Payment(Protocol):
    def fee(self, amount: float) -> float: ...

class Card:
    def fee(self, amount: float) -> float:
        return amount * 0.02

class Cash:
    def fee(self, amount: float) -> float:
        return 0

def checkout(amount: float, payment: Payment) -> float:
    return round(amount + payment.fee(amount), 2)

print(checkout(50, Card()), checkout(50, Cash()))
```

```tests
# Card and cash
assert checkout(50, Card()) == 51, f"With a card, 50 becomes {checkout(50, Card())}."
assert checkout(50, Cash()) == 50, f"With cash, 50 becomes {checkout(50, Cash())}."
# A third way works too
class _Voucher:
    def fee(self, amount):
        return -10
assert checkout(50, _Voucher()) == 40, "checkout should work with anything that has a fee method."
# The protocol describes fee, and the classes don't inherit from it
assert "fee" in vars(Payment), "Write the method fee in the protocol."
assert Payment not in Card.__mro__ and Payment not in Cash.__mro__, "Card and Cash don't need to inherit from Payment."
```
```wrong
from typing import Protocol

class Payment(Protocol):
    def fee(self, amount: float) -> float: ...

class Card:
    def fee(self, amount: float) -> float:
        return amount * 0.02

class Cash:
    def fee(self, amount: float) -> float:
        return 0

def checkout(amount: float, payment: Payment) -> float:
    return round(amount * 1.02, 2) if isinstance(payment, Card) else amount
```
:::

## Quiz

```quiz
? What does this print?
| class Robot:
|     def speak(self):
|         return "beep"
|
| class Dog:
|     def speak(self):
|         return "woof"
|
| for thing in [Robot(), Dog()]:
|     print(thing.speak())
+ `beep` and then `woof` :: Both have a `speak`, and that's all the loop needs.
- An error, because they aren't related :: They don't have to be.
- `beep` and then `beep` :: Each object uses its own method.

? When do you find out that a method of an abstract class is missing?
- When the method is called :: That's duck typing.
+ When you make an object of the subclass :: Python refuses it with a `TypeError`.
- Never :: Python checks this one for you.

? What's the difference between a protocol and an abstract base class?
+ A class doesn't have to inherit from a protocol :: It fits as soon as it has the right methods.
- A protocol is faster :: That's not what it's about.
- Protocols can only have one method :: They can have more. Small is just better.
```
