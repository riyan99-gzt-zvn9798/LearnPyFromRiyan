---
id: 2.9
title: Default and keyword arguments
summary: Make some arguments optional, and call functions in a way that explains itself.
before: writing functions and return values (lessons 2.7 and 2.8)
related: 2.7, 2.8, 3.11, syntax/functions
source: GE093 | Python documentation | Python Software Foundation | tutorial, section 4.9, More on defining functions | https://docs.python.org/3/tutorial/controlflow.html#more-on-defining-functions
source: GE011 | Automate the Boring Stuff with Python, 3rd edition | Al Sweigart | chapter 4, the section on named parameters | https://automatetheboringstuff.com/3e/chapter4.html
---

## What it is and when to use it

You know `print("a", "b", sep="-")`. You can leave `sep` out, because it has a **default value**: a space. And you write its name in the call, so everybody can see what the dash is for. That's a **keyword argument**.

You can build both into your own functions:

- Use a **default** when nearly everyone wants the same value. The easy case stays short, and the special case is still possible.
- Use **keywords** in a call when a bare value says nothing. `resize(photo, 800, True)` leaves you guessing. `resize(photo, width=800, keep_ratio=True)` doesn't.

## The syntax

### In the def line

```syntax
def book(name, nights=1, breakfast=True):
    print(name, nights, breakfast)
---
name :: No default, so every call must give it.
nights=1 :: Has a **default value**. If the call leaves it out, it's 1.
breakfast=True :: Another one. Parameters with a default come after those without.
```

### In the call

| Call | name | nights | breakfast |
|---|---|---|---|
| `book("Ana")` | `"Ana"` | 1 | `True` |
| `book("Ana", 3)` | `"Ana"` | 3 | `True` |
| `book("Ana", breakfast=False)` | `"Ana"` | 1 | `False` |
| `book(nights=2, name="Ana")` | `"Ana"` | 2 | `True` |

Arguments without a name go by **position**: the first goes to the first parameter, and so on. Arguments with a name can be in any order, but they come after the ones without.

### Tell people how to call it

```syntax
def move(file, /, folder, *, replace=False):
    print(file, folder, replace)
---
/ :: Everything before it can only be given by position: `move("a.txt", ...)` and not `file="a.txt"`.
* :: Everything after it can only be given by name: `replace=True`. A bare `True` isn't allowed.
```

You'll meet `/` and `*` in the documentation of many functions. In your own functions, `*` is the more useful one: it stops people from writing a mysterious `True`.

## Examples

### Leave out what's usual

```python "A line with a usual length"
def line(sign="-", length=20):
    print(sign * length)

line()
line("=")
line("*", 5)
line(length=8)
```
```output
--------------------
====================
*****
--------
```

The last call only changes the length. Without the name, Python would have taken the 8 for the sign.

### Calls you can read

```python "Which number is which?"
def loan(amount, years, rate):
    total = amount * (1 + rate / 100) ** years
    return round(total, 2)

print(loan(1000, 5, 3))
print(loan(amount=1000, years=5, rate=3))
print(loan(1000, rate=5, years=3))
```
```output
1159.27
1159.27
1157.63
```

The first two calls do the same. In the second you don't need to look up what the 5 means. In the third, `rate` and `years` have changed places, and that's fine, because they have names.

### Only by name

```python "No mysterious True"
def clean(text, *, lower=False, keep_spaces=True):
    text = text.strip()
    if lower:
        text = text.lower()
    if not keep_spaces:
        text = text.replace(" ", "")
    return text

print(clean("  New York "))
print(clean("  New York ", lower=True))
print(clean("  New York ", lower=True, keep_spaces=False))
```
```output
New York
new york
newyork
```

### Work out a default in the function

```python "No name? Then make one"
def label(product, price, shown_as=None):
    if shown_as is None:
        shown_as = product.title()
    return f"{shown_as}: {price:.2f}"

print(label("green tea", 3))
print(label("tea_grn_250", 3, shown_as="Green tea, 250 g"))
```
```output
Green Tea: 3.00
Green tea, 250 g: 3.00
```

Sometimes the default depends on another argument. Then use `None` to say "not given", and work it out in the body.

### A realistic one: format an amount

```python "One function, many countries"
def money(amount, currency="EUR", *, decimals=2, symbol_first=False):
    number = f"{amount:,.{decimals}f}"
    if symbol_first:
        return currency + number
    return number + " " + currency

print(money(1234.5))
print(money(1234.5, "$", symbol_first=True))
print(money(98000, "JPY", decimals=0))
```
```output
1,234.50 EUR
$1,234.50
98,000 JPY
```

