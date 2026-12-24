---
id: 4.9
title: Packages
summary: Put modules that belong together in a folder, and import them with dots.
before: writing your own modules (lesson 4.8)
related: 4.8, 4.10, 4.11
source: GE093 | Python documentation | Python Software Foundation | tutorial, section 6.4, Packages | https://docs.python.org/3/tutorial/modules.html#packages
source: GE042 | The Hitchhiker's Guide to Python | Kenneth Reitz and others | Structuring Your Project, Packages | https://docs.python-guide.org/writing/structure/
---

## What it is and when to use it

With five modules, one folder is fine. With thirty, you want to group them. A **package** is a folder with modules in it. You import them with a dot: `shop.prices` is the file `prices.py` in the folder `shop`.

You'd use one when a project grows, and when you want others to install your code ([[4.11|lesson 4.11]]). The libraries you'll meet later, such as pandas and Django, are packages too.

The word is used in two ways. Here, a package is a folder of modules. In the next lesson, a package is something you install from the internet. Most of those contain a folder like this.

## The syntax

A package on disk:

```still "The folder shop"
main.py
shop/
    __init__.py
    prices.py
    stock.py
```

```syntax
import shop.prices
from shop import prices
from shop.prices import with_tax
---
import shop.prices :: Gives you `shop`. You write `shop.prices.with_tax(10)`.
from shop import prices :: Gives you the module. You write `prices.with_tax(10)`.
from shop.prices import with_tax :: Gives you the function. You write `with_tax(10)`.
```

### `__init__.py`

This file marks the folder as a package. Python accepts a folder without it too, but some tools then overlook it, so always make one. Python runs it the first time you import something from the package. It's often empty. You can also use it to offer the most useful functions at the front door, so that people don't need to know in which file they are.

### Inside the package

A module can import its neighbours with a dot for "this folder":

```syntax
from .prices import with_tax
from . import stock
---
from .prices :: The module `prices` in the same package. This is a **relative import**.
from . import stock :: The module `stock` itself.
```

`from shop.prices import with_tax` works there too. That's an **absolute import**. It's a bit longer, and very clear. Both are fine.

## Examples

This package is in the folder of every code box on this page:

```given shop/__init__.py "The front door"
"""Everything for a small shop."""

from .prices import with_tax
```

```given shop/prices.py "One module"
"""Prices and tax."""

TAX = 0.2

def with_tax(price):
    return round(price * (1 + TAX), 2)
```

```given shop/stock.py "Another one, which uses the first"
"""What's on the shelves."""

from .prices import with_tax

SHELF = {"tea": (2.5, 12), "cake": (15.0, 3)}

def label(name):
    price, amount = SHELF[name]
    return f"{name}: {with_tax(price)} ({amount} left)"
```

### Import from a package

```python "Three ways to the same function"
import shop.prices
from shop import prices
from shop.prices import with_tax

print(shop.prices.with_tax(10))
print(prices.with_tax(10))
print(with_tax(10))
```
```output
12.0
12.0
12.0
```

### Through the front door

```python "Short for the user"
import shop

print(shop.__doc__)
print(shop.with_tax(10))
```
```output
Everything for a small shop.
12.0
```

This works because `__init__.py` imports `with_tax`. If you move that function to another file later, you only have to change `__init__.py`, and not the programs that use it.

### Modules that use each other

```python "stock uses prices"
from shop import stock

for name in stock.SHELF:
    print(stock.label(name))
print(stock.__name__)
```
```output
tea: 3.0 (12 left)
cake: 18.0 (3 left)
shop.stock
```

The full name of the module is `shop.stock`.

### A realistic one: a package with a program in it

A file called `__main__.py` makes it possible to start a package:

```given report/__init__.py "Empty, and that's fine"
```

```given report/numbers.py "The part that calculates"
def summary(values):
    return f"{len(values)} values, average {sum(values) / len(values):.1f}"
```

```given report/__main__.py "What runs when you start the package"
from .numbers import summary

print(summary([4, 8, 9]))
```

```terminal "Start a package"
$ python -m report
3 values, average 7.0
```

`-m` means: find this module or package and run it. You'll use it a lot for tools, such as `python -m pip` in the next lesson.

In a code box, you can use the same function by importing it:

```python "The function on its own"
from report.numbers import summary

print(summary([1, 2]))
```
```output
2 values, average 1.5
```

> **Try this:** call `stock.label("milk")`. Which error do you get, and in which file does the last line of the traceback say it happened?

## Common mistakes

### Importing the package isn't importing the modules

```python wrong "Where's stock?"
import shop

print(shop.stock.label("tea"))
```
```output
Traceback (most recent call last):
  File "main.py", line 3, in <module>
    print(shop.stock.label("tea"))
          ^^^^^^^^^^
AttributeError: module 'shop' has no attribute 'stock'
```

`import shop` only runs `__init__.py`, and that one doesn't import `stock`. Ask for the module:

```python fixed "Ask for the module"
from shop import stock

print(stock.label("tea"))
```
```output
tea: 3.0 (12 left)
```

### Starting a file inside the package

```terminal "The dot leads nowhere"
$ python shop/stock.py
Traceback (most recent call last):
  File "shop/stock.py", line 3, in <module>
    from .prices import with_tax
ImportError: attempted relative import with no known parent package
```

If you start the file directly, Python doesn't know that it belongs to `shop`. Start it as part of the package, from the folder above it:

```terminal "Start it as a module"
$ python -m shop.stock
```

It prints nothing, because the file only makes things. But there's no error either.

### Two modules that need each other

```given ring/__init__.py "An empty file"
```

