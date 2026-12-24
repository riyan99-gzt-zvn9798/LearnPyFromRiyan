---
id: 5.11
title: Enumerations
summary: A fixed list of choices, with names instead of loose texts or numbers.
before: classes (lesson 5.1) and data classes (lesson 5.10)
related: 2.2, 3.12, 5.10
source: GE093 | Python documentation | Python Software Foundation | Enum guide | https://docs.python.org/3/howto/enum.html
---

## What it is and when to use it

An order is new, paid, or sent. A traffic light is red, orange or green. You could use texts for that: `status = "paid"`. But then `"Paid"` and `"payed"` are possible too, and nobody notices.

An **enumeration**, or enum, is a class with a fixed list of members. There's no fourth traffic light. A typing mistake gives an error at once, and your editor can show you the choices.

You'd use one whenever a value can only be one of a few things that you know beforehand.

## The syntax

```syntax
from enum import Enum, auto

class Status(Enum):
    NEW = "new"
    PAID = "paid"
    SENT = auto()

status = Status.PAID
---
class Status(Enum): :: Inherit from `Enum`. That's what makes it special.
NEW = "new" :: A **member**: a name in capitals, and a value of your choice.
auto() :: For when you don't care about the value. Python picks a number.
Status.PAID :: That's how you use one.
```

```values "With a member in your hand"
from enum import Enum
class Status(Enum):
    NEW = "new"
    PAID = "paid"
---
Status.PAID.name :: 'PAID' :: its name
Status.PAID.value :: 'paid' :: its value
Status("paid") is Status.PAID :: True :: from a value to the member
Status["PAID"] is Status.PAID :: True :: from a name to the member
Status("payed") :: ValueError :: no such value
len(Status) :: 2 :: how many there are
Status.PAID == "paid" :: False :: a member isn't its value
[s.name for s in Status] :: ['NEW', 'PAID'] :: you can loop over them
```

There's exactly one of each member. So you can compare them with `is` or with `==`.

## Examples

### Choices with names

```python "What comes next?"
from enum import Enum

class Light(Enum):
    RED = 30
    GREEN = 25
    ORANGE = 5

def after(light):
    match light:
        case Light.RED:
            return Light.GREEN
        case Light.GREEN:
            return Light.ORANGE
        case Light.ORANGE:
            return Light.RED

light = Light.RED
for _ in range(4):
    print(f"{light.name} for {light.value} seconds")
    light = after(light)
```
```output
RED for 30 seconds
GREEN for 25 seconds
ORANGE for 5 seconds
RED for 30 seconds
```

An enum works well with `match` ([[3.12|lesson 3.12]]), because the names have a dot in them.

### Read it from a file or a form

```python "From text to a member"
from enum import Enum

class Size(Enum):
    SMALL = "S"
    MEDIUM = "M"
    LARGE = "L"

for text in ["M", "XL"]:
    try:
        size = Size(text)
        print(text, "->", size)
    except ValueError as problem:
        print(problem)

print("Choose from:", ", ".join(size.value for size in Size))
```
```output
M -> Size.MEDIUM
'XL' is not a valid Size
Choose from: S, M, L
```

Texts come in at the edge of your program. Turn them into members right there. After that, everything inside works with values that are certainly right.

### A member that's also a text

```python "StrEnum"
import json
from enum import StrEnum, auto

class Level(StrEnum):
    LOW = auto()
    HIGH = auto()

print(Level.HIGH)
print(Level.HIGH == "high")
print(json.dumps({"level": Level.HIGH}))
```
```output
high
True
{"level": "high"}
```

With `StrEnum`, the members are texts too, and `auto()` gives the name in small letters. That's handy for JSON. There's also `IntEnum`, for numbers.

### A realistic one: rights that go together

