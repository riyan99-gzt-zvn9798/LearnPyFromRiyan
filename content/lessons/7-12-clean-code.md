---
id: 7.12
title: Clean code
summary: Write code that someone else, or you in half a year, can read and change.
before: functions, classes and testing (lesson 7.9)
related: 2.8, 5.9, 7.9, 7.13, 7.14
source: GE038 | Google Python Style Guide | Google | the whole guide, mostly sections 2 and 3 | https://google.github.io/styleguide/pyguide.html
source: GE013 | Beyond the Basic Stuff with Python | Al Sweigart | chapter 5, Finding Code Smells | https://inventwithpython.com/beyond/chapter5.html
source: GE133 | The Little Book of Python Anti-Patterns | QuantifiedCode | Maintainability and Readability | https://docs.quantifiedcode.com/python-anti-patterns/
source: GE042 | The Hitchhiker's Guide to Python | Kenneth Reitz and others | Code Style | https://docs.python-guide.org/writing/style/
---

## What it is and when to use it

Code is written once, and read many times. Mostly by you. Clean code isn't about beauty. It's about how long it takes to understand it, and how safe it is to change.

Three things do most of the work: good **names**, small **functions**, and no **surprises**. The rest, such as where the spaces go, you can leave to a tool.

For a script that you throw away tomorrow, none of this matters. For everything else, a little care each day is far less work than a big clean-up later.

## The syntax

### The agreements: PEP 8

PEP 8 is the official style guide for Python. The most important points:

| What | How |
|---|---|
| variables, functions, modules | `small_letters` |
| classes | `CapitalWords` |
| constants | `ALL_CAPITALS` |
| for inside use | `_one_underscore` |
| indentation | 4 spaces |
| imports | at the top, one module per line |
| between functions | 2 empty lines |

### Tools do the boring part

**Ruff** is a fast tool that does two things. As a **formatter**, it puts all spaces, quotes and line breaks in order. As a **linter**, it points out untidy places and likely mistakes: a variable that's never used, an `except:` without a name, a forgotten `breakpoint()`.

```given messy.py "Before"
import os
def total( prices,tax = 0.2 ):
  result=0
  for p in prices :
      result+=p*(1+tax)
  unused = 5
  return result
print( total([1,2]) )
```

```terminal web "What does Ruff say?"
$ python -m venv .venv
$ .venv\Scripts\activate
$ python -m pip install ruff
...
$ python -m ruff check --output-format concise messy.py
messy.py:1:1: I001 [*] Import block is un-sorted or un-formatted
messy.py:1:8: F401 [*] `os` imported but unused
messy.py:6:3: F841 Local variable `unused` is assigned to but never used
Found 3 errors.
...
$ python -m ruff format messy.py
1 file reformatted
$ python -c "print(open('messy.py').read())"
import os


def total(prices, tax=0.2):
    result = 0
    for p in prices:
        result += p * (1 + tax)
    unused = 5
    return result


print(total([1, 2]))
```

`ruff check --fix` also repairs what it can. Let your editor run it each time you save, and you never have to think about spaces again.

## Examples

### Names

```python "What does this do?"
def f(d, t):
    r = []
    for x in d:
        if x[2] > t:
            r.append(x[0])
    return r

print(f([("Ana", "Lima", 31), ("Bo", "Paris", 17)], 18))


ADULT = 18

def names_older_than(people, age_limit):
    return [name for name, city, age in people if age > age_limit]

print(names_older_than([("Ana", "Lima", 31), ("Bo", "Paris", 17)], ADULT))
```
```output
['Ana']
['Ana']
```

Both do the same. The second one explains itself, and so you also see something that was hidden in the first: someone of exactly 18 isn't on the list. Is that right?

Good names say **what** something is, not what type it has: `customers`, not `customer_list`. A yes-or-no value sounds like a question: `is_open`, `has_paid`. And a function is something you do: `load_orders`, `send_mail`.

### Out early

```python "Less nesting"
def fee_nested(user):
    if user is not None:
        if user["active"]:
            if user["age"] >= 18:
                return 10
            else:
                return 5
        else:
            return 0
    else:
        return 0

def fee(user):
    if user is None or not user["active"]:
        return 0
    if user["age"] < 18:
        return 5
    return 10

people = [None, {"active": False, "age": 30}, {"active": True, "age": 12}, {"active": True, "age": 40}]
print([fee_nested(user) for user in people])
print([fee(user) for user in people])
```
```output
[0, 0, 5, 10]
[0, 0, 5, 10]
```

First deal with the exceptions, and leave. What's left is the normal case, and it isn't four levels deep.

### Say it once

```python "A rule in one place"
def order_total(lines):
    return with_discount(sum(price * amount for price, amount in lines))

def invoice_total(hours, rate):
    return with_discount(hours * rate)

def with_discount(amount):
    """Ten percent off from 100."""
    return amount * 0.9 if amount >= 100 else amount

print(order_total([(30, 4)]), invoice_total(2, 40))
```
```output
108.0 80
```

If the discount were calculated in both functions, sooner or later someone would change only one of them.

