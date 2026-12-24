---
id: 5.5
title: Class methods and static methods
summary: Methods that belong to the class, such as extra ways to make an object.
before: classes, and methods and attributes (lessons 5.1 and 5.2)
related: 5.1, 5.2, 5.6, 5.10
source: GE142 | Think Python, 3rd edition | Allen B. Downey | chapter 15, Classes and Methods (static methods) | https://allendowney.github.io/ThinkPython/chap15.html
source: GE093 | Python documentation | Python Software Foundation | library, classmethod() and staticmethod() | https://docs.python.org/3/library/functions.html#classmethod
---

## What it is and when to use it

An ordinary method needs an object: `fern.water()`. Sometimes you don't have one yet. You want to *make* one, from a line of text or from a file. That's a job for the class itself.

- A **class method** gets the class as its first argument, instead of an object. It's mostly used as an extra way to make objects: `Date.from_text("2026-12-24")`.
- A **static method** gets neither. It's an ordinary function that happens to live in the class, because it belongs to the subject.

You know class methods already: `dict.fromkeys(...)` and `date.fromisoformat(...)` are two of them.

## The syntax

```syntax
class Point:
    def __init__(self, x, y):
        self.x, self.y = x, y

    @classmethod
    def from_text(cls, text):
        x, y = text.split(",")
        return cls(int(x), int(y))

    @staticmethod
    def is_valid(text):
        return text.count(",") == 1

p = Point.from_text("3,4")
---
@classmethod :: The first argument is the class. You don't fill it in yourself.
cls :: The usual name for it. `class` is already taken.
return cls(int(x), int(y)) :: Makes a new object, just as `Point(3, 4)` would.
@staticmethod :: No `self` and no `cls`. Only what you give it.
Point.from_text("3,4") :: Called on the class. There's no point yet.
```

### Which one?

| The method needs ... | Use |
|---|---|
| an object and its data | an ordinary method, with `self` |
| the class, for instance to make an object | `@classmethod`, with `cls` |
| neither of them | `@staticmethod`, or a function outside the class |

## Examples

### More than one way to make it

```python "From text, or from a number"
class Duration:
    def __init__(self, minutes):
        self.minutes = minutes

    @classmethod
    def from_text(cls, text):
        hours, minutes = text.split(":")
        return cls(int(hours) * 60 + int(minutes))

    @classmethod
    def from_seconds(cls, seconds):
        return cls(seconds / 60)

    def __repr__(self):
        return f"Duration({self.minutes!r})"

print(Duration(90))
print(Duration.from_text("1:30"))
print(Duration.from_seconds(5400))
```
```output
Duration(90)
Duration(90)
Duration(90.0)
```

`__init__` stays simple: it stores what it gets. Each other form has a method with a clear name. That's better than one `__init__` that has to guess whether it got a text or a number.

### Why `cls` and not the name

```python "It works for subclasses too"
class Animal:
    def __init__(self, name):
        self.name = name

    @classmethod
    def baby_of(cls, parent):
        return cls("little " + parent.name)

class Cat(Animal):
    def speak(self):
        return f"{self.name}: meow"

kitten = Cat.baby_of(Cat("Tom"))
print(type(kitten).__name__, "-", kitten.speak())
```
```output
Cat - little Tom: meow
```

`Cat` takes over the method from `Animal` ([[5.6|the next lesson]]). Because it says `cls(...)`, you get a `Cat`. With `Animal(...)`, you'd get an animal that can't speak.

### A static method

```python "A small helper"
class Password:
    def __init__(self, text):
        if not self.is_strong(text):
            raise ValueError("too weak")
        self.text = text

    @staticmethod
    def is_strong(text):
        return len(text) >= 8 and any(c.isdigit() for c in text)

print(Password.is_strong("hello"), Password.is_strong("hello2026"))
```
```output
False True
```

You can use the check without making a password first. A function outside the class would be just as good. It's a matter of taste.

### A realistic one: read objects from a file