The simplest call is short. Every extra wish costs one more argument, and each one says what it does. Inside the f-string, `{decimals}` fills in the number of decimals.

> **Try this:** add an option `plus=False` that puts a `+` in front of amounts above 0.

## Common mistakes

### A required parameter after an optional one

```python wrong "Which one is missing?"
def book(nights=1, name):
    print(name, nights)
```
```output
  File "main.py", line 1
    def book(nights=1, name):
                       ^^^^
SyntaxError: parameter without a default follows parameter with a default
```

If you called `book("Ana")`, Python couldn't tell if that's the name or the nights. So parameters without a default go first:

```python fixed "Required first"
def book(name, nights=1):
    print(name, nights)

book("Ana")
```
```output
Ana 1
```

### A name first, then a position

```python wrong "Out of order"
def book(name, nights=1):
    print(name, nights)

book(name="Ana", 3)
```
```output
  File "main.py", line 4
    book(name="Ana", 3)
                      ^
SyntaxError: positional argument follows keyword argument
```

Once you start using names in a call, all the arguments after it need one too.

```python fixed "Positions first"
def book(name, nights=1):
    print(name, nights)

book("Ana", 3)
book(name="Ana", nights=3)
```
```output
Ana 3
Ana 3
```

### Giving the same argument twice

```python wrong "Ana or Bo?"
def book(name, nights=1):
    print(name, nights)

book("Ana", name="Bo")
```
```output
Traceback (most recent call last):
  File "main.py", line 4, in <module>
    book("Ana", name="Bo")
    ~~~~^^^^^^^^^^^^^^^^^^
TypeError: book() got multiple values for argument 'name'
```

`"Ana"` already went to `name`, because it's in the first place. Then `name` gets a second value. Give each parameter one:

```python fixed "One value each"
def book(name, nights=1):
    print(name, nights)

book("Ana")
book(name="Bo")
```
```output
Ana 1
Bo 1
```

### Expecting the default to be worked out again

```python wrong "Always the same number"
import random

random.seed(1)

def throw(result=random.randint(1, 100)):
    return result

print(throw(), throw(), throw())
```
```output
18 18 18
```

Python works out a default value **once**, when it reads the `def` line. Every call gets that same value. For something new each time, use `None` and make it in the body:

```python fixed "Made in every call"
import random

random.seed(1)

def throw(result=None):
    if result is None:
        result = random.randint(1, 100)
    return result

print(throw(), throw(), throw())
```
```output
18 73 98
```

With lists, this mistake is even more surprising. [[3.11|Lesson 3.11]] shows why.

## Exercises

::: exercise greeting "A usual greeting"
Write a function `greet(name, greeting)` that **returns** a greeting such as `"Hello, Ana!"`. If you leave `greeting` out, it's `"Hello"`.

```starter
def greet(name, greeting):
    return name

print(greet("Ana", "Good morning"))
```
hint: Put the default in the `def` line: `greeting="Hello"`.
hint: `f"{greeting}, {name}!"`
```solution
def greet(name, greeting="Hello"):
    return f"{greeting}, {name}!"

print(greet("Ana", "Good morning"))
print(greet("Bo"))
```

```tests
# With a greeting
assert greet("Ana", "Good morning") == "Good morning, Ana!", f"I got `{greet('Ana', 'Good morning')}`."
# Without one it says Hello
assert greet("Bo") == "Hello, Bo!", f"I got `{greet('Bo')}`."
# The greeting can be given by name
assert greet(greeting="Hi", name="Cy") == "Hi, Cy!", "Keep the names `name` and `greeting`."
```
```wrong
def greet(name, greeting="Hello"):
    return f"Hello, {name}!"
```
:::

::: exercise clear-call "Make the calls clear"
Nobody can read the three calls below. Write them again with keyword arguments for everything except the text. The output must stay the same, and the function too.

```starter
def banner(text, width=20, sign="*", gap=1):
    line = " " * gap + text + " " * gap
    print(line.center(width, sign))

banner("Sale", 30, "*", 3)
banner("Open", 20, "-", 1)
banner("Closed", 16, "*", 1)
```
hint: The second argument is `width`, the third is `sign` and the fourth is `gap`.
hint: You can leave out what's equal to the default.
```solution
def banner(text, width=20, sign="*", gap=1):
    line = " " * gap + text + " " * gap
    print(line.center(width, sign))

banner("Sale", width=30, gap=3)
banner("Open", sign="-")
banner("Closed", width=16)
```
Now you can see at once what's special about each banner.

