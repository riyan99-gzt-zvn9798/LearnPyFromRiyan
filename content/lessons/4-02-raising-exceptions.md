---
id: 4.2
title: Raising exceptions
summary: Stop with a clear message when a function gets something it can't work with.
before: handling exceptions (lesson 4.1) and functions
related: 4.1, 2.8, 5.12, 7.9
source: GE093 | Python documentation | Python Software Foundation | tutorial, sections 8.4 and 8.5 | https://docs.python.org/3/tutorial/errors.html#raising-exceptions
source: GE120 | Research Software Engineering with Python | Damien Irving and others | chapter 12.2, Writing Useful Error Messages | https://third-bit.com/py-rse/errors.html#writing-useful-error-messages
source: GE011 | Automate the Boring Stuff with Python | Al Sweigart | chapter 5, Debugging | https://automatetheboringstuff.com/3e/chapter5.html
---

## What it is and when to use it

You can cause an error yourself, with `raise`. That sounds odd. Why would you want an error?

Because a function that gets something impossible has only bad choices. It could guess. It could return a strange value and let the program go on, until something goes wrong far away from the real cause. Or it can stop right there and say what's wrong. The last one is the kindest to whoever has to find the problem, and that's usually you.

You'd use `raise` at the start of a function, to check what comes in: a negative price, an empty list, a date that doesn't exist.

## The syntax

```syntax
def set_price(price):
    if price < 0:
        raise ValueError(f"price can't be negative: {price}")
    return price
---
if price < 0: :: Check first.
raise :: Stops the function here, like `return`, but with an error.
ValueError :: Which kind of error. Choose the one that fits best.
f"price can't be negative: {price}" :: The message. Say what's wrong, and with which value.
```

For most checks, two kinds are enough: `ValueError` if the value makes no sense, and `TypeError` if it's the wrong type of thing.

### Pass an error on

Inside an `except` block, `raise` on its own sends the same error further up:

```still "Do something, then let it go"
try:
    save(order)
except OSError:
    print("Couldn't save the order")
    raise
```

And `raise ... from ...` replaces an error by a clearer one, while keeping the first one in the report:

```still "Translate it"
try:
    price = float(text)
except ValueError as problem:
    raise ValueError(f"line {number}: {text!r} isn't a price") from problem
```

### `assert`, for things that can't happen

`assert` checks something that must be true if your own code is right:

```syntax
assert total >= 0, "the total went below zero"
---
assert :: If what follows is true, nothing happens.
total >= 0 :: What should be true here.
"the total went below zero" :: The message of the `AssertionError` if it isn't.
```

Use it to find your own mistakes, and in tests ([[7.9|lesson 7.9]]). Don't use it to check what a user types: Python skips every `assert` when it's started with the option `-O`.

## Examples

### Check at the door

```python "An impossible percentage"
def discounted(price, percent):
    if not 0 <= percent <= 100:
        raise ValueError(f"percent must be from 0 to 100, not {percent}")
    return price * (100 - percent) / 100

print(discounted(80, 25))

try:
    print(discounted(80, 250))
except ValueError as problem:
    print("Refused:", problem)
```
```output
60.0
Refused: percent must be from 0 to 100, not 250
```

Without the check, 250 percent off would have given a price of -120. That's a problem that someone finds weeks later.

### The message is for a person

```python "Vague or helpful"
def month_name(number):
    names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
             "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    if number not in range(1, 13):
        raise ValueError(f"month must be 1 to 12, but I got {number!r}")
    return names[number - 1]

for month in [2, 0]:
    try:
        print(month_name(month))
    except ValueError as problem:
        print(problem)
```
```output
Feb
month must be 1 to 12, but I got 0
```

A good message says what was expected **and** what came in. `!r` shows a string with its quotes, so you can see the difference between `0` and `'0'`. And without this check, `month_name(0)` would have said "Dec", because position -1 is the last one.

### Two errors in one report