### A realistic one: refactoring in small steps

**Refactoring** is improving code without changing what it does. You need a test first. Then you take small steps, and run the test after each.

```python "Before and after, with a safety net"
def report_before(data):
    s = ""
    t = 0
    for i in range(len(data)):
        if data[i]["type"] == "sale":
            s = s + data[i]["name"] + ": " + str(data[i]["price"] * data[i]["n"]) + "\n"
            t = t + data[i]["price"] * data[i]["n"]
    s = s + "total: " + str(t)
    return s


def report(entries):
    sales = [entry for entry in entries if entry["type"] == "sale"]
    lines = [f"{sale['name']}: {amount(sale)}" for sale in sales]
    lines.append(f"total: {sum(amount(sale) for sale in sales)}")
    return "\n".join(lines)

def amount(sale):
    return sale["price"] * sale["n"]


data = [
    {"type": "sale", "name": "tea", "price": 3, "n": 4},
    {"type": "return", "name": "pie", "price": 12, "n": 1},
    {"type": "sale", "name": "cake", "price": 18, "n": 1},
]
for case in [data, [], data[1:2]]:
    assert report(case) == report_before(case)
print(report(data))
```
```output
tea: 12
cake: 18
total: 30
```

The steps were: better names, loop over the items instead of the positions, take out `amount`, and separate choosing from printing. Each step is small enough to undo.

> **Try this:** take a program that you wrote in module 2 or 3. What would you change now?

## Code smells

A **smell** is something that isn't wrong in itself, but makes you look twice:

- the same code in two places
- a function longer than a screen, or with more than four or five arguments
- `if` in `if` in `if`
- numbers without a name: `price * 0.21`
- comments that say *what* the code does. Better names make them unnecessary. Comments that say *why* are gold
- code that's switched off with `#`. Git remembers it, so delete it
- a function called `do_stuff`, or `process_and_save_and_mail`

## Common mistakes

### A wide `except`, a changing default, `== None`

```python wrong "Three classics"
def add(item, items=[]):
    items.append(item)
    return items

add("tea")
print(add("cake"))
print(None == None, add("pie") is add("pie"))
```
```output
['tea', 'cake']
True True
```

You've seen them before: a list as a default value is shared by all calls ([[2.8|lesson 2.8]]), `except:` hides your own mistakes ([[4.1|lesson 4.1]]), and for `None` you write `is None`. Linters find all three.

### Too clever

```python wrong "Guess what it does"
print((lambda n: [n, "Fizz", "Buzz", "FizzBuzz"][(n % 3 == 0) + 2 * (n % 5 == 0)])(15))
```
```output
FizzBuzz
```

It fits on one line, and it takes five minutes to read. Four lines with `if` are better. Write for the reader who's tired.

### Cleaning up and changing at the same time

If you rename things, move things and repair a mistake in one go, and then it breaks, what was it? Do one thing at a time, and save in between ([[7.14|Git]] helps).

### Rules above sense

If following a rule makes your code worse, don't follow it. PEP 8 says so itself.

## Exercises

::: exercise early-return "Less nesting"
Rewrite `shipping` without an `if` inside an `if`. It should give the same answers.

```starter
def shipping(country, total):
    if country == "NL":
        if total >= 50:
            cost = 0
        else:
            cost = 4
    else:
        if country in ("BE", "DE"):
            cost = 8
        else:
            cost = 20
    return cost

print(shipping("NL", 20), shipping("BE", 100), shipping("US", 100))
```
hint: `if country == "NL" and total >= 50: return 0`
hint: Put the four cases below each other, and each has its own `return`.
```solution
def shipping(country, total):
    if country == "NL" and total >= 50:
        return 0
    if country == "NL":
        return 4
    if country in ("BE", "DE"):
        return 8
    return 20

print(shipping("NL", 20), shipping("BE", 100), shipping("US", 100))
```

```tests
import ast as _ast
# The same answers
_cases = {("NL", 20): 4, ("NL", 50): 0, ("BE", 100): 8, ("DE", 1): 8, ("US", 100): 20}
for (_c, _t), _cost in _cases.items():
    assert shipping(_c, _t) == _cost, f"shipping({_c!r}, {_t}) gives {shipping(_c, _t)}, and it should be {_cost}."
# No if inside an if
_function = next(n for n in _ast.walk(_ast.parse(_source)) if isinstance(n, _ast.FunctionDef) and n.name == "shipping")
def _depth(node, level=0):
    here = level + isinstance(node, _ast.If)
    kids = [_depth(k, here) for k in (node.body if isinstance(node, _ast.If) else _ast.iter_child_nodes(node))]
    if isinstance(node, _ast.If):
        only = len(node.orelse) == 1 and isinstance(node.orelse[0], _ast.If)
        kids += [_depth(k, level if only and _source.splitlines()[k.lineno - 1].strip().startswith("elif") else here) for k in node.orelse]
    return max([here, *kids])
assert _depth(_function) <= 1, "There's still an `if` inside an `if` (or inside an `else`)."
```
```wrong
def shipping(country, total):
    if country == "NL":
        if total >= 50:
            return 0
        return 4
    if country in ("BE", "DE"):
        return 8
    return 20
```
:::

