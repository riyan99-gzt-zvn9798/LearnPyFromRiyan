---
id: 4.1
title: Handling exceptions
summary: Decide what happens when something goes wrong, instead of letting the program stop.
before: functions, loops and how to read an error message (lesson 1.10)
related: 1.10, 4.2, 4.3, 5.12, 7.8, how-to/ask-until-the-answer-is-valid
source: GE093 | Python documentation | Python Software Foundation | tutorial, sections 8.2, 8.3 and 8.7 | https://docs.python.org/3/tutorial/errors.html
source: GE120 | Research Software Engineering with Python | Damien Irving and others | chapter 12, Handling Errors | https://third-bit.com/py-rse/errors.html
source: GE100 | Python for Everybody | Charles Severance | chapter 3, Catching exceptions using try and except | https://www.py4e.com/html3/03-conditional
---

## What it is and when to use it

When Python can't do what a line says, it stops and shows an error. Such an error is called an **exception**. You've seen many by now: `ValueError`, `KeyError`, `IndexError`.

With `try` and `except` you can say what should happen instead. "Try this. If it goes wrong in this way, do that."

You'd use it for things that go wrong **even when your code is right**:

- Someone types "twelve" where you asked for a number.
- A file isn't there, or a website doesn't answer.
- One line out of a thousand in a file is damaged.

It isn't meant for mistakes in your own code. If you misspelled a name, you want to see the error, not hide it.

## The syntax

```syntax
try:
    age = int(text)
except ValueError as problem:
    print("Not a number:", problem)
else:
    print("Next year:", age + 1)
finally:
    print("Done")
---
try: :: Python runs this block. If a line fails, it leaves the block at once.
except ValueError as problem: :: Runs only if the error is a `ValueError`. The error itself gets the name `problem`.
else: :: Runs only if nothing went wrong. You can leave it out.
finally: :: Always runs, whatever happened. You can leave it out.
```

`as problem` is optional too. Print the error to see its message.

### Several kinds of errors

```still "One answer each, or one answer for two"
try:
    price = prices[name] / people
except KeyError:
    print("I don't know that product")
except (ZeroDivisionError, TypeError):
    print("That number of people won't work")
```

Python goes from top to bottom and uses the **first** `except` that fits.

### Which error is it?

| Error | When you meet it |
|---|---|
| `ValueError` | the right type, but not a usable value: `int("tea")` |
| `TypeError` | the wrong type: `"3" + 4` |
| `KeyError` | a key that isn't in the dictionary |
| `IndexError` | a position that isn't in the list |
| `ZeroDivisionError` | dividing by zero |
| `FileNotFoundError` | a file that isn't there |
| `AttributeError` | a method or attribute that doesn't exist |

You don't have to know them by heart. Make the mistake once on purpose, and read the last line of the error.

## See it happen

```visual "The jump to except"
total = 0
try:
    total += int("7")
    total += int("x")
    total += 100
except ValueError:
    total -= 1
total *= 2
---
- The total starts at 0.
- Python remembers: if something goes wrong in this block, there's an `except` for it.
- `int("7")` works, so the total is 7.
- `int("x")` fails. Nothing is added, and Python leaves the block here.
- It looks for an `except` that fits. The line `total += 100` never runs.
- What to do in this case: take one off.
- After the `try` and `except`, the program goes on as usual.
```

## Examples

### Catch one kind of error

```python "It goes on"
for text in ["12", "twelve", "7"]:
    try:
        print(int(text) * 2)
    except ValueError:
        print(f"'{text}' isn't a whole number")

print("Still running")
```
```output
24
'twelve' isn't a whole number
14
Still running
```

Without the `try`, the program would have stopped at "twelve".

### Look at the error

```python "What went wrong?"
prices = {"tea": 2.5}

try:
    print(prices["coffee"])
except KeyError as problem:
    print("Type:", type(problem).__name__)
    print("Message:", problem)
```
```output
Type: KeyError
Message: 'coffee'
```

### The error can come from deep inside

```python "Caught at the top"
def average(numbers):
    return sum(numbers) / len(numbers)

def report(numbers):
    return f"Average: {average(numbers)}"

for week in [[20, 22], []]:
    try:
        print(report(week))
    except ZeroDivisionError:
        print("No measurements this week")
```
```output
Average: 21.0
No measurements this week
```

