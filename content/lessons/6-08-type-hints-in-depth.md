---
id: 6.8
title: Type hints in depth
summary: Say more precisely what goes in and out, and let a type checker find the mistakes.
before: type hints (lesson 5.9), data classes and interfaces (lessons 5.10 and 5.13)
related: 5.9, 5.10, 5.13, 7.12, 10.8
source: GE093 | Python documentation | Python Software Foundation | library, typing | https://docs.python.org/3/library/typing.html
source: FA002 | FastAPI documentation | Sebastián Ramírez | Python Types Intro | https://fastapi.tiangolo.com/python-types/
source: GE088 | Programming with Python | Thomas Weise | the parts on type hints and Mypy | https://thomasweise.github.io/programmingWithPython/programmingWithPython.pdf
---

## What it is and when to use it

In [[5.9|lesson 5.9]] you wrote `list[int]` and `str | None`. That covers most functions. This lesson is for the rest: dictionaries with fixed keys, functions as arguments, a value that can only be "small" or "large", and functions that work for any type.

You need this when you use a type checker. The more precisely you say what you mean, the more mistakes it can find. If you don't use one, the simple hints are enough.

## The syntax

### More precise types

| Hint | Means |
|---|---|
| `Literal["S", "M"]` | exactly one of these values |
| `Callable[[int, str], bool]` | a function that takes an int and a str, and returns a bool |
| `Iterable[str]` | anything you can loop over |
| `Sequence[str]` | with positions and a length: a list or a tuple |
| `Mapping[str, int]` | a dictionary that you only read |
| `Iterator[int]` | what a generator function returns |
| `Self` | the class itself, for a method that returns `self` |
| `Final` | a name that never gets another value |

`Literal`, `Self` and `Final` come from `typing`. The others come from `collections.abc`.

### A name for a type

```syntax
type Prices = dict[str, float]

def cheapest(prices: Prices) -> str:
    return min(prices, key=prices.get)
---
type Prices = dict[str, float] :: A short name for a long type. (Python 3.12 and later.)
prices: Prices :: From then on, you use it like any other type.
```

### A dictionary with fixed keys

```syntax
from typing import NotRequired, TypedDict

class Movie(TypedDict):
    title: str
    year: int
    rating: NotRequired[float]
---
class Movie(TypedDict): :: Describes a dictionary. It doesn't make a new kind of object.
year: int :: The key `"year"` must be there, with an int.
NotRequired[float] :: This key may be missing.
```

It's useful for JSON that comes from outside. For data of your own, a data class is nicer.

### Any type, but the same one

```syntax
def first[T](items: list[T]) -> T:
    return items[0]

class Box[T]:
    def __init__(self, thing: T):
        self.thing = thing
---
[T] :: A **type variable**: some type, we don't say which. By habit it's one capital letter.
items: list[T]) -> T :: But it does say: whatever is in the list, that's what you get back.
class Box[T]: :: A class can have one too. Then `Box[int]` is a box with an int in it.
```

In code for Python 3.11 or older, you'll see `T = TypeVar("T")` instead.

## Examples

### Functions as arguments

```python "What kind of function?"
from collections.abc import Callable, Iterable

def keep(items: Iterable[str], test: Callable[[str], bool]) -> list[str]:
    return [item for item in items if test(item)]

print(keep(["tea", "coffee", "cola"], lambda word: word.startswith("co")))
print(keep({"a1", "b"}, str.isalpha))
```
```output
['coffee', 'cola']
['b']
```

`Iterable` is friendlier than `list`: a set, a generator or an open file will do too.

### The same type in and out

```python "A generic class"
class Stack[T]:
    def __init__(self) -> None:
        self._items: list[T] = []

    def push(self, item: T) -> None:
        self._items.append(item)

    def pop(self) -> T:
        return self._items.pop()

numbers = Stack[int]()
numbers.push(3)
numbers.push(4)
print(numbers.pop() + 1)
```
```output
5
```

A type checker now knows that `numbers.pop()` is an `int`, so `+ 1` is fine. And it complains about `numbers.push("three")`.

### Only these values

```python "Literal and TypedDict"
from typing import Literal, TypedDict, get_args

type Size = Literal["S", "M", "L"]

class Order(TypedDict):
    product: str
    size: Size

def label(order: Order) -> str:
    return f"{order['product']} ({order['size']})"

print(label({"product": "shirt", "size": "M"}))
print(get_args(Size.__value__))
```
```output
shirt (M)
('S', 'M', 'L')
```