::: exercise no-magic "Numbers with a name"
Give the three numbers in `wage` a name, in capitals, at the top: `HOURS_PER_WEEK`, `OVERTIME_FACTOR` and `TAX`. Then change the overtime factor to 2, in one place.

```starter
def wage(hours, rate):
    normal = min(hours, 40) * rate
    overtime = max(hours - 40, 0) * rate * 1.5
    return (normal + overtime) * (1 - 0.3)

print(wage(45, 10))
```
hint: Which number occurs twice?
```solution
HOURS_PER_WEEK = 40
OVERTIME_FACTOR = 2
TAX = 0.3

def wage(hours, rate):
    normal = min(hours, HOURS_PER_WEEK) * rate
    overtime = max(hours - HOURS_PER_WEEK, 0) * rate * OVERTIME_FACTOR
    return (normal + overtime) * (1 - TAX)

print(wage(45, 10))
```

```tests
# The names and values
assert (HOURS_PER_WEEK, OVERTIME_FACTOR, TAX) == (40, 2, 0.3), f"They're {(HOURS_PER_WEEK, OVERTIME_FACTOR, TAX)}."
# The wage
assert abs(wage(45, 10) - 350) < 1e-6 and abs(wage(40, 10) - 280) < 1e-6, f"wage(45, 10) gives {wage(45, 10)}."
# They're really used
HOURS_PER_WEEK = 36
assert abs(wage(40, 10) - (360 + 80) * 0.7) < 1e-6, "If HOURS_PER_WEEK changes, the wage should change with it."
TAX = 0
assert abs(wage(36, 10) - 360) < 1e-6, "If TAX changes, the wage should change with it."
```
```wrong
HOURS_PER_WEEK = 40
OVERTIME_FACTOR = 2
TAX = 0.3

def wage(hours, rate):
    normal = min(hours, HOURS_PER_WEEK) * rate
    overtime = max(hours - 40, 0) * rate * OVERTIME_FACTOR
    return (normal + overtime) * (1 - TAX)
```
:::

::: exercise split-function "One function, one job"
`process` does three things: it reads lines, calculates, and makes a text. Split it into `parse(lines)`, which gives a list of `(name, points)` pairs, `best(scores)`, which gives the pair with the most points, and `message(name, points)`. Keep `process(lines)`, which uses the three.

```starter
def process(lines):
    n = ""
    p = -1
    for line in lines:
        parts = line.split(",")
        if len(parts) == 2 and int(parts[1]) > p:
            n = parts[0].strip()
            p = int(parts[1])
    return "The winner is " + n + " with " + str(p) + " points"

print(process(["Ana, 12", "Bo, 15", "oops"]))
```
hint: `parse` skips the lines that don't have two parts.
hint: `best(scores)` can use `max` with a `key`.
```solution
def parse(lines):
    pairs = [line.split(",") for line in lines]
    return [(pair[0].strip(), int(pair[1])) for pair in pairs if len(pair) == 2]

def best(scores):
    return max(scores, key=lambda score: score[1])

def message(name, points):
    return f"The winner is {name} with {points} points"

def process(lines):
    return message(*best(parse(lines)))

print(process(["Ana, 12", "Bo, 15", "oops"]))
```

```tests
# The whole thing still works
assert process(["Ana, 12", "Bo, 15", "oops"]) == "The winner is Bo with 15 points", f"I got {process(['Ana, 12', 'Bo, 15', 'oops'])!r}."
# parse
assert [tuple(_p) for _p in parse(["Ana, 12", "oops", "Bo,3"])] == [("Ana", 12), ("Bo", 3)], f"parse gives {parse(['Ana, 12', 'oops', 'Bo,3'])}."
# best, and with the same points the first one
assert tuple(best([("a", 1), ("b", 9), ("c", 9)])) == ("b", 9), f"best gives {best([('a', 1), ('b', 9), ('c', 9)])}."
# message
assert message("Cleo", 7) == "The winner is Cleo with 7 points"
```
```wrong
def parse(lines):
    return [tuple(line.split(",")) for line in lines if "," in line]

def best(scores):
    return max(scores, key=lambda score: score[1])

def message(name, points):
    return f"The winner is {name} with {points} points"

def process(lines):
    return message(*best(parse(lines)))
```
:::

## Quiz

```quiz
? Which name is the best one for a list with the ages of customers?
- `data` :: Everything is data.
- `list1` :: That says nothing about what's in it.
+ `customer_ages` :: You know what you have in your hands.

? What's the most useful comment?
- `# add 1 to i`, next to `i += 1` :: You can see that.
+ `# the supplier counts from 1, we count from 0` :: It says *why*, and the code can't tell you that.
- `# changed by Bo on 3 May` :: Git knows that.

? What do you need before you start refactoring?
- A new version of Python :: It has nothing to do with that.
+ Tests that pass :: They tell you at once if you break something.
- Permission to delete everything :: Refactoring goes in small steps.
```
