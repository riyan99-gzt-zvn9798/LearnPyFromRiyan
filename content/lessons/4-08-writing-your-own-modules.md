---
id: 4.8
title: Writing your own modules
summary: Split a program over several files, and use your functions in more than one program.
before: functions and importing modules (lesson 1.10)
related: 1.10, 2.11, 4.9, 4.11, 7.9
source: GE093 | Python documentation | Python Software Foundation | tutorial, chapter 6, Modules | https://docs.python.org/3/tutorial/modules.html
source: GE042 | The Hitchhiker's Guide to Python | Kenneth Reitz and others | Structuring Your Project, Modules | https://docs.python-guide.org/writing/structure/
---

## What it is and when to use it

A **module** is a file with Python code. That's all. Every `.py` file you've written is one. If it has functions in it, another program can import them, exactly as you do with `math` and `random`.

You'd make a module of your own when:

- a program gets so long that you're scrolling all the time
- you copied a function from one program to another. Copies start to differ. With a module, both use the same one
- you want to test your functions separately

## The syntax

The file `shapes.py` is next to `main.py`, in the same folder:

```syntax
import shapes
from shapes import area
import shapes as sh
from shapes import area as rectangle_area
---
import shapes :: Runs `shapes.py`, and gives you the module. No `.py` at the end. Use it as `shapes.area(2, 3)`.
from shapes import area :: Gives you one name out of it. Use it as `area(2, 3)`.
as sh :: Another, shorter name for the module.
as rectangle_area :: Another name for the function, if you already have an `area`.
```

`import shapes` is usually the best choice. In the rest of the program, you can see where `shapes.area` comes from.

There's also `from shapes import *`, which takes everything. Don't use it in a program: nobody can tell which names came in, and they can replace names of your own.

### Only when it's the main program

```syntax
if __name__ == "__main__":
    print(area(2, 3))
---
__name__ :: A variable that every module has. It holds the name of the module.
"__main__" :: That's the name of the file you started. For an imported file, it's something like `"shapes"`.
```

So this block runs when you start the file itself, and not when another file imports it. It's the place for a demonstration, or for the start of the program.

### Where does Python look?

When you write `import shapes`, Python looks in these places, in this order. The first `shapes` it finds, wins:

1. the modules you've already imported in this run, and the ones built into Python
2. the folder of the program you started
3. the standard library
4. the packages you've installed

The list of folders is in `sys.path`.

## Examples

These two files are in the folder of every code box on this page:

```given shapes.py "A module with two functions"
"""Sizes of simple shapes."""

PI = 3.14159

def area(width, height):
    """Area of a rectangle."""
    return width * height

def circle(radius):
    """Area of a circle."""
    return PI * radius ** 2

if __name__ == "__main__":
    print("A small test:", area(2, 3))
```

```given greet.py "A module that prints something"
print("greet.py is running")

def hello(name):
    return f"Hello, {name}"

if __name__ == "__main__":
    print("A test:", hello("test"))
```

### Use your own module

```python "As if it came with Python"
import shapes

print(shapes.area(4, 5))
print(round(shapes.circle(2), 2))
print(shapes.PI)
print(shapes.__doc__)
```
```output
20
12.57
3.14159
Sizes of simple shapes.
```

"A small test" isn't printed, because `shapes.py` wasn't the file that was started. Start it yourself, and it is:

```terminal "Start the module itself"
$ python shapes.py
A small test: 6
```

### Importing runs the file once

```python "The second time, it's already there"
import greet
import greet

print(greet.hello("Ana"))
print(greet.__name__, __name__)
```
```output
greet.py is running
Hello, Ana
greet __main__
```

Python runs all the code of a module at the first `import`. After that, it uses the same module again. So a module should only *make* things: functions, classes, constants. Anything it prints or asks at the top would bother everyone who imports it.

### See what's in a module

```python "Look inside"
import shapes

names = [name for name in dir(shapes) if not name.startswith("_")]
print(names)
print(shapes.area.__doc__)
```
```output
['PI', 'area', 'circle']
Area of a rectangle.
```

`help(shapes)` shows all the explanations together. That's what the text in triple quotes is for.

### A realistic one: split a program in two

First, the part that calculates. It knows nothing about files or the screen:

```given bill.py "The part that calculates"
"""Split a restaurant bill."""

def per_person(total, people, tip=0.1):
    if people < 1:
        raise ValueError(f"people must be 1 or more, not {people}")
    return round(total * (1 + tip) / people, 2)
```

Then the part that talks to the user:

```python "The part that talks"
import bill

def main():
    for total, people in [(84.0, 4), (50.0, 0)]:
        try:
            print(f"{people} people pay {bill.per_person(total, people)} each")
        except ValueError as problem:
            print("Can't do that:", problem)

if __name__ == "__main__":
    main()
```
```output
4 people pay 23.1 each
Can't do that: people must be 1 or more, not 0
```

Now you can use `per_person` in a website or an app too, without changing it. And you can test it without typing answers all the time.

> **Try this:** import only `per_person` from `bill`, and change the code so that it still works.

## Common mistakes

### A file with the name of a module you need

```given random.py "A file with an unlucky name"
number = 4
```

```python wrong "The wrong random"
import random

print(random.randint(1, 6))
```
```output
Traceback (most recent call last):
  File "main.py", line 3, in <module>
    print(random.randint(1, 6))
          ^^^^^^^^^^^^^^
AttributeError: module 'random' has no attribute 'randint'
```

