---
title: Functions
summary: Define functions, pass arguments, return values, and see where names live.
related: 2.7, 2.8, 2.9, 2.10, 3.10, 3.11, syntax/control-flow
source: GE093 | Python documentation | Python Software Foundation | Function definitions | https://docs.python.org/3/reference/compound_stmts.html#function-definitions
source: GE093 | Python documentation | Python Software Foundation | tutorial, section 4.9, More on defining functions | https://docs.python.org/3/tutorial/controlflow.html#more-on-defining-functions
---

## Define and call

```syntax
def area(width, height=1):
    """Return the size of a rectangle."""
    return width * height

size = area(3, height=2)
---
def area :: Makes a function with this name.
width :: A parameter that every call must fill.
height=1 :: A parameter with a default, so a call can leave it out.
"""Return the size of a rectangle.""" :: The docstring, shown by `help(area)`.
return width * height :: Ends the function and hands this value back. Without `return`, the answer is `None`.
height=2 :: A keyword argument: given by name.
```

## All kinds of parameters

```syntax
def f(a, /, b, c=0, *args, d, e=5, **kwargs):
    ...
---
a, / :: Before `/`: only by position.
b :: By position or by name.
c=0 :: The same, but optional.
*args :: Catches all extra positional arguments, as a tuple.
d :: After `*args` or a bare `*`: only by name.
**kwargs :: Catches all extra named arguments, as a dictionary.
```

```python "Where everything ends up"
def show(a, *args, b=0, **kwargs):
    print(a, args, b, kwargs)

show(1)
show(1, 2, 3)
show(1, 2, b=3, c=4)
```
```output
1 () 0 {}
1 (2, 3) 0 {}
1 (2,) 3 {'c': 4}
```

## Unpack in a call

```python "A list and a dictionary as arguments"
def area(width, height):
    return width * height

sides = [3, 4]
named = {"height": 2, "width": 10}

print(area(*sides))
print(area(**named))
```
```output
12
20
```

| In a call | Means |
|---|---|
| `f(*items)` | every item becomes a positional argument |
| `f(**pairs)` | every key becomes a named argument |

## Return more than one value

```python "A tuple, taken apart"
def lowest_and_highest(numbers):
    return min(numbers), max(numbers)

low, high = lowest_and_highest([4, 9, 2])
print(low, high)
```
```output
2 9
```

## Functions without a name

```values "lambda"
double = lambda n: n * 2
words = ["pear", "fig", "banana"]
---
double(4) :: 8 :: before the colon the parameters, after it the answer
sorted(words, key=lambda w: len(w)) :: ['fig', 'pear', 'banana'] :: the usual place for one
sorted(words, key=len) :: ['fig', 'pear', 'banana'] :: if a function exists already, use that
```

## Where names live

Python looks for a name in this order: **local**, **enclosing** function, **global**, **built-in**.

| Word | Meaning |
|---|---|
| `global x` | in this function, `x` is the global one |
| `nonlocal x` | in this function, `x` belongs to the function around it |

An assignment makes a name local in the whole function, unless one of these two says otherwise.

## Type hints

```python "Notes for people and tools"
def area(width: float, height: float = 1.0) -> float:
    return width * height

print(area(3, 2))
print(area.__annotations__["return"])
```
```output
6
<class 'float'>
```

Python doesn't check the hints. Editors and type checkers do.

## Decorators

```python "A function that wraps another"
from functools import cache

@cache
def slow_square(n):
    print("working on", n)
    return n * n

print(slow_square(4))
print(slow_square(4))
```
```output
working on 4
16
16
```

`@cache` above a `def` means `slow_square = cache(slow_square)`.