```given stock.csv "The file stock.csv"
name,price,amount
tea,2.50,12
cake,18.00,3
```

```python "From rows to objects"
import csv

class Product:
    def __init__(self, name, price, amount):
        self.name, self.price, self.amount = name, price, amount

    @classmethod
    def from_row(cls, row):
        return cls(row["name"], float(row["price"]), int(row["amount"]))

    @classmethod
    def load(cls, path):
        with open(path, encoding="utf-8", newline="") as file:
            return [cls.from_row(row) for row in csv.DictReader(file)]

    @property
    def worth(self):
        return self.price * self.amount

products = Product.load("stock.csv")
print([product.name for product in products])
print(sum(product.worth for product in products))
```
```output
['tea', 'cake']
84.0
```

Everything about "how do you get a product out of a file" is with the product. The rest of the program only knows `Product.load`.

> **Try this:** write a class method `free(name)` that makes a product with price 0 and amount 1.

## Common mistakes

### Calling a method on the class

```python wrong "Which dog?"
class Dog:
    def bark(self):
        return "Woof"

print(Dog.bark())
```
```output
Traceback (most recent call last):
  File "main.py", line 5, in <module>
    print(Dog.bark())
          ~~~~~~~~^^
TypeError: Dog.bark() missing 1 required positional argument: 'self'
```

`bark` is an ordinary method, so it needs a dog: `Dog().bark()`. If it really doesn't need one, make it a static method.

### Forgetting to return the object

```python wrong "It's made and thrown away"
class Point:
    def __init__(self, x):
        self.x = x

    @classmethod
    def origin(cls):
        cls(0)

print(Point.origin())
```
```output
None
```

Write `return cls(0)`.

### A class with only static methods

If a class has no data and only static methods, it isn't really a class. In Python, a module does that job: put the functions in a file `prices.py`, and write `prices.with_tax(10)`.

## Exercises

::: exercise from-hex "A colour from text"
`Colour(red, green, blue)` takes three numbers. Add a class method `from_hex(text)`, for texts such as `"#ff8000"`. Every two characters after the `#` are one number, in hexadecimal.

```starter
class Colour:
    def __init__(self, red, green, blue):
        self.red, self.green, self.blue = red, green, blue

orange = Colour(255, 128, 0)
print(orange.red, orange.green, orange.blue)
```
hint: `int("ff", 16)` gives 255.
hint: The parts are `text[1:3]`, `text[3:5]` and `text[5:7]`.
```solution
class Colour:
    def __init__(self, red, green, blue):
        self.red, self.green, self.blue = red, green, blue

    @classmethod
    def from_hex(cls, text):
        return cls(int(text[1:3], 16), int(text[3:5], 16), int(text[5:7], 16))

orange = Colour.from_hex("#ff8000")
print(orange.red, orange.green, orange.blue)
```

```tests
# Orange
_c = Colour.from_hex("#ff8000")
assert isinstance(_c, Colour), "from_hex should return a Colour."
assert (_c.red, _c.green, _c.blue) == (255, 128, 0), f"For #ff8000 I got {(_c.red, _c.green, _c.blue)}."
# It works for a subclass
class _Paint(Colour):
    pass
assert type(_Paint.from_hex("#010203")) is _Paint, "Use cls(...) instead of Colour(...)."
```
```wrong
class Colour:
    def __init__(self, red, green, blue):
        self.red, self.green, self.blue = red, green, blue

    @classmethod
    def from_hex(cls, text):
        return Colour(int(text[1:3], 16), int(text[3:5], 16), int(text[5:7], 16))
```
:::

::: exercise which-kind "Which kind of method?"
Finish the class `Egg`. `is_fresh(days)` tells if an egg of so many days old is still fresh: that's up to 28 days. It must work as `Egg.is_fresh(10)`, without an egg. `dozen()` is called on the class and returns a list of 12 new eggs of 0 days old.

