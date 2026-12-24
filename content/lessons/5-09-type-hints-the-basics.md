---
id: 5.9
title: Type hints, the basics
summary: Write down which types a function expects. For people and for tools, not for Python itself.
before: functions, collections and classes
related: 2.8, 5.10, 5.13, 6.8, 7.12
source: GE013 | Beyond the Basic Stuff with Python | Al Sweigart | chapter 11, Comments, Docstrings, and Type Hints | https://inventwithpython.com/beyond/chapter11.html
source: FA002 | FastAPI documentation | Sebastián Ramírez | Python Types Intro | https://fastapi.tiangolo.com/python-types/
source: GE093 | Python documentation | Python Software Foundation | library, typing | https://docs.python.org/3/library/typing.html
---

## What it is and when to use it

`def send(message, to, retry):`. What is `to`? A name, an address, a list of people? A **type hint** says so in the code: `to: list[str]`.

Python itself ignores the hints. They're there for others:

- **People** read them, and know what to pass without reading the whole function.
- **Your editor** uses them. It can show the methods of a value while you type, and underline mistakes.
- **Type checkers** such as mypy and Pyright read the whole program and find places that don't fit, before you run it.
- **Some libraries** use them. A data class ([[5.10|the next lesson]]) and FastAPI (module 10) build things out of your hints.

Hints are optional. For a small script, you don't need them. In a larger program, or one you make with others, put them at least on every function.

## The syntax

```syntax
def repeat(text: str, times: int = 2) -> str:
    return text * times

names: list[str] = []
---
text: str :: The name, a colon, and the type.
times: int = 2 :: With a default value after it. Here you do put spaces around the `=`.
-> str :: What the function returns.
names: list[str] = [] :: A variable can have a hint too. You only need it when the value doesn't say it, as with an empty list.
```

### How do you write this type?

| Hint | Means |
|---|---|
| `int`, `float`, `str`, `bool` | the simple types |
| `list[int]` | a list with whole numbers |
| `dict[str, float]` | a dictionary: keys are text, values are numbers |
| `set[str]` | a set of texts |
| `tuple[int, str]` | a tuple with exactly these two |
| `tuple[int, ...]` | a tuple with any number of ints |
| `int \| str` | one of these |
| `str \| None` | a text, or nothing |
| `-> None` | the function returns nothing useful |
| `Account` | an object of your own class |
| `Any` | anything (`from typing import Any`) |

You may see `List[int]` and `Optional[str]` in older code. Those are the old forms of `list[int]` and `str | None`.

For what comes *in*, you can often ask for less. `Iterable[str]` (from `collections.abc`) means: anything you can loop over. Then a list, a set and a tuple are all fine.

## Examples

### Hints on functions

```python "It says what goes in and what comes out"
def total(prices: list[float], discount: float = 0.0) -> float:
    """Add up the prices, minus the discount (0.1 is 10 percent)."""
    return round(sum(prices) * (1 - discount), 2)

print(total([2.5, 4.0]))
print(total([2.5, 4.0], discount=0.1))
```
```output
6.5
5.85
```

### Python doesn't check them

```python "Wrong, but it runs"
def double(number: int) -> int:
    return number * 2

print(double(4))
print(double("ha"))
```
```output
8
haha
```

`"ha"` isn't an `int`, and Python doesn't mind. So a type hint doesn't protect you from wrong input. For that, you need a check, as in [[4.2|lesson 4.2]].

### Nothing is also an answer

```python "A name, or None"
def find_phone(book: dict[str, str], name: str) -> str | None:
    return book.get(name)

book = {"Ana": "555-1234"}
for name in ["Ana", "Bo"]:
    phone = find_phone(book, name)
    if phone is None:
        print(name, "isn't in the book")
    else:
        print(name, phone.replace("-", " "))
```
```output
Ana 555 1234
Bo isn't in the book
```

`-> str | None` warns you: this can be `None`. If you forget the check, a type checker complains. That's where hints earn their keep.

### A realistic one: a checker at work

Here's a small program with a mistake in it:

```given shop.py "The file shop.py"
def average(numbers: list[float]) -> float | None:
    if not numbers:
        return None
    return sum(numbers) / len(numbers)


def report(name: str, sales: list[float]) -> str:
    return name + ": " + average(sales)


print(report("Ana", [3.0, 5.0]))
```

You can run a type checker over it. This one is called mypy. Install it once, in your environment:

```terminal web "Ask mypy"
$ python -m venv .venv
$ .venv\Scripts\activate
$ python -m pip install mypy
...
$ python -m mypy shop.py
shop.py:8: error: Unsupported operand types for + ("str" and "float")  [operator]
shop.py:8: error: Unsupported operand types for + ("str" and "None")  [operator]
shop.py:8: note: Right operand is of type "float | None"
Found 2 errors in 1 file (checked 1 source file)
```

It didn't run the program. It only read it, and found two problems on line 8: you can't add a text and a number, and the average might be `None`. [[6.8|Lesson 6.8]] goes further into this.

