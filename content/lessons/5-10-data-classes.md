---
id: 5.10
title: Data classes
summary: Classes that mostly hold data, without writing the same methods again and again.
before: classes (lessons 5.1 to 5.3) and type hints (lesson 5.9)
related: 3.4, 5.1, 5.3, 5.9, 10.4
source: GE093 | Python documentation | Python Software Foundation | library, dataclasses | https://docs.python.org/3/library/dataclasses.html
source: GE010 | Architecture Patterns with Python | Harry Percival and Bob Gregory | chapter 1, Domain Modeling (value objects) | https://www.cosmicpython.com/book/chapter_01_domain_model.html
source: GE017 | Building Skills in Object-Oriented Design, V4 | Steven F. Lott | Foundations | https://slott56.github.io/building-skills-oo-design-book/build/html/starting/foundation.html
---

## What it is and when to use it

Many classes start the same way: an `__init__` that copies its arguments into `self`, a `__repr__` that shows them, an `__eq__` that compares them. That's twenty lines for three pieces of data. A **data class** writes them for you. You only list the names and the types.

Use one when a class is mainly a bundle of data: a point, a product, a row from a file, the settings of a program. You can still add methods of your own.

How does it compare?

- a **dictionary**: quick, but a typing mistake in a key only shows up when the program runs, and your editor can't help
- a **tuple**: small, but who remembers what `person[2]` was?
- a **data class**: names, types, a clear text when you print it, and comparing works

## The syntax

```syntax
from dataclasses import dataclass, field

@dataclass
class Product:
    name: str
    price: float
    amount: int = 1
    tags: list[str] = field(default_factory=list)

tea = Product("tea", 2.5)
---
@dataclass :: Goes above the class. It reads the lines below, and makes the methods.
name: str :: A **field**. Here the type hint is required: without it, it isn't a field.
amount: int = 1 :: A field with a default. Fields with a default come last.
field(default_factory=list) :: For a default that can change, such as a list. It makes a new one for every object.
Product("tea", 2.5) :: `__init__` is there already, with the fields in the order you wrote them.
```

### Options

| You write | You get |
|---|---|
| `@dataclass(frozen=True)` | objects that can't be changed, and that work in a set |
| `@dataclass(order=True)` | `<` and sorting, field by field |
| `@dataclass(kw_only=True)` | all arguments need their name |
| `@dataclass(slots=True)` | less memory, and no other attributes than the fields |

You can combine them: `@dataclass(frozen=True, order=True)`.

## Examples

### What you get for free

```python "Three lines, a complete class"
from dataclasses import dataclass

@dataclass
class Point:
    x: int
    y: int = 0

a = Point(3, 4)
print(a)
print(a == Point(3, 4), a == Point(3))
a.x += 10
print(a.x)
```
```output
Point(x=3, y=4)
True False
13
```

### Your own methods

```python "Data with a bit of behaviour"
from dataclasses import dataclass, field

@dataclass
class Basket:
    owner: str
    items: dict[str, float] = field(default_factory=dict)

    def add(self, name: str, price: float) -> None:
        self.items[name] = price

    @property
    def total(self) -> float:
        return sum(self.items.values())

basket = Basket("Ana")
basket.add("tea", 2.5)
basket.add("cake", 18)
print(basket.total)
print(basket)
print(Basket("Bo").items)
```
```output
20.5
Basket(owner='Ana', items={'tea': 2.5, 'cake': 18})
{}
```

### It can't be changed

```python "Frozen"
from dataclasses import dataclass, replace

@dataclass(frozen=True, order=True)
class Version:
    major: int
    minor: int

current = Version(1, 9)
print(replace(current, minor=10))
print(sorted([Version(2, 0), Version(1, 10), current]))
print({current: "stable"}[Version(1, 9)])

try:
    current.minor = 10
except AttributeError as problem:
    print(type(problem).__name__, problem)
```
```output
Version(major=1, minor=10)
[Version(major=1, minor=9), Version(major=1, minor=10), Version(major=2, minor=0)]
stable
FrozenInstanceError cannot assign to field 'minor'
```