The error happens in `average`. Nobody handles it there, so it goes up to `report`, and from there to the loop, where an `except` fits. That's why small functions usually don't need a `try` at all. Put it in the place that knows what to do about the problem.

### A realistic one: a list with damaged lines

```python "Add up what's readable"
lines = ["tea;2.50", "coffee;3,10", "cake", "juice;1.95"]

total = 0
problems = []
for number, line in enumerate(lines, start=1):
    try:
        name, price = line.split(";")
        price = float(price)
    except ValueError as problem:
        problems.append(f"line {number}: {problem}")
    else:
        total += price

print(f"Total: {total:.2f}")
print(f"{len(problems)} lines skipped")
for text in problems:
    print("-", text)
```
```output
Total: 4.45
2 lines skipped
- line 2: could not convert string to float: '3,10'
- line 3: not enough values to unpack (expected 2, got 1)
```

Two different things can go wrong in this `try`: a missing `;`, and a price that isn't a number. Both give a `ValueError`. The program carries on, but it does **say** what it skipped. Leaving out data without a word would be worse than stopping.

> **Try this:** add the line `"water;0"` and a line that is completely empty. Which of them ends up in the list of problems?

## Common mistakes

### Catching everything

```python wrong "It hides your own mistake"
def discount(price):
    return pricee * 0.9

try:
    print(discount(100))
except:
    print("Please type a number")
```
```output
Please type a number
```

`except:` on its own catches everything, also the spelling mistake `pricee`. You'd look for the problem in the wrong place for a long time. Name the error you expect:

```python wrong "Now you can see it"
def discount(price):
    return pricee * 0.9

try:
    print(discount(100))
except ValueError:
    print("Please type a number")
```
```output
Traceback (most recent call last):
  File "main.py", line 5, in <module>
    print(discount(100))
          ~~~~~~~~^^^^^
  File "main.py", line 2, in discount
    return pricee * 0.9
           ^^^^^^
NameError: name 'pricee' is not defined. Did you mean: 'price'?
```

### Doing nothing with the error

```python wrong "Nobody knows"
total = 0
for text in ["10", "1O", "5"]:
    try:
        total += int(text)
    except ValueError:
        pass
print(total)
```
```output
15
```

The second "ten" has a letter O in it. The total is wrong, and nothing tells you. At least say that something was skipped:

```python fixed "Say it"
total = 0
for text in ["10", "1O", "5"]:
    try:
        total += int(text)
    except ValueError:
        print(f"Skipped {text!r}")
print(total)
```
```output
Skipped '1O'
15
```

### Too much in one `try`

```python wrong "Which line was it?"
orders = {"Ana": "3"}
try:
    amount = int(orders["Ana"])
    left = {"tea": 5}["Tea"] - amount
    print(left)
except KeyError:
    print("Ana hasn't ordered anything")
```
```output
Ana hasn't ordered anything
```

Ana did order. The error came from `"Tea"`, on the next line. Keep only the line that can fail in the `try`, and put the rest in `else` or after it.

## Exercises

::: exercise safe-divide "Divide, or say no"
Write `safe_divide(a, b)`. It returns `a / b`, or `None` if `b` is zero. Use `try` and `except`.

```starter
def safe_divide(a, b):
    return a / b

print(safe_divide(9, 3))
```
hint: Put `return a / b` in a `try` block.
hint: The error is called `ZeroDivisionError`.
```solution
def safe_divide(a, b):
    try:
        return a / b
    except ZeroDivisionError:
        return None

print(safe_divide(9, 3))
print(safe_divide(9, 0))
```

```tests
# 9 / 3 is 3.0
assert safe_divide(9, 3) == 3.0, f"I got {safe_divide(9, 3)}."
# Dividing by zero gives None
assert safe_divide(1, 0) is None, f"I got {safe_divide(1, 0)!r}."
# Other mistakes aren't hidden
try:
    safe_divide("9", 3)
    assert False, "With text instead of a number, there should still be an error. Catch only ZeroDivisionError."
except TypeError:
    pass
```
```wrong
def safe_divide(a, b):
    try:
        return a / b
    except:
        return None
```
:::