> **Try this:** write hints for three functions you made in earlier lessons.

## Common mistakes

### A value where a type belongs

```python wrong "A default isn't a type"
def greet(name: "Ana") -> str:
    return "Hello, " + name

print(greet("Bo"))
```
```output
Hello, Bo
```

It runs, because Python ignores it. But `"Ana"` isn't a type. If you want a default, write `name: str = "Ana"`.

### `None` that isn't mentioned

```python wrong "It can be None"
def first(items: list[str]) -> str:
    if items:
        return items[0]

print(first([]).upper())
```
```output
Traceback (most recent call last):
  File "main.py", line 5, in <module>
    print(first([]).upper())
          ^^^^^^^^^^^^^^^
AttributeError: 'NoneType' object has no attribute 'upper'
```

The hint promises a `str`, but for an empty list the function returns `None`. Write `-> str | None`, or raise an error for an empty list.

### Hints that say too much

`x: int = 5` tells nobody anything new. The 5 already says so. Put hints on functions and on empty collections, and leave the rest.

## Exercises

::: exercise add-hints "Write the hints"
Add type hints to `shout`. It takes a text and a whole number, and returns a text. Don't change what it does.

```starter
def shout(text, times=1):
    return (text.upper() + "!") * times

print(shout("hey", 2))
```
hint: `text: str`, `times: int = 1` and `-> str`.
```solution
def shout(text: str, times: int = 1) -> str:
    return (text.upper() + "!") * times

print(shout("hey", 2))
```

```tests
# The function still works
assert shout("hey", 2) == "HEY!HEY!" and shout("a") == "A!"
# The hints are right
import inspect as _i
_h = {_n: str(getattr(_t, "__name__", _t)) for _n, _t in _i.get_annotations(shout).items()}
assert _h == {"text": "str", "times": "int", "return": "str"}, f"The hints are {_h}."
```
```wrong
def shout(text: str, times: str = 1) -> str:
    return (text.upper() + "!") * times
```
:::

::: exercise hint-collections "Lists and dictionaries"
`count_words` takes a list of texts, and returns a dictionary with each word and how often it occurs. Add the hints. Say what's *in* the list and the dictionary too.

```starter
def count_words(words):
    counts = {}
    for word in words:
        counts[word] = counts.get(word, 0) + 1
    return counts

print(count_words(["a", "b", "a"]))
```
hint: A list of texts is `list[str]`.
hint: A dictionary has two types: `dict[str, int]`.
```solution
def count_words(words: list[str]) -> dict[str, int]:
    counts = {}
    for word in words:
        counts[word] = counts.get(word, 0) + 1
    return counts

print(count_words(["a", "b", "a"]))
```

```tests
# The function still works
assert count_words(["a", "b", "a"]) == {"a": 2, "b": 1}
# The hint for the argument
import inspect as _i
_h = _i.get_annotations(count_words)
assert _h.get("words") == list[str], f"The hint of words is {_h.get('words')}."
# The hint for the result
assert _h.get("return") == dict[str, int], f"The hint of the result is {_h.get('return')}."
```
```wrong
def count_words(words: list) -> dict:
    counts = {}
    for word in words:
        counts[word] = counts.get(word, 0) + 1
    return counts
```
:::

::: exercise maybe-none "Or nothing"
Write `longest(words)` with hints. It takes a list of texts and returns the longest one, or `None` if the list is empty. The hints must say that too.

```starter
def longest(words):
    return max(words, key=len)

print(longest(["tea", "coffee"]))
```
hint: First deal with the empty list.
hint: The result is `str | None`.
```solution
def longest(words: list[str]) -> str | None:
    if not words:
        return None
    return max(words, key=len)

print(longest(["tea", "coffee"]))
```

```tests
# The longest word, or None
assert longest(["tea", "coffee"]) == "coffee"
try:
    assert longest([]) is None
except ValueError:
    raise AssertionError("An empty list still gives an error.") from None
# The hints
import inspect as _i
_h = _i.get_annotations(longest)
assert _h.get("words") == list[str] and _h.get("return") == str | None, f"The hints are {_h}."
```
```wrong
def longest(words: list[str]) -> str:
    if not words:
        return None
    return max(words, key=len)
```
:::

## Quiz

```quiz
? What does this print?
| def add(a: int, b: int) -> int:
|     return a + b
|
| print(add("1", "2"))
- `3` :: The hints don't turn text into numbers.
+ `12` :: Python ignores the hints and joins the two texts.
- `TypeError` :: Python doesn't check hints.

? What does `-> str | None` mean?
- It returns two things :: That would be a tuple.
+ It returns a text, or `None` :: So check for `None` before you use it.
- It returns nothing :: That's `-> None`.

? Who does something with type hints?
- Python, when the function is called :: Python only stores them.
+ Editors, type checkers, and some libraries :: And the people who read your code.
- Nobody, they're comments :: They're more useful than that.
```