```tests
# The output is the same
assert _output == "**********   Sale   **********\n------- Open -------\n**** Closed ****\n", f"I got:\n{_output}"
# No call uses a bare number or sign
import ast as _ast
_calls = [_n for _n in _ast.walk(_ast.parse(_source)) if isinstance(_n, _ast.Call) and getattr(_n.func, "id", "") == "banner"]
assert len(_calls) == 3, f"I count {len(_calls)} calls of `banner`."
assert all(len(_c.args) == 1 for _c in _calls), "Give every argument except the text a name, like `width=30`."
```
```wrong
def banner(text, width=20, sign="*", gap=1):
    line = " " * gap + text + " " * gap
    print(line.center(width, sign))
banner("Sale", 30, gap=3)
banner("Open", sign="-")
banner("Closed", 16)
```
:::

::: exercise shorten "Shorten a text"
Write a function `shorten(text, length=10, end="...")`. If the text has more than `length` characters, it returns the first `length` characters, followed by `end`. If not, it returns the text as it is.

```starter
def shorten(text):
    return text

print(shorten("A very long title"))
```
hint: `text[:length]` is the first part.
hint: Use an `if` with `len(text) > length`.
```solution
def shorten(text, length=10, end="..."):
    if len(text) > length:
        return text[:length] + end
    return text

print(shorten("A very long title"))
print(shorten("A very long title", 6))
print(shorten("A very long title", end=" (more)"))
```

```tests
# With the usual length
assert shorten("A very long title") == "A very lon...", f"I got `{shorten('A very long title')}`."
# A short text stays as it is
assert (shorten("Short"), shorten("0123456789")) == ("Short", "0123456789"), "A text of up to 10 characters shouldn't change."
# Another length, and another end
assert shorten("A very long title", 6) == "A very...", f"With a length of 6 I got `{shorten('A very long title', 6)}`."
assert shorten("A very long title", end="~") == "A very lon~", f"With end='~' I got `{shorten('A very long title', end='~')}`."
```
```wrong
def shorten(text, length=10, end="..."):
    return text[:length] + end
```
:::

::: exercise by-name "Force people to use the name"
`delete("photo.jpg", True)` is dangerous: nobody can see what `True` means. Change the function so that `forever` can only be given by name. Then repair the second call.

```starter
def delete(file, forever=False):
    if forever:
        return "Deleted " + file
    return "Moved " + file + " to the bin"

print(delete("notes.txt"))
print(delete("photo.jpg", True))
```
hint: One character between the two parameters does it, with commas around it.
hint: `def delete(file, *, forever=False):`
```solution
def delete(file, *, forever=False):
    if forever:
        return "Deleted " + file
    return "Moved " + file + " to the bin"

print(delete("notes.txt"))
print(delete("photo.jpg", forever=True))
```

```tests
# It still works with the name
assert (delete("a"), delete("a", forever=True)) == ("Moved a to the bin", "Deleted a"), "The answers should stay the same."
# A bare True isn't accepted any more
try:
    delete("a", True)
    _ok = False
except TypeError:
    _ok = True
assert _ok, "`delete('a', True)` still works."
# The program prints both lines
assert _output == "Moved notes.txt to the bin\nDeleted photo.jpg\n", f"I got:\n{_output}"
```
```wrong
def delete(file, forever=False):
    if forever:
        return "Deleted " + file
    return "Moved " + file + " to the bin"
print(delete("notes.txt"))
print(delete("photo.jpg", forever=True))
```
:::

## Quiz

```quiz
? What does this print?
| def f(a, b=2, c=3):
|     return a + b + c
| print(f(1, c=10))
- `6` :: The default of `c` isn't used, because the call gives a value.
+ `13` :: 1, plus the default 2, plus 10.
- `14` :: `b` keeps its default of 2.

? Which call is wrong for `def f(a, b=2):`?
- `f(b=1, a=5)` :: Named arguments can be in any order.
- `f(5)` :: `b` has a default, so you can leave it out.
+ `f(b=1)` :: `a` has no default, and it's missing.

? In `def send(text, *, urgent=False):`, what does the `*` do?
- It makes `urgent` optional :: The default does that.
+ `urgent` can only be given by name :: `send("Hi", True)` gives an error, and `send("Hi", urgent=True)` works.
- It multiplies the text :: In a `def` line, a bare `*` is a marker.

? When does Python work out a default value?
- Every time you call the function :: Then `throw()` in the example would have given different numbers.
+ Once, when it reads the `def` line :: That's why you use `None` for values that must be new each time.
- When the program ends :: Then it would be too late.
```