```python wrong "Keep the cause"
def read_age(text):
    try:
        return int(text)
    except ValueError as problem:
        raise ValueError(f"age must be a number, not {text!r}") from problem

read_age("ten")
```
```output
Traceback (most recent call last):
  File "main.py", line 3, in read_age
    return int(text)
ValueError: invalid literal for int() with base 10: 'ten'

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  File "main.py", line 7, in <module>
    read_age("ten")
    ~~~~~~~~^^^^^^^
  File "main.py", line 5, in read_age
    raise ValueError(f"age must be a number, not {text!r}") from problem
ValueError: age must be a number, not 'ten'
```

Read the last error first. It tells you what it means for this program. The first one tells you exactly what Python tripped over.

### A realistic one: check a sign-up form

```python "All the problems in one go"
def check_form(form):
    problems = []
    if not form.get("name", "").strip():
        problems.append("name is empty")
    if "@" not in form.get("email", ""):
        problems.append("email has no @")
    if len(form.get("password", "")) < 8:
        problems.append("password is shorter than 8 characters")
    if problems:
        raise ValueError("; ".join(problems))

forms = [
    {"name": "Ana", "email": "ana@example.com", "password": "correct horse"},
    {"name": " ", "email": "bo", "password": "12345678"},
]
for form in forms:
    try:
        check_form(form)
        print("Welcome,", form["name"])
    except ValueError as problem:
        print("Please fix:", problem)
```
```output
Welcome, Ana
Please fix: name is empty; email has no @
```

A person who fills in a form wants to hear everything at once. So the function collects the problems first, and raises one error at the end.

> **Try this:** add a check that the name isn't longer than 20 characters, and a third form that breaks it.

## Common mistakes

### Printing instead of raising

```python wrong "The program goes on with nothing"
def half(number):
    if number % 2:
        print("Error: the number must be even")
    else:
        return number // 2

print(half(7) + 1)
```
```output
Error: the number must be even
Traceback (most recent call last):
  File "main.py", line 7, in <module>
    print(half(7) + 1)
          ~~~~~~~~^~~
TypeError: unsupported operand type(s) for +: 'NoneType' and 'int'
```

A printed message doesn't stop anything. The function returns `None`, and the program fails on another line with a puzzling error. Raise it where it happens:

```python wrong "The real reason"
def half(number):
    if number % 2:
        raise ValueError(f"the number must be even, not {number}")
    return number // 2

print(half(7) + 1)
```
```output
Traceback (most recent call last):
  File "main.py", line 6, in <module>
    print(half(7) + 1)
          ~~~~^^^
  File "main.py", line 3, in half
    raise ValueError(f"the number must be even, not {number}")
ValueError: the number must be even, not 7
```

### Forgetting `raise`

```python wrong "Nothing happens"
def set_age(age):
    if age < 0:
        ValueError("age can't be negative")
    return age

print(set_age(-5))
```
```output
-5
```

`ValueError(...)` only makes the error. It doesn't throw it. That takes the word `raise`:

```python fixed "Really raised"
def set_age(age):
    if age < 0:
        raise ValueError("age can't be negative")
    return age

try:
    print(set_age(-5))
except ValueError as problem:
    print("Refused:", problem)
```
```output
Refused: age can't be negative
```

### Raising plain `Exception`

`raise Exception("no such product")` works, but then the caller can only catch it with `except Exception`, which catches nearly everything else too. Choose the kind that fits. In [[5.12|lesson 5.12]] you make your own.

## Exercises

::: exercise check-temperature "It can't get colder"
Nothing can be colder than -273.15 °C. Write `to_kelvin(celsius)`, which returns `celsius + 273.15`. For a temperature below -273.15, raise a `ValueError` with the wrong number in the message.

```starter
def to_kelvin(celsius):
    return celsius + 273.15

print(to_kelvin(20))
```
hint: Check with `if` before you calculate.
hint: `raise ValueError(f"... {celsius}")`
```solution
def to_kelvin(celsius):
    if celsius < -273.15:
        raise ValueError(f"too cold to exist: {celsius}")
    return celsius + 273.15

print(to_kelvin(20))
```