While the program runs, an `Order` is an ordinary dictionary. All the checking is done beforehand.

### A realistic one: let the checker find it

```given orders.py "The file orders.py, with three mistakes"
from collections.abc import Callable
from typing import Literal

type Status = Literal["new", "paid", "sent"]


class Order:
    def __init__(self, number: int, status: Status = "new") -> None:
        self.number = number
        self.status = status


def find(orders: list[Order], number: int) -> Order | None:
    for order in orders:
        if order.number == number:
            return order
    return None


def update(order: Order, change: Callable[[Order], None]) -> None:
    change(order)


orders = [Order(1), Order(2, "payed")]
print(find(orders, 2).status)
update(orders[0], lambda order: order.number + 1)
update("1", print)
```

```terminal web "What does mypy say?"
$ python -m venv .venv
$ .venv\Scripts\activate
$ python -m pip install mypy
...
$ python -m mypy --strict orders.py
orders.py:24: error: Argument 2 to "Order" has incompatible type "Literal['payed']"; expected "Literal['new', 'paid', 'sent']"  [arg-type]
...
```

It found the spelling mistake `payed`, before anyone ran the program. Can you find the other places that it complains about? Line 25 uses `.status` on something that may be `None`. Line 27 passes a text where an order belongs.

Pyright is another good checker. It's built into the Python extension for VS Code, under the name Pylance, and shows the mistakes while you type. You switch it on with the setting **Type Checking Mode**.

> **Try this:** run mypy without `--strict` on an old program of yours. With `--strict`, it also wants a hint on every function.

## Common mistakes

### `any` instead of `Any`

```python wrong "A function, not a type"
def show(value: any) -> None:
    print(value)

show(3)
```
```output
3
```

It runs, because Python doesn't check. But `any` is the function that looks for something true in a list. The type is `Any`, with a capital, from `typing`.

### `list` where you mean "a list or a tuple"

A function with `items: list[str]` promises to accept lists only. The checker refuses a tuple, though your code could handle it. Ask for what you really need: `Iterable[str]` if you only loop, `Sequence[str]` if you also use positions.

### Hushing the checker

```still wrong "Problem gone?"
price = get_price(name)  # type: ignore
```

This comment makes the checker skip the line. Sometimes that's needed, for a library without hints. But usually the checker has a point. If you do use it, say why, and for which error: `# type: ignore[arg-type]`.

### Believing the hints

```python wrong "A hint isn't a check"
from typing import TypedDict
import json

class Movie(TypedDict):
    title: str
    year: int

movie: Movie = json.loads('{"title": "Up", "year": "2009"}')
print(movie["year"] + 1)
```
```output
Traceback (most recent call last):
  File "main.py", line 9, in <module>
    print(movie["year"] + 1)
          ~~~~~~~~~~~~~~^~~
TypeError: can only concatenate str (not "int") to str
```

You *said* that the year is an int. But what comes from outside can be anything. Check it yourself, or use a library that does so with your hints, such as Pydantic ([[10.8|lesson 10.8]]).

## Exercises

::: exercise callable-hint "A hint for a function"
Write the hints for `apply_all`. It takes a list of functions that each turn a text into a text, and a text. It returns a text.

```starter
def apply_all(steps, text):
    for step in steps:
        text = step(text)
    return text

print(apply_all([str.strip, str.upper], "  tea "))
```
hint: A function from text to text is `Callable[[str], str]`, from `collections.abc`.
hint: A list of those: `list[Callable[[str], str]]`.
```solution
from collections.abc import Callable

def apply_all(steps: list[Callable[[str], str]], text: str) -> str:
    for step in steps:
        text = step(text)
    return text

print(apply_all([str.strip, str.upper], "  tea "))
```

```tests
# It still works
assert apply_all([str.strip, str.upper], "  tea ") == "TEA"
# The hint for the functions
from collections.abc import Callable as _Callable
import inspect as _i
_h = _i.get_annotations(apply_all)
assert _h.get("steps") == list[_Callable[[str], str]], f"The hint of steps is {_h.get('steps')}."
# The other hints
assert _h.get("text") is str and _h.get("return") is str, f"The other hints are {_h.get('text')} and {_h.get('return')}."
```
```wrong
from collections.abc import Callable

def apply_all(steps: list[Callable], text: str) -> str:
    for step in steps:
        text = step(text)
    return text
```
:::

