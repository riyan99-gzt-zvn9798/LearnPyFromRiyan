---
id: 3.12
title: Matching the shape of data
summary: Use match to look at how a list or dictionary is built, and take out the parts you need.
before: match, unpacking and nested data (lessons 2.5, 3.4 and 3.8)
related: 2.5, 3.4, 3.8, 4.9, 5.7, syntax/control-flow
source: GE093 | Python documentation | Python Software Foundation | tutorial, section 4.7, match statements | https://docs.python.org/3/tutorial/controlflow.html#match-statements
source: GE093 | Python documentation | Python Software Foundation | the match statement (overview and guards) | https://docs.python.org/3/reference/compound_stmts.html#the-match-statement
---

## What it is and when to use it

In [[2.5|lesson 2.5]], `match` compared a value with a few fixed ones. It can do more than that. It can look at the **shape** of the data: "is this a list of two items, and is the first one the word `go`?" If the shape fits, it takes the parts out and names them for you.

That's helpful when data comes in several forms:

- commands with a different number of words: `quit`, `go north`, `take lamp 2`
- messages from another program, each with its own fields
- a function that accepts a number, a pair or a text

If there's only one shape, unpacking or a normal `if` is shorter.

## The syntax

### Lists and tuples

```syntax
match command.split():
    case ["quit"]:
        print("Bye")
    case ["go", place]:
        print("Going to", place)
    case ["take", *things]:
        print("Taking", things)
---
case ["quit"]: :: A list with exactly one item, and that item is `"quit"`.
case ["go", place]: :: Two items. The first must be `"go"`. The second can be anything, and gets the name `place`.
case ["take", *things]: :: `"take"`, and then any number of items, collected in a list.
```

### Dictionaries

```syntax
match message:
    case {"type": "text", "body": body}:
        print(body)
    case {"type": "image", "url": url, **rest}:
        print(url, rest)
---
{"type": "text", "body": body} :: A dictionary with these two keys, and with `"text"` as the first value. Other keys may be there too. That doesn't matter.
**rest :: Collects the other pairs.
```

### Kinds of values, and conditions

```syntax
match value:
    case int() | float():
        kind = "number"
    case [int() as x, int() as y] if x == y:
        kind = "equal pair"
    case str():
        kind = "text"
    case _:
        kind = "something else"
---
case int() | float(): :: Any whole number or decimal. The brackets are needed.
int() as x :: A whole number, and call it `x`.
if x == y :: A **guard**: the pattern must fit, and this must be true as well.
case _: :: Everything else. Put it last.
```

## Examples

### Commands with a different length

```python "A tiny adventure game"
def handle(line):
    match line.lower().split():
        case ["quit" | "exit"]:
            return "Goodbye!"
        case ["go", ("north" | "south" | "east" | "west") as direction]:
            return f"You walk {direction}."
        case ["go", other]:
            return f"I don't know the way to {other}."
        case ["take", *things] if things:
            return f"You take: {', '.join(things)}."
        case []:
            return "Say something!"
        case _:
            return "I don't understand that."

for line in ["go north", "go home", "take lamp rope", "take", "", "EXIT"]:
    print(repr(line), "->", handle(line))
```
```output
'go north' -> You walk north.
'go home' -> I don't know the way to home.
'take lamp rope' -> You take: lamp, rope.
'take' -> I don't understand that.
'' -> Say something!
'EXIT' -> Goodbye!
```

The order matters. `["go", other]` fits every direction as well, so it has to come after the line with the four real ones.

### Messages from another program

```python "Each kind has its own fields"
def show(message):
    match message:
        case {"type": "text", "from": name, "body": body}:
            print(f"{name}: {body}")
        case {"type": "photo", "from": name, "size": [width, height]}:
            print(f"{name} sent a photo of {width} by {height}")
        case {"type": kind}:
            print("Can't show this kind yet:", kind)
        case _:
            print("This isn't a message:", message)

show({"type": "text", "from": "Ana", "body": "Hi!", "time": "10:02"})
show({"type": "photo", "from": "Bo", "size": [800, 600]})
show({"type": "sticker"})
show([1, 2])
```
```output
Ana: Hi!
Bo sent a photo of 800 by 600
Can't show this kind yet: sticker
This isn't a message: [1, 2]
```