```tests
# 20 degrees, and the coldest one that's possible
assert to_kelvin(20) == 293.15 and to_kelvin(-273.15) == 0, "20 gives 293.15, and -273.15 itself is still allowed."
# -300 is refused, with a clear message
try:
    _answer = to_kelvin(-300)
except ValueError as _problem:
    assert "-300" in str(_problem), "Put the wrong number in the message."
else:
    assert False, f"to_kelvin(-300) gave {_answer} and no error."
```
```wrong
def to_kelvin(celsius):
    if celsius < -273.15:
        return "ValueError -300"
    return celsius + 273.15
```
:::

::: exercise average-or-error "An average of nothing"
`average([])` stops with "division by zero", which doesn't tell the user much. Make it raise a `ValueError` with the message `no numbers` for an empty list.

```starter
def average(numbers):
    return sum(numbers) / len(numbers)

print(average([4, 6]))
```
hint: An empty list counts as false: `if not numbers:`
```solution
def average(numbers):
    if not numbers:
        raise ValueError("no numbers")
    return sum(numbers) / len(numbers)

print(average([4, 6]))
```

```tests
# 4 and 6 give 5
assert average([4, 6]) == 5
# An empty list gives your error
try:
    average([])
except ValueError as _problem:
    assert str(_problem) == "no numbers", f"The message is {str(_problem)!r}."
except ZeroDivisionError:
    assert False, "It still divides by zero. Check the list first."
else:
    assert False, "There was no error at all."
```
```wrong
def average(numbers):
    if not numbers:
        return 0
    return sum(numbers) / len(numbers)
```
:::

::: exercise line-number "Which line was it?"
`add_up(lines)` adds up numbers that come as text. If one is wrong, the error doesn't say where. Catch the `ValueError` and raise a new one with the message `line 2: 'x'`, for the right line number (from 1) and text. Keep the first error as the cause.

```starter
def add_up(lines):
    total = 0
    for line in lines:
        total += int(line)
    return total

print(add_up(["1", "2", "3"]))
```
hint: `enumerate(lines, start=1)` gives the line numbers.
hint: `except ValueError as problem:` and then `raise ValueError(f"line {number}: {line!r}") from problem`
```solution
def add_up(lines):
    total = 0
    for number, line in enumerate(lines, start=1):
        try:
            total += int(line)
        except ValueError as problem:
            raise ValueError(f"line {number}: {line!r}") from problem
    return total

print(add_up(["1", "2", "3"]))
```

```tests
# Good lines still work
assert add_up(["1", "2", "3"]) == 6
# The message names the line
def _why(lines):
    try:
        add_up(lines)
    except ValueError as problem:
        return problem
assert str(_why(["1", "x", "3"])) == "line 2: 'x'", f"The message is: {_why(['1', 'x', '3'])}"
assert str(_why(["1", "2", ""])) == "line 3: ''", f"The message is: {_why(['1', '2', ''])}"
# The first error is kept
assert isinstance(_why(["x"]).__cause__, ValueError), "Use `raise ... from problem`."
```
```wrong
def add_up(lines):
    total = 0
    for number, line in enumerate(lines, start=1):
        if not line.isdigit():
            raise ValueError(f"line {number}: {line!r}")
        total += int(line)
    return total
```
:::

## Quiz

```quiz
? What does this print?
| def check(n):
|     if n > 10:
|         raise ValueError("too big")
|     return n
|
| try:
|     print(check(5))
|     print(check(50))
| except ValueError as e:
|     print(e)
- `5` :: The second call raises an error, and the `except` prints it.
+ `5` and then `too big` :: The message is the text you gave to the error.
- `5` and then `50` :: `raise` leaves the function before the `return`.

? A function gets the text "blue", where a number from 1 to 12 is needed. What's the best thing to do?
- Return -1 :: Then the program goes on with a number that means nothing.
- Print a message and return nothing :: The caller gets `None`, and stumbles over it later.
+ Raise a `ValueError` that says what came in :: Then the problem is visible at the place where it starts.

? What is `assert` for?
- Checking what a user typed :: It can be switched off, so it isn't safe for that.
+ Finding mistakes in your own code, and tests :: It says: if this isn't true, I made a mistake.
- Catching errors :: That's `except`.
```