Your own folder comes before the standard library. So `import random` finds *your* `random.py`. In a terminal, Python 3.14 adds a hint to this error: consider renaming your file. Do that, and choose something such as `dice.py`. The names `random`, `email`, `code`, `test` and `calendar` are often used by accident.

### The name of the file instead of the module

```python wrong "Without .py"
import shapes.py
```
```output
Traceback (most recent call last):
  File "main.py", line 1, in <module>
    import shapes.py
ModuleNotFoundError: No module named 'shapes.py'; 'shapes' is not a package
```

Write `import shapes`. A dot in an `import` means something else, as you'll see in [[4.9|the next lesson]].

### A function that isn't there without the module name

```python wrong "Where's area?"
import shapes

print(area(2, 3))
```
```output
Traceback (most recent call last):
  File "main.py", line 3, in <module>
    print(area(2, 3))
          ^^^^
NameError: name 'area' is not defined
```

`import shapes` gives you one name: `shapes`. Write `shapes.area(2, 3)`, or import `area` by itself.

### Changing the module while the prompt is open

At the `>>>` prompt, a second `import shapes` does nothing, even if you've changed the file. Close the prompt and start it again.

## Exercises

::: exercise use-the-module "Use the functions"
Use the module `shapes` to calculate how much paint you need for a wall of 4 by 2.5 metres with a round window in it, with a radius of 0.5 metres. Store the area without the window in `wall`, rounded to 2 decimals.

```starter
import shapes

wall = 0
print(wall)
```
hint: The area of the rectangle, minus the area of the circle.
hint: `round(..., 2)`
```solution
import shapes

wall = round(shapes.area(4, 2.5) - shapes.circle(0.5), 2)
print(wall)
```

```tests
# The wall is 9.21 square metres
assert wall == 9.21, f"I got {wall}."
# The functions of the module did the work
assert "shapes.area" in _source.replace("sh.area", "shapes.area") or "from shapes import" in _source, "Use the functions from shapes.py."
```
```wrong
import shapes

wall = round(shapes.area(4, 2.5), 2)
```
:::

::: exercise own-module "Make a module that behaves"
Your code is used in two ways here: started as a program, and imported by another file. Change it so that the test line is only printed when it's started. Nothing should be printed when it's imported.

```starter
def fahrenheit(celsius):
    return celsius * 9 / 5 + 32

print("Test:", fahrenheit(100))
```
hint: Which variable tells you whether this file was started or imported?
hint: `if __name__ == "__main__":`
```solution
def fahrenheit(celsius):
    return celsius * 9 / 5 + 32

if __name__ == "__main__":
    print("Test:", fahrenheit(100))
```

```tests
# Started as a program, it prints the test
assert _output.strip() == "Test: 212.0", f"It printed {_output.strip()!r}."
# Imported, it prints nothing
import contextlib as _c, io as _io, pathlib as _p
_p.Path("temperature.py").write_text(_source, encoding="utf-8")
_screen = _io.StringIO()
with _c.redirect_stdout(_screen):
    import temperature as _module
assert _screen.getvalue() == "", f"When it's imported, it prints {_screen.getvalue().strip()!r}."
assert _module.fahrenheit(0) == 32, "The function should still work after importing."
```
```wrong
def fahrenheit(celsius):
    return celsius * 9 / 5 + 32

def main():
    print("Test:", fahrenheit(100))

main()
```
:::

::: exercise write-module "Write the module yourself"
Let your program write the file `counter.py`, with one function in it: `count_vowels(text)`, which counts the letters a, e, i, o and u, also as capitals. Then import it and use it.

It's unusual for a program to write its own module, but in this box it's the only way to make a second file.

```starter
from pathlib import Path

Path("counter.py").write_text('''
def count_vowels(text):
    return 0
''', encoding="utf-8")

import counter
print(counter.count_vowels("Umbrella"))
```
hint: Change the function between the triple quotes.
hint: `sum(1 for letter in text.lower() if letter in "aeiou")`
```solution
from pathlib import Path

Path("counter.py").write_text('''
def count_vowels(text):
    return sum(1 for letter in text.lower() if letter in "aeiou")
''', encoding="utf-8")

import counter
print(counter.count_vowels("Umbrella"))
```

```tests
# Umbrella has three
assert counter.count_vowels("Umbrella") == 3, f"I got {counter.count_vowels('Umbrella')}."
# It works for other words
assert counter.count_vowels("sky") == 0 and counter.count_vowels("AEIOU") == 5
```
```wrong
from pathlib import Path

Path("counter.py").write_text('''
def count_vowels(text):
    return sum(1 for letter in text if letter in "aeiou")
''', encoding="utf-8")

import counter
```
:::

## Quiz

```quiz
? The file `tools.py` has a function `clean`. After `import tools`, how do you call it?
- `clean(text)` :: That name isn't there, only `tools` is.
+ `tools.clean(text)` :: The module name comes first.
- `tools.py.clean(text)` :: The extension is never part of it.

? When does the code under `if __name__ == "__main__":` run?
- Every time the module is imported :: Then `__name__` is the name of the module.
+ Only if this file is the one you started :: Then its name is `"__main__"`.
- Only if there's a function called `main` :: That's a habit, not a rule.

? You have a file `email.py`, and now a program that uses Python's module `email` breaks. Why?
- A file can't be called `email` :: It can, but it's asking for trouble.
+ Python finds your file first :: The folder of the program comes before the standard library.
- You have to import it twice :: The second import would find the same file.
```