`replace` makes a copy with something changed. Frozen objects are safe to share, and safe as a key in a dictionary, because they stay equal to themselves. If something is only a value, such as an amount, a date or a place, `frozen=True` is a good habit.

### A realistic one: rows from a file, checked

```python "From text to objects"
import csv
from dataclasses import asdict, dataclass

@dataclass
class Booking:
    name: str
    guests: int
    vegetarian: bool = False

    def __post_init__(self):
        if self.guests < 1:
            raise ValueError(f"{self.name}: guests must be 1 or more")

    @classmethod
    def from_row(cls, row: dict[str, str]) -> "Booking":
        return cls(row["name"], int(row["guests"]), row["veg"] == "yes")

lines = ["name,guests,veg", "Ana,2,yes", "Bo,0,no", "Cleo,4,no"]
bookings = []
for row in csv.DictReader(lines):
    try:
        bookings.append(Booking.from_row(row))
    except ValueError as problem:
        print("Skipped:", problem)

print(sum(booking.guests for booking in bookings), "guests")
print(asdict(bookings[0]))
```
```output
Skipped: Bo: guests must be 1 or more
6 guests
{'name': 'Ana', 'guests': 2, 'vegetarian': True}
```

The `__init__` that you get calls `__post_init__` at the end, if you've written one. That's the place for checks. `asdict` makes a dictionary, which you can save as JSON. A data class doesn't check the types by itself. `Booking("Ana", "two")` only fails here because `"two" < 1` isn't possible.

In a class, its own name goes between quotes as a hint, as in `-> "Booking"`. From Python 3.14 on you can leave the quotes out.

> **Try this:** write the bookings to a JSON file, and load them again with `Booking(**data)`.

## Common mistakes

### A list as default

```python wrong "Python refuses"
from dataclasses import dataclass

@dataclass
class Team:
    name: str
    members: list[str] = []
```
```output
Traceback (most recent call last):
  File "main.py", line 3, in <module>
    @dataclass
     ^^^^^^^^^
  (lines inside Python's libraries left out)
ValueError: mutable default <class 'list'> for field members is not allowed: use default_factory
```

All teams would share one list, the trap from [[5.2|lesson 5.2]]. A data class protects you against it. Write `field(default_factory=list)`.

### Forgetting the type

```python wrong "It isn't a field"
from dataclasses import dataclass

@dataclass
class Point:
    x: int
    y = 0

print(Point(3))
print(Point(3, 4))
```
```output
Point(x=3)
Traceback (most recent call last):
  File "main.py", line 9, in <module>
    print(Point(3, 4))
          ~~~~~^^^^^^
TypeError: Point.__init__() takes 2 positional arguments but 3 were given
```

`y = 0` without a type is an ordinary class attribute. Write `y: int = 0`.

### A default too early

```python wrong "Who gets which argument?"
from dataclasses import dataclass

@dataclass
class Person:
    age: int = 0
    name: str
```
```output
Traceback (most recent call last):
  File "main.py", line 3, in <module>
    @dataclass
     ^^^^^^^^^
  (lines inside Python's libraries left out)
TypeError: non-default argument 'name' follows default argument 'age'
```

It's the same rule as for functions: first what's required, then what has a default. Change the order, or use `kw_only=True`.

## Exercises

::: exercise make-book "A book in five lines"
Make a data class `Book` with `title` (text), `pages` (whole number) and `read` (true or false, `False` by default).

```starter
from dataclasses import dataclass

class Book:
    pass
```
hint: Put `@dataclass` above the class.
hint: `title: str`, and so on. The last one gets `= False`.
```solution
from dataclasses import dataclass

@dataclass
class Book:
    title: str
    pages: int
    read: bool = False

print(Book("Dune", 600))
```

```tests
# It shows its data
assert repr(Book("Dune", 600)) == "Book(title='Dune', pages=600, read=False)", f"I got {Book('Dune', 600)!r}."
# Two equal books are equal
assert Book("a", 1) == Book("a", 1) and Book("a", 1) != Book("a", 1, True)
# The types are right
import inspect as _i
assert _i.get_annotations(Book) == {"title": str, "pages": int, "read": bool}, f"The hints are {_i.get_annotations(Book)}."
```
```wrong
from dataclasses import dataclass

@dataclass
class Book:
    title: str
    pages: int
    read = False
```
:::