```python "Several at once, with Flag"
from enum import Flag, auto

class Right(Flag):
    READ = auto()
    WRITE = auto()
    DELETE = auto()
    EDITOR = READ | WRITE

ana = Right.EDITOR
print(ana)
print(Right.WRITE in ana, Right.DELETE in ana)

ana |= Right.DELETE
print([right.name for right in ana])

ana &= ~Right.WRITE
print([right.name for right in ana])
```
```output
Right.EDITOR
True False
['READ', 'WRITE', 'DELETE']
['READ', 'DELETE']
```

An ordinary enum is *one* of the choices. A `Flag` can be several at the same time. You put them together with `|`, take one out with `& ~`, and check with `in`. A set of members, `{Right.READ, Right.WRITE}`, does the same job, and may be easier to read.

> **Try this:** add a class method `from_role(text)` to `Right`, so that `"editor"` gives `Right.EDITOR`.

## Common mistakes

### Comparing with the text

```python wrong "Never true"
from enum import Enum

class Status(Enum):
    PAID = "paid"

status = Status.PAID
if status == "paid":
    print("Send it")
else:
    print("Wait")
```
```output
Wait
```

A member isn't equal to its value. Write `status == Status.PAID`, or use `StrEnum`.

### Adding or changing a member later

```python wrong "It's fixed"
from enum import Enum

class Status(Enum):
    NEW = 1

Status.NEW = 2
```
```output
Traceback (most recent call last):
  File "main.py", line 6, in <module>
    Status.NEW = 2
    ^^^^^^^^^^
  (lines inside Python's libraries left out)
AttributeError: cannot reassign member 'NEW'
```

That's the whole idea of an enum. If your list of choices changes while the program runs, such as a list of customers, use a list or a set.

### Two names for one value

```python wrong "Where's the third one?"
from enum import Enum

class Shape(Enum):
    SQUARE = 4
    CIRCLE = 0
    RECTANGLE = 4

print([shape.name for shape in Shape])
print(Shape.RECTANGLE)
```
```output
['SQUARE', 'CIRCLE']
Shape.SQUARE
```

With the same value, the second name becomes another name for the first. Use `auto()`, or put `@enum.unique` above the class. Then Python gives an error instead.

## Exercises

::: exercise weekday "Is it the weekend?"
Make an enum `Day` with the members `MON` to `SUN`, with the values 1 to 7. Write `is_weekend(day)`, which is `True` for Saturday and Sunday.

```starter
from enum import Enum

class Day(Enum):
    MON = 1
    TUE = 2

def is_weekend(day):
    return False
```
hint: `day in (Day.SAT, Day.SUN)`
```solution
from enum import Enum

class Day(Enum):
    MON = 1
    TUE = 2
    WED = 3
    THU = 4
    FRI = 5
    SAT = 6
    SUN = 7

def is_weekend(day):
    return day in (Day.SAT, Day.SUN)

print(is_weekend(Day.FRI), is_weekend(Day.SAT))
```

```tests
# Seven days
assert [_d.name for _d in Day] == ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"], f"The days are {[_d.name for _d in Day]}."
assert [_d.value for _d in Day] == [1, 2, 3, 4, 5, 6, 7]
# The weekend
assert [_d.name for _d in Day if is_weekend(_d)] == ["SAT", "SUN"], f"The weekend is {[_d.name for _d in Day if is_weekend(_d)]}."
```
```wrong
from enum import Enum

class Day(Enum):
    MON = 1
    TUE = 2
    WED = 3
    THU = 4
    FRI = 5
    SAT = 6
    SUN = 7

def is_weekend(day):
    return day.value >= 5
```
:::

::: exercise parse-colour "From text, with a clear error"
Write `parse(text)`. It turns a text into a `Colour`, whatever the capitals or the spaces around it. For something else, raise a `ValueError` with the message `choose from: red, green, blue`.