```given ring/a.py "a needs b"
from .b import two

one = 1
```

```given ring/b.py "And b needs a"
from .a import one

two = one + 1
```

```python wrong "Round and round"
from ring import a
```
```output
Traceback (most recent call last):
  File "main.py", line 1, in <module>
    from ring import a
  File "ring/a.py", line 1, in <module>
    from .b import two
  File "ring/b.py", line 1, in <module>
    from .a import one
ImportError: cannot import name 'one' from partially initialized module 'ring.a' (most likely due to a circular import) (ring/a.py)
```

Python starts with `a`, which needs `b`, which needs `one` from `a`. But `a` hasn't got that far yet. This is a **circular import**. The cure is usually to move what both need to a third module, so that the arrows go one way:

```still "Three modules without a circle"
# base.py
one = 1

# a.py
from .base import one
from .b import two

# b.py
from .base import one
two = one + 1
```

## Exercises

::: exercise import-right "Get the right names"
Fix the imports, so that the program prints the label of the tea and the price of a cake of 15.0 with tax. Don't change the last two lines.

```starter
import shop

print(stock.label("tea"))
print(with_tax(15.0))
```
hint: The program uses two names: `stock`, which is a module, and `with_tax`, which is a function.
hint: `from shop import stock`
```solution
from shop import stock
from shop.prices import with_tax

print(stock.label("tea"))
print(with_tax(15.0))
```
`from shop import stock, with_tax` works as well, because `with_tax` is in `__init__.py`.

```tests
# Both lines are printed
assert _output == "tea: 3.0 (12 left)\n18.0\n", f"It printed {_output!r}."
# The last two lines are the same
assert _source.rstrip().endswith('print(stock.label("tea"))\nprint(with_tax(15.0))'), "Leave the last two lines as they were."
```
```wrong
print("tea: 3.0 (12 left)")
print("18.0")
```
:::

::: exercise make-package "Make a package"
Let your program make a package `words`, with a module `count.py` in it. That module has a function `longest(text)`, which returns the longest word. Offer it at the front door too, so that `words.longest(...)` works.

```starter
from pathlib import Path

folder = Path("words")
folder.mkdir()
(folder / "count.py").write_text('''
def longest(text):
    return text
''', encoding="utf-8")

import words
print(words.longest("a very long sentence"))
```
hint: Make a second file, `folder / "__init__.py"`, with an import in it.
hint: In that file: `from .count import longest`
hint: `max(text.split(), key=len)` is the longest word.
```solution
from pathlib import Path

folder = Path("words")
folder.mkdir()
(folder / "count.py").write_text('''
def longest(text):
    return max(text.split(), key=len)
''', encoding="utf-8")
(folder / "__init__.py").write_text("from .count import longest\n", encoding="utf-8")

import words
print(words.longest("a very long sentence"))
```

```tests
# The front door works
assert words.longest("a very long sentence") == "sentence", f"I got {words.longest('a very long sentence')!r}."
# The function lives in words/count.py
from words import count as _count
assert _count.longest("one three") == "three", "words.count should have the function."
# The package has a front door of its own
assert Path("words/__init__.py").exists(), "Make the file words/__init__.py."
```
```wrong
from pathlib import Path

Path("words.py").write_text('''
def longest(text):
    return max(text.split(), key=len)
''', encoding="utf-8")

import words
```
:::

::: exercise break-circle "Break the circle"
These two modules import each other, so neither of them works. Put `RATE` in a third module, `rates.py`, and let both import it from there. At the end, `total` should be 12.0.

```starter
from pathlib import Path

Path("cart.py").write_text('''
from taxes import add_tax
RATE = 0.2
total = add_tax(10)
''', encoding="utf-8")

Path("taxes.py").write_text('''
from cart import RATE

def add_tax(price):
    return price * (1 + RATE)
''', encoding="utf-8")

from cart import total
print(total)
```
hint: Write a third file with only `RATE = 0.2` in it.
hint: `taxes.py` then starts with `from rates import RATE`, and `cart.py` doesn't need `RATE` at all.
```solution
from pathlib import Path

Path("rates.py").write_text("RATE = 0.2\n", encoding="utf-8")

Path("cart.py").write_text('''
from taxes import add_tax
total = add_tax(10)
''', encoding="utf-8")

Path("taxes.py").write_text('''
from rates import RATE

def add_tax(price):
    return price * (1 + RATE)
''', encoding="utf-8")

from cart import total
print(total)
```

```tests
# The total is 12.0
assert total == 12.0, f"I got {total}."
# RATE comes from rates.py
import rates as _rates
assert _rates.RATE == 0.2, "rates.py should have RATE = 0.2."
# taxes.py doesn't need cart.py any more
assert "cart" not in Path("taxes.py").read_text(encoding="utf-8"), "taxes.py should import from rates, not from cart."
```
```wrong
from pathlib import Path

total = 12.0
```
:::

## Quiz

```quiz
? What does `from shop.prices import with_tax` do?
- It imports the function `prices` :: `prices` is the module.
+ It gets the function `with_tax` from `prices.py` in the folder `shop` :: Read it from left to right: folder, file, name.
- It imports the whole package :: You only get one name.

? What is `__init__.py` for?
- It must hold all the functions :: It's often empty.
+ Python runs it when the package is first imported :: That's why you can offer names there.
- It's started by `python -m shop` :: That's `__main__.py`.

? What does the dot mean in `from .prices import TAX`?
- The file is hidden :: The dot isn't part of the name.
+ The same package as this file :: A relative import.
- Any folder :: It's exactly one: the folder of this file.
```