::: exercise count-numbers "Which ones are numbers?"
Write `numbers_in(texts)`. It gets a list of strings and returns a list with the numbers in it, as `float`. Everything that isn't a number is skipped.

`numbers_in(["3", "tea", "4.5"])` gives `[3.0, 4.5]`.

```starter
def numbers_in(texts):
    found = []
    for text in texts:
        found.append(float(text))
    return found

print(numbers_in(["3", "4.5"]))
```
hint: The `try` goes inside the loop, so that the loop goes on after an error.
hint: In the `except` block there's nothing to do. `pass` or `continue` says so.
```solution
def numbers_in(texts):
    found = []
    for text in texts:
        try:
            found.append(float(text))
        except ValueError:
            continue
    return found

print(numbers_in(["3", "tea", "4.5"]))
```
Here skipping is exactly what was asked for, so it's fine to do it without a message.

```tests
# The example works
assert numbers_in(["3", "tea", "4.5"]) == [3.0, 4.5], f"I got {numbers_in(['3', 'tea', '4.5'])}."
# It also goes on after the first problem
assert numbers_in(["a", "1", "b", "-2"]) == [1.0, -2.0], f"I got {numbers_in(['a', '1', 'b', '-2'])}."
# Nothing in, nothing out
assert numbers_in([]) == []
```
```wrong
def numbers_in(texts):
    found = []
    try:
        for text in texts:
            found.append(float(text))
    except ValueError:
        pass
    return found
```
:::

::: exercise look-up "Two things that can go wrong"
Write `item_price(prices, name, amount)`. `prices` is a dictionary, and `amount` is text that someone typed. Return the total price, or one of these texts:

- `"unknown product"` if the name isn't in the dictionary
- `"bad amount"` if the amount isn't a whole number

```starter
def item_price(prices, name, amount):
    return prices[name] * int(amount)

print(item_price({"tea": 2}, "tea", "3"))
```
hint: One `try` with two `except` blocks.
hint: A missing key gives a `KeyError`. A bad number gives a `ValueError`.
```solution
def item_price(prices, name, amount):
    try:
        return prices[name] * int(amount)
    except KeyError:
        return "unknown product"
    except ValueError:
        return "bad amount"

print(item_price({"tea": 2}, "tea", "3"))
print(item_price({"tea": 2}, "cola", "3"))
print(item_price({"tea": 2}, "tea", "three"))
```

```tests
# Three teas cost 6
assert item_price({"tea": 2}, "tea", "3") == 6
# A product that isn't there
assert item_price({"tea": 2}, "cola", "3") == "unknown product", f"I got {item_price({'tea': 2}, 'cola', '3')!r}."
# An amount that isn't a number
assert item_price({"tea": 2}, "tea", "three") == "bad amount", f"I got {item_price({'tea': 2}, 'tea', 'three')!r}."
```
```wrong
def item_price(prices, name, amount):
    try:
        return prices[name] * int(amount)
    except (KeyError, ValueError):
        return "unknown product"
```
:::

## Quiz

```quiz
? What does this print?
| try:
|     print("a")
|     int("x")
|     print("b")
| except ValueError:
|     print("c")
- `a` and then `b` :: The second line fails, so `b` is never reached.
+ `a` and then `c` :: Python leaves the `try` block at the line that fails.
- `c` :: The line before the problem has already run.

? What does this print?
| try:
|     n = int("5")
| except ValueError:
|     print("no")
| else:
|     print("yes")
| finally:
|     print("end")
- `yes` :: `finally` always runs too.
+ `yes` and then `end` :: Nothing went wrong, so `else` runs, and then `finally`.
- `no` and then `end` :: `int("5")` works.

? Why is `except:` without a name a bad idea?
- It's slower :: Speed isn't the problem.
+ It also catches mistakes in your own code :: You'd see your friendly message, and not the spelling mistake.
- It only catches the first error :: Every `except` handles one error at a time.

? A function deep in your program can't open a file. Where do you catch the error?
- Always in the function itself :: It often doesn't know what the rest of the program wants to do.
+ In the place that knows what to do about it :: The error goes up through the calls until someone catches it.
- Nowhere, errors can't be caught in another function :: They can. That's what makes them useful.
```