```starter
from enum import Enum

class Colour(Enum):
    RED = "red"
    GREEN = "green"
    BLUE = "blue"

def parse(text):
    return Colour(text)

print(parse("red"))
```
hint: Clean the text first: `text.strip().lower()`.
hint: Make the message out of the enum: `", ".join(colour.value for colour in Colour)`.
```solution
from enum import Enum

class Colour(Enum):
    RED = "red"
    GREEN = "green"
    BLUE = "blue"

def parse(text):
    try:
        return Colour(text.strip().lower())
    except ValueError:
        choices = ", ".join(colour.value for colour in Colour)
        raise ValueError(f"choose from: {choices}") from None

print(parse(" Red "))
```
`from None` leaves out the first error, because it wouldn't tell the user anything new.

```tests
# Capitals and spaces don't matter
try:
    _got = parse(" Red ")
except ValueError:
    raise AssertionError("' Red ' should give Colour.RED.") from None
assert _got is Colour.RED and parse("BLUE") is Colour.BLUE
# Another text gives the message
try:
    parse("pink")
except ValueError as _problem:
    assert str(_problem) == "choose from: red, green, blue", f"The message is {str(_problem)!r}."
else:
    assert False, "'pink' should give a ValueError."
```
```wrong
from enum import Enum

class Colour(Enum):
    RED = "red"
    GREEN = "green"
    BLUE = "blue"

def parse(text):
    return Colour(text.strip().lower())
```
:::

::: exercise order-status "Only the right steps"
An order goes from `NEW` to `PAID`, and from `PAID` to `SENT`. Write the data class `Order` with a field `status`, which is `Status.NEW` at first, and a method `advance()` that goes to the next status. If the order has been sent, `advance()` raises a `ValueError`.

```starter
from dataclasses import dataclass
from enum import Enum

class Status(Enum):
    NEW = 1
    PAID = 2
    SENT = 3

@dataclass
class Order:
    status: Status = Status.NEW

print(Order())
```
hint: The values are 1, 2 and 3, so `Status(self.status.value + 1)` is the next one.
hint: What does `Status(4)` do by itself?
```solution
from dataclasses import dataclass
from enum import Enum

class Status(Enum):
    NEW = 1
    PAID = 2
    SENT = 3

@dataclass
class Order:
    status: Status = Status.NEW

    def advance(self):
        if self.status is Status.SENT:
            raise ValueError("the order has been sent already")
        self.status = Status(self.status.value + 1)

order = Order()
order.advance()
print(order)
```

```tests
# From NEW to PAID to SENT
_o = Order()
assert _o.status is Status.NEW
_o.advance()
assert _o.status is Status.PAID, f"After one step it's {_o.status}."
_o.advance()
assert _o.status is Status.SENT, f"After two steps it's {_o.status}."
# And no further
try:
    _o.advance()
except ValueError:
    pass
else:
    assert False, f"After a third step it's {_o.status}, but there should be a ValueError."
```
```wrong
from dataclasses import dataclass
from enum import Enum

class Status(Enum):
    NEW = 1
    PAID = 2
    SENT = 3

@dataclass
class Order:
    status: Status = Status.NEW

    def advance(self):
        self.status = Status(min(3, self.status.value + 1))
```
:::

## Quiz

```quiz
? What does this print?
| from enum import Enum
|
| class Pet(Enum):
|     CAT = "meow"
|     DOG = "woof"
|
| print(Pet("woof").name)
- `woof` :: That's the value. `.name` gives the name.
+ `DOG` :: From the value to the member, and then its name.
- `Pet.DOG` :: That's what `print(Pet.DOG)` shows.

? Why is `Status.PAID` better than `"paid"`?
- It takes less memory :: That hardly matters.
+ A typing mistake gives an error at once :: `Status.PIAD` doesn't exist, but `"piad"` is a fine text.
- You can add new ones later :: You can't, and that's the point.

? When do you use `Flag`?
- If there are more than ten members :: The number doesn't matter.
+ If something can be several of them at the same time :: Such as reading and writing.
- If the values are numbers :: An ordinary `Enum` can have numbers too.
```