The first message has a `"time"` that no pattern mentions. That's fine: for a dictionary, only the keys you name have to be there. For a list, the length must fit exactly.

### A realistic one: accept several forms

```python "Minutes, in whatever way people write them"
def to_minutes(duration):
    """Accept 90, "1:30", (1, 30) or {"hours": 1, "minutes": 30}."""
    match duration:
        case int():
            return duration
        case str() if ":" in duration:
            hours, minutes = duration.split(":")
            return int(hours) * 60 + int(minutes)
        case (int() as hours, int() as minutes):
            return hours * 60 + minutes
        case {"hours": hours, "minutes": minutes}:
            return hours * 60 + minutes
        case _:
            return None

for value in (90, "1:30", (1, 30), {"hours": 1, "minutes": 30}, "soon"):
    print(value, "->", to_minutes(value))
```
```output
90 -> 90
1:30 -> 90
(1, 30) -> 90
{'hours': 1, 'minutes': 30} -> 90
soon -> None
```

> **Try this:** also accept `{"hours": 2}` without minutes, and `{"minutes": 45}` without hours.

## Common mistakes

### A general pattern before a special one

```python wrong "It never gets to quit"
def handle(words):
    match words:
        case [word]:
            return f"One word: {word}"
        case ["quit"]:
            return "Goodbye!"

print(handle(["quit"]))
```
```output
One word: quit
```

Python takes the first pattern that fits. Put the special ones on top:

```python fixed "Special first, general last"
def handle(words):
    match words:
        case ["quit"]:
            return "Goodbye!"
        case [word]:
            return f"One word: {word}"

print(handle(["quit"]))
```
```output
Goodbye!
```

### A type without brackets

```python wrong "This doesn't compare with int"
def kind(value):
    match value:
        case int:
            return "whole number"

print(kind("tea"))
```
```output
whole number
```

A plain name fits everything. Here it even makes a variable called `int`. With brackets, it's a question about the type:

```python fixed "Brackets make it a question"
def kind(value):
    match value:
        case int():
            return "whole number"
        case _:
            return "something else"

print(kind("tea"))
```
```output
something else
```

### Expecting a list pattern to fit a string

```python wrong "A string isn't a list of letters here"
match "hi":
    case [first, second]:
        print(first, second)
    case _:
        print("No match")
```
```output
No match
```

Although you can unpack a string, `match` treats it as one value. That's on purpose, because it prevents many mistakes. If you want the letters, make a list first:

```python fixed "Now it's a list"
match list("hi"):
    case [first, second]:
        print(first, second)
```
```output
h i
```

## Exercises

::: exercise shapes "How big is it?"
Shapes come as lists: `["circle", 2]`, `["square", 3]` or `["rectangle", 3, 4]`. Write `area(shape)` with `match`. For a circle, use `3.14 * r * r`. For anything else, return `None`.

```starter
def area(shape):
    match shape:
        case _:
            return None

print(area(["square", 3]))
print(area(["rectangle", 3, 4]))
print(area(["star", 5]))
```
hint: `case ["circle", r]:` fits a list of two that starts with `"circle"`, and names the second item.
hint: The rectangle has three items, so its pattern has three as well.
```solution
def area(shape):
    match shape:
        case ["circle", r]:
            return 3.14 * r * r
        case ["square", side]:
            return side * side
        case ["rectangle", width, height]:
            return width * height
        case _:
            return None

print(area(["square", 3]))
print(area(["rectangle", 3, 4]))
print(area(["star", 5]))
```

```tests
# Square, rectangle and circle
assert (area(["square", 3]), area(["rectangle", 3, 4]), area(["circle", 2])) == (9, 12, 12.56), f"I got {area(['square', 3])}, {area(['rectangle', 3, 4])} and {area(['circle', 2])}."
# Unknown shapes give None
assert area(["star", 5]) is None and area([]) is None and area(["square"]) is None, "Anything else should give `None`."
# You used match
assert _source.count("case ") >= 4, "Give every shape its own `case`."
```
```wrong
def area(shape):
    match shape:
        case [name, side]:
            return side * side
        case [name, width, height]:
            return width * height
        case _:
            return None
```
:::

::: exercise events "What happened?"
Write `summary(event)` for these dictionaries: `{"kind": "login", "user": ...}` gives `"Ana logged in"`, and `{"kind": "order", "user": ..., "items": [...]}` gives `"Bo ordered 2 items"`. All other events give `"unknown event"`.