::: exercise frozen-place "A place on the map"
Make a frozen data class `Place` with `x` and `y`, both whole numbers. It has a method `moved(dx, dy)` that returns a **new** place. Then `{Place(0, 0)}` must work too.

```starter
from dataclasses import dataclass

@dataclass
class Place:
    x: int
    y: int

print(Place(1, 2))
```
hint: `@dataclass(frozen=True)`
hint: `moved` returns `Place(self.x + dx, self.y + dy)`.
```solution
from dataclasses import dataclass

@dataclass(frozen=True)
class Place:
    x: int
    y: int

    def moved(self, dx, dy):
        return Place(self.x + dx, self.y + dy)

print(Place(1, 2).moved(3, 0))
```

```tests
# Moving gives a new place
_p = Place(1, 2)
assert _p.moved(3, -1) == Place(4, 1), f"moved(3, -1) gives {_p.moved(3, -1)}."
assert _p == Place(1, 2), "The first place should stay where it was."
# It's frozen
try:
    _p.x = 9
except AttributeError:
    pass
else:
    assert False, "place.x = 9 should give an error."
# It works in a set
assert len({Place(0, 0), Place(0, 0)}) == 1
```
```wrong
from dataclasses import dataclass

@dataclass
class Place:
    x: int
    y: int

    def moved(self, dx, dy):
        return Place(self.x + dx, self.y + dy)
```
:::

::: exercise recipe "A recipe with a list"
Make a data class `Recipe` with `name`, `minutes` (30 by default) and `steps`, a list that starts empty. If `minutes` is below 1, making it raises a `ValueError`. The method `add(step)` adds a step and returns nothing.

```starter
from dataclasses import dataclass, field

@dataclass
class Recipe:
    name: str

print(Recipe("soup"))
```
hint: `steps: list[str] = field(default_factory=list)`
hint: Put the check in `__post_init__(self)`.
```solution
from dataclasses import dataclass, field

@dataclass
class Recipe:
    name: str
    minutes: int = 30
    steps: list[str] = field(default_factory=list)

    def __post_init__(self):
        if self.minutes < 1:
            raise ValueError("minutes must be 1 or more")

    def add(self, step):
        self.steps.append(step)

soup = Recipe("soup")
soup.add("boil water")
print(soup)
```

```tests
# The defaults
_a, _b = Recipe("soup"), Recipe("cake", 60)
assert (_a.minutes, _a.steps, _b.minutes) == (30, [], 60), f"I got {_a} and {_b}."
# Each recipe has its own steps
_a.add("boil")
assert _a.steps == ["boil"] and _b.steps == [], f"After adding a step to the first one: {_a.steps} and {_b.steps}."
# Impossible times are refused
try:
    Recipe("air", 0)
except ValueError:
    pass
else:
    assert False, "Recipe('air', 0) should give a ValueError."
```
```wrong
from dataclasses import dataclass, field

@dataclass
class Recipe:
    name: str
    minutes: int = 30
    steps: list[str] = field(default_factory=list)

    def add(self, step):
        self.steps.append(step)
```
:::

## Quiz

```quiz
? What does this print?
| from dataclasses import dataclass
|
| @dataclass
| class Size:
|     w: int
|     h: int = 2
|
| print(Size(5) == Size(5, 2))
+ `True` :: A data class compares all the fields.
- `False` :: That's how an ordinary class without `__eq__` behaves.
- `Size(w=5, h=2)` :: That's what you'd see if you printed one.

? How do you give every object its own empty list?
- `items: list = []` :: A data class refuses that.
+ `items: list = field(default_factory=list)` :: `list` is called again for every new object.
- `items: list` :: Then you have to pass a list each time.

? What does `frozen=True` do?
- It makes the class faster :: That's not what it's for.
+ The fields can't be changed after making the object :: And it can be used in a set or as a key.
- Nobody can inherit from it :: You still can.
```