::: exercise generic-pair "Any type, twice"
Write a generic function `swap[A, B](pair)`. It takes a tuple of two things and returns them the other way around. The hints must say that the types change places.

```starter
def swap(pair):
    return pair

print(swap((1, "one")))
```
hint: `def swap[A, B](pair: tuple[A, B]) -> ...`
```solution
def swap[A, B](pair: tuple[A, B]) -> tuple[B, A]:
    first, second = pair
    return second, first

print(swap((1, "one")))
```

```tests
# It swaps
assert swap((1, "one")) == ("one", 1), f"I got {swap((1, 'one'))}."
# It's generic, with two type variables
assert len(getattr(swap, "__type_params__", ())) == 2, "Write def swap[A, B](...)."
# The types change places
_a, _b = swap.__type_params__
import inspect as _i
_h = _i.get_annotations(swap)
assert _h.get("pair") == tuple[_a, _b] and _h.get("return") == tuple[_b, _a], f"The hints are {_h}."
```
```wrong
def swap[A, B](pair: tuple[A, B]) -> tuple[A, B]:
    first, second = pair
    return second, first
```
:::

::: exercise typed-config "Check it for real"
`Config` describes a dictionary. Write `check(data)`, which compares a dictionary with it while the program runs. Return a list of texts: `"missing: name"` for a key that isn't there, and `"wrong type: port"` for a value of another type. Work from the hints, so that it still works when `Config` gets another key.

```starter
from typing import TypedDict, get_type_hints

class Config(TypedDict):
    name: str
    port: int
    debug: bool

def check(data):
    return []

print(get_type_hints(Config))
```
hint: `get_type_hints(Config)` gives a dictionary with the keys and their types. Loop over its `items()`.
hint: `type(data[key]) is not kind` says that the type is wrong. (`isinstance(True, int)` is true, so that's not good enough here.)
```solution
from typing import TypedDict, get_type_hints

class Config(TypedDict):
    name: str
    port: int
    debug: bool

def check(data):
    problems = []
    for key, kind in get_type_hints(Config).items():
        if key not in data:
            problems.append(f"missing: {key}")
        elif type(data[key]) is not kind:
            problems.append(f"wrong type: {key}")
    return problems

print(check({"name": "shop", "port": "80"}))
```
This is, in a few lines, what libraries such as Pydantic do.

```tests
# A good one
assert check({"name": "shop", "port": 80, "debug": False}) == []
# Something missing, and something wrong
_got = check({"name": "shop", "port": "80"})
assert _got == ["wrong type: port", "missing: debug"], f"I got {_got}."
# True isn't a port
assert check({"name": "a", "port": True, "debug": True}) == ["wrong type: port"], f"With port=True I got {check({'name': 'a', 'port': True, 'debug': True})}."
# Another key in Config
Config.__annotations__["host"] = str
try:
    assert "missing: host" in check({"name": "a", "port": 1, "debug": True}), "Read the keys from get_type_hints(Config)."
finally:
    del Config.__annotations__["host"]
```
```wrong
from typing import TypedDict, get_type_hints

class Config(TypedDict):
    name: str
    port: int
    debug: bool

def check(data):
    problems = []
    for key, kind in get_type_hints(Config).items():
        if key not in data:
            problems.append(f"missing: {key}")
        elif not isinstance(data[key], kind):
            problems.append(f"wrong type: {key}")
    return problems
```
:::

## Quiz

```quiz
? A function only loops over its argument. Which hint is the friendliest?
- `list[str]` :: Then a tuple or a generator isn't welcome.
+ `Iterable[str]` :: It asks for no more than it needs.
- `Any` :: Then the checker can't help any more.

? What does `def last[T](items: list[T]) -> T` say?
- It only works for a class called `T` :: `T` is only a name for "some type".
+ You get back the same type that's in the list :: From a `list[int]` you get an `int`.
- It returns a list :: It returns one item.

? A value has the hint `Literal["on", "off"]`. What happens if you pass `"maybe"` while the program runs?
+ Nothing, Python doesn't check it :: Only a type checker complains, before you run it.
- A `TypeError` :: Python ignores the hints.
- It becomes `"off"` :: Nothing is changed.
```