```starter
def summary(event):
    match event:
        case _:
            return "unknown event"

print(summary({"kind": "login", "user": "Ana", "time": 12}))
print(summary({"kind": "order", "user": "Bo", "items": ["tea", "cup"]}))
```
hint: `case {"kind": "login", "user": name}:`
hint: For the order, give the list a name, and use its `len`.
```solution
def summary(event):
    match event:
        case {"kind": "login", "user": name}:
            return f"{name} logged in"
        case {"kind": "order", "user": name, "items": items}:
            return f"{name} ordered {len(items)} items"
        case _:
            return "unknown event"

print(summary({"kind": "login", "user": "Ana", "time": 12}))
print(summary({"kind": "order", "user": "Bo", "items": ["tea", "cup"]}))
```

```tests
# A login, also with extra fields
assert summary({"kind": "login", "user": "Ana", "time": 12}) == "Ana logged in", f"I got {summary({'kind': 'login', 'user': 'Ana', 'time': 12})!r}."
# An order
assert summary({"kind": "order", "user": "Bo", "items": ["tea", "cup"]}) == "Bo ordered 2 items", f"I got {summary({'kind': 'order', 'user': 'Bo', 'items': ['tea', 'cup']})!r}."
# Other events, or an order without items
assert summary({"kind": "party"}) == "unknown event" and summary({"kind": "order", "user": "Bo"}) == "unknown event", "Everything that doesn't fit is an unknown event."
```
```wrong
def summary(event):
    match event:
        case {"user": name, "items": items}:
            return f"{name} ordered {len(items)} items"
        case {"user": name}:
            return f"{name} logged in"
        case _:
            return "unknown event"
```
:::

::: exercise text-calculator "A calculator that reads"
Write `calculate(line)`. It gets text such as `"3 plus 4"` or `"10 minus 2"`, and returns the answer as a number. `"double 6"` gives 12. Anything else gives `None`. You can trust that the numbers are whole numbers.

```starter
def calculate(line):
    match line.split():
        case _:
            return None

print(calculate("3 plus 4"))
print(calculate("double 6"))
```
hint: After `split`, `"3 plus 4"` is a list of three strings, so the middle one must be `"plus"`.
hint: The parts are strings. Turn them into numbers with `int` before you calculate.
```solution
def calculate(line):
    match line.split():
        case [a, "plus", b]:
            return int(a) + int(b)
        case [a, "minus", b]:
            return int(a) - int(b)
        case ["double", a]:
            return int(a) * 2
        case _:
            return None

print(calculate("3 plus 4"))
print(calculate("double 6"))
```

```tests
# Plus, minus and double
assert (calculate("3 plus 4"), calculate("10 minus 2"), calculate("double 6")) == (7, 8, 12), f"I got {calculate('3 plus 4')}, {calculate('10 minus 2')} and {calculate('double 6')}."
# Everything else is None
assert calculate("hello") is None and calculate("") is None and calculate("3 times 4") is None, "What you don't understand gives `None`."
```
```wrong
def calculate(line):
    match line.split():
        case [a, "plus", b]:
            return a + b
        case [a, "minus", b]:
            return int(a) - int(b)
        case ["double", a]:
            return int(a) * 2
        case _:
            return None
```
:::

## Quiz

```quiz
? What does this print?
| match [1, 2, 3]:
|     case [a, b]:
|         print("two")
|     case [a, *b]:
|         print(b)
- `two` :: The list has three items, so the first pattern doesn't fit.
+ `[2, 3]` :: The first item is `a`, and the star takes the rest.
- `3` :: The star collects everything after the first item.

? What does this print?
| match {"a": 1, "b": 2}:
|     case {"a": x}:
|         print(x)
|     case _:
|         print("no")
+ `1` :: The key `"a"` is there. Extra keys don't matter.
- `no` :: That's how it works for lists, but not for dictionaries.
- `{'a': 1}` :: `x` is the value for the key.

? What does this print?
| match (3, 3):
|     case (x, y) if x != y:
|         print("different")
|     case (x, y):
|         print("same")
- `different` :: The shape fits, but the condition after `if` is false.
+ `same` :: The guard said no, so Python went on to the next case.
- Nothing :: The second pattern fits every pair.
```