```starter
class Egg:
    def __init__(self, days=0):
        self.days = days

print(Egg().days)
```
hint: `is_fresh` needs no egg and no class: `@staticmethod`.
hint: `dozen` makes eggs: `@classmethod`, and `[cls() for _ in range(12)]`.
```solution
class Egg:
    def __init__(self, days=0):
        self.days = days

    @staticmethod
    def is_fresh(days):
        return days <= 28

    @classmethod
    def dozen(cls):
        return [cls() for _ in range(12)]

print(Egg.is_fresh(10), len(Egg.dozen()))
```

```tests
# Fresh or not
assert Egg.is_fresh(10) is True and Egg.is_fresh(28) is True and Egg.is_fresh(29) is False, "Up to and including 28 days is fresh."
# It works on an egg as well
assert Egg(5).is_fresh(40) is False, "Is there a @staticmethod line above it?"
# Twelve different eggs
_eggs = Egg.dozen()
assert len(_eggs) == 12 and all(isinstance(_e, Egg) for _e in _eggs), "dozen() should give a list of 12 eggs."
assert len({id(_e) for _e in _eggs}) == 12, "It's the same egg twelve times."
```
```wrong
class Egg:
    def __init__(self, days=0):
        self.days = days

    @staticmethod
    def is_fresh(days):
        return days <= 28

    @classmethod
    def dozen(cls):
        return [cls()] * 12
```
:::

::: exercise save-and-load "There and back"
A `Player` can be saved as a dictionary. Write the method `to_dict()`, and the class method `from_dict(data)` that makes the same player again.

```starter
class Player:
    def __init__(self, name, level=1, items=None):
        self.name = name
        self.level = level
        self.items = items if items is not None else []

print(Player("Ana", 3, ["map"]).name)
```
hint: `to_dict` returns `{"name": self.name, ...}`.
hint: In `from_dict`, `cls(**data)` passes the keys as argument names.
```solution
class Player:
    def __init__(self, name, level=1, items=None):
        self.name = name
        self.level = level
        self.items = items if items is not None else []

    def to_dict(self):
        return {"name": self.name, "level": self.level, "items": list(self.items)}

    @classmethod
    def from_dict(cls, data):
        return cls(data["name"], data["level"], list(data["items"]))

print(Player.from_dict(Player("Ana", 3, ["map"]).to_dict()).items)
```
`list(...)` makes a copy, so the dictionary and the player don't share one list.

```tests
# To a dictionary
_p = Player("Ana", 3, ["map"])
assert _p.to_dict() == {"name": "Ana", "level": 3, "items": ["map"]}, f"to_dict gives {_p.to_dict()}."
# And back
_q = Player.from_dict(_p.to_dict())
assert isinstance(_q, Player) and (_q.name, _q.level, _q.items) == ("Ana", 3, ["map"]), "from_dict should give the same player."
# The new player has a list of its own
_q.items.append("key")
assert _p.items == ["map"], "Changing the items of the copy changed the first player too."
```
```wrong
class Player:
    def __init__(self, name, level=1, items=None):
        self.name = name
        self.level = level
        self.items = items if items is not None else []

    def to_dict(self):
        return {"name": self.name, "level": self.level, "items": self.items}

    @classmethod
    def from_dict(cls, data):
        return cls(**data)
```
:::

## Quiz

```quiz
? What's the first argument of a class method?
- The object :: That's an ordinary method.
+ The class :: By habit it's called `cls`.
- Nothing :: That's a static method.

? What does this print?
| class Coin:
|     def __init__(self, value):
|         self.value = value
|     @classmethod
|     def half(cls, coin):
|         return cls(coin.value / 2)
|
| print(Coin.half(Coin(2)).value)
- `2` :: `half` makes a new coin with half the value.
+ `1.0` :: `2 / 2` is a float.
- `Coin` :: The last part is `.value`.

? What's a good reason for `Date.from_text("24/12/2026")` instead of one `__init__` that understands everything?
- It's faster :: That's not the point.
+ The name says what goes in, and `__init__` stays simple :: Nothing has to be guessed.
- `__init__` can't take text :: It can.
```
