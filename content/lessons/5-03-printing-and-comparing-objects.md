---
id: 5.3
title: Printing and comparing objects
summary: Give your objects a clear text, and decide when two of them are equal.
before: classes and objects (lessons 5.1 and 5.2), sets and dictionaries
related: 3.6, 5.1, 5.8, 5.10, 7.8
source: GE093 | Python documentation | Python Software Foundation | language reference, section 3.3.1, Basic customization | https://docs.python.org/3/reference/datamodel.html#basic-customization
source: GE142 | Think Python, 3rd edition | Allen B. Downey | chapter 15, Classes and Methods | https://allendowney.github.io/ThinkPython/chap15.html
source: GE013 | Beyond the Basic Stuff with Python | Al Sweigart | chapter 17, Pythonic OOP | https://inventwithpython.com/beyond/chapter17.html
---

## What it is and when to use it

Print an object of your own, and you see something like `<__main__.Point object at 0x000001F3>`. Compare two objects with the same data, and Python says they're different. Python can't know what you mean, unless you tell it.

You do that with **special methods**. Their names have two underscores on each side, and Python calls them at the right moment. You already know one: `__init__`.

- `__repr__`: the text for programmers. Write this one for nearly every class. It makes looking for mistakes much easier.
- `__str__`: the text for users.
- `__eq__`: what `==` does.

## The syntax

```syntax
class Point:
    def __init__(self, x, y):
        self.x, self.y = x, y

    def __repr__(self):
        return f"Point({self.x!r}, {self.y!r})"

    def __eq__(self, other):
        if not isinstance(other, Point):
            return NotImplemented
        return (self.x, self.y) == (other.x, other.y)

    def __hash__(self):
        return hash((self.x, self.y))
---
def __repr__(self): :: Returns a text. Best is the code that would make this object again.
!r :: Uses the `repr` of the value, so that text gets its quotes.
def __eq__(self, other): :: Runs for `self == other`.
return NotImplemented :: Means: I don't know how to compare with that. Python then says they're not equal.
def __hash__(self): :: Needed if you want to put the objects in a set, or use them as keys.
```

### Who calls what?

| You write | Python calls |
|---|---|
| `print(p)`, `str(p)`, `f"{p}"` | `__str__`, or `__repr__` if there's none |
| `repr(p)`, `f"{p!r}"`, `>>> p` | `__repr__` |
| `print([p])` | `__repr__`, also for what's inside a list |
| `p == q`, `p != q`, `p in items` | `__eq__` |
| `{p}`, `d[p]` | `__hash__`, and then `__eq__` |

## Examples

### A useful text

```python "Without, and with"
class Plain:
    def __init__(self, x, y):
        self.x, self.y = x, y

class Point:
    def __init__(self, x, y):
        self.x, self.y = x, y

    def __repr__(self):
        return f"Point({self.x!r}, {self.y!r})"

print(str(Plain(2, 3))[:26])
print(Point(2, 3))
print([Point(0, 0), Point(2, 3)])
```
```output
<__main__.Plain object at 
Point(2, 3)
[Point(0, 0), Point(2, 3)]
```

### Two texts for two readers

```python "For users and for programmers"
class Money:
    def __init__(self, amount, currency):
        self.amount, self.currency = amount, currency

    def __str__(self):
        return f"{self.amount:.2f} {self.currency}"

    def __repr__(self):
        return f"Money({self.amount!r}, {self.currency!r})"

price = Money(3.5, "EUR")
print(price)
print(f"That's {price}, please.")
print([price])
```
```output
3.50 EUR
That's 3.50 EUR, please.
[Money(3.5, 'EUR')]
```

If you write only one, write `__repr__`. `print` uses it too.

### When are two the same?

```python "Same place, same point"
class Point:
    def __init__(self, x, y):
        self.x, self.y = x, y

    def __eq__(self, other):
        if not isinstance(other, Point):
            return NotImplemented
        return (self.x, self.y) == (other.x, other.y)

a, b = Point(1, 2), Point(1, 2)
print(a == b, a is b)
print(a != Point(9, 9))
print(a == "a point")
print(b in [Point(5, 5), Point(1, 2)])
```
```output
True False
True
False
True
```

`is` still asks if it's one and the same object ([[3.6|lesson 3.6]]). You can't change that.

### A realistic one: guests without doubles

```python "One person, two spellings"
class Guest:
    def __init__(self, name, email):
        self.name, self.email = name, email

    def _key(self):
        return self.email.strip().lower()

    def __eq__(self, other):
        if not isinstance(other, Guest):
            return NotImplemented
        return self._key() == other._key()

    def __hash__(self):
        return hash(self._key())

    def __repr__(self):
        return f"Guest({self.name!r}, {self.email!r})"

answers = [
    Guest("Ana", "ana@example.com"),
    Guest("Bo", "bo@example.com"),
    Guest("Ana M.", "Ana@Example.com "),
]
guests = set(answers)
print(len(answers), "answers from", len(guests), "guests")
print(Guest("?", "BO@example.com") in guests)
```
```output
3 answers from 2 guests
True
```

You decide what "the same" means. Here it's the address, without looking at capitals. `__eq__` and `__hash__` must use the same data, so a small helper method `_key` does it for both.

> **Try this:** make a dictionary with guests as keys and the number of answers as values.

## Common mistakes

### Printing instead of returning

```python wrong "It must give a text back"
class Dog:
    def __str__(self):
        print("a dog")

print(Dog())
```
```output
a dog
Traceback (most recent call last):
  File "main.py", line 5, in <module>
    print(Dog())
    ~~~~~^^^^^^^
TypeError: __str__ returned non-string (type NoneType)
```

`__str__` and `__repr__` must **return** a string. Python does the printing.

### Equal, but not in a set

```python wrong "Unhashable"
class Point:
    def __init__(self, x):
        self.x = x

    def __eq__(self, other):
        return self.x == other.x

print(len({Point(1), Point(1)}))
```
```output
Traceback (most recent call last):
  File "main.py", line 8, in <module>
    print(len({Point(1), Point(1)}))
              ^^^^^^^^^^^^^^^^^^^^
TypeError: cannot use 'Point' as a set element (unhashable type: 'Point')
```

When you write `__eq__`, Python takes `__hash__` away. Otherwise equal objects could end up in different places in a set. Add a `__hash__` that uses the same data as `__eq__`.

Do this only if that data never changes. If `x` changes while the point is in a set, the set can't find it any more.

### Comparing with something else entirely

```python wrong "It has no x"
class Point:
    def __init__(self, x):
        self.x = x

    def __eq__(self, other):
        return self.x == other.x

print(Point(1) == None)
```
```output
Traceback (most recent call last):
  File "main.py", line 8, in <module>
    print(Point(1) == None)
          ^^^^^^^^^^^^^^^^
  File "main.py", line 6, in __eq__
    return self.x == other.x
                     ^^^^^^^
AttributeError: 'NoneType' object has no attribute 'x'
```

Check the type first, and return `NotImplemented` if it doesn't fit:

```python fixed "Check the type first"
class Point:
    def __init__(self, x):
        self.x = x

    def __eq__(self, other):
        if not isinstance(other, Point):
            return NotImplemented
        return self.x == other.x

print(Point(1) == None, Point(1) == Point(1))
```
```output
False True
```

You write `NotImplemented` without quotes and without `raise`. It's a special value, not an error.

## Exercises

::: exercise repr-book "A clear text"
Give `Book` a `__repr__`, so that `print(Book("Dune", 1965))` shows `Book('Dune', 1965)`.

```starter
class Book:
    def __init__(self, title, year):
        self.title = title
        self.year = year

print(Book("Dune", 1965))
```
hint: `!r` in an f-string puts the quotes around the title.
```solution
class Book:
    def __init__(self, title, year):
        self.title = title
        self.year = year

    def __repr__(self):
        return f"Book({self.title!r}, {self.year!r})"

print(Book("Dune", 1965))
```

```tests
# It looks like the code that makes it
assert repr(Book("Dune", 1965)) == "Book('Dune', 1965)", f"I got {repr(Book('Dune', 1965))}."
# Also with an apostrophe in the title
assert repr(Book("Emma's", 1)) == "Book(\"Emma's\", 1)", f"I got {repr(Book(chr(69) + 'mma' + chr(39) + 's', 1))}. Use !r instead of typing the quotes."
```
```wrong
class Book:
    def __init__(self, title, year):
        self.title = title
        self.year = year

    def __repr__(self):
        return f"Book('{self.title}', {self.year})"
```
:::

::: exercise equal-cards "The same card"
Two cards are equal if they have the same rank and suit. Write `__eq__` and `__hash__`, so that cards work in a set too.

```starter
class Card:
    def __init__(self, rank, suit):
        self.rank = rank
        self.suit = suit

print(Card("A", "hearts") == Card("A", "hearts"))
```
hint: Compare tuples: `(self.rank, self.suit) == (other.rank, other.suit)`.
hint: `hash((self.rank, self.suit))` uses the same data.
```solution
class Card:
    def __init__(self, rank, suit):
        self.rank = rank
        self.suit = suit

    def __eq__(self, other):
        if not isinstance(other, Card):
            return NotImplemented
        return (self.rank, self.suit) == (other.rank, other.suit)

    def __hash__(self):
        return hash((self.rank, self.suit))

print(Card("A", "hearts") == Card("A", "hearts"))
```

```tests
# Same rank and suit
assert Card("A", "hearts") == Card("A", "hearts")
# Another suit is another card
assert Card("A", "hearts") != Card("A", "spades"), "Cards of different suits aren't equal."
# Comparing with something else gives no error
assert (Card("A", "hearts") == "A") is False, "A card isn't equal to a string."
# A set keeps one
assert len({Card("A", "hearts"), Card("A", "hearts"), Card("K", "hearts")}) == 2, "Two different cards should be left in the set."
```
```wrong
class Card:
    def __init__(self, rank, suit):
        self.rank = rank
        self.suit = suit

    def __eq__(self, other):
        return self.rank == other.rank

    def __hash__(self):
        return hash(self.rank)
```
:::

::: exercise two-texts "A clock for two readers"
Give `Time` a `__str__` that shows `07:05`, and a `__repr__` that shows `Time(7, 5)`.

```starter
class Time:
    def __init__(self, hour, minute):
        self.hour = hour
        self.minute = minute

print(Time(7, 5))
print([Time(7, 5)])
```
hint: `f"{number:02}"` writes 5 as `05`.
```solution
class Time:
    def __init__(self, hour, minute):
        self.hour = hour
        self.minute = minute

    def __str__(self):
        return f"{self.hour:02}:{self.minute:02}"

    def __repr__(self):
        return f"Time({self.hour!r}, {self.minute!r})"

print(Time(7, 5))
print([Time(7, 5)])
```

```tests
# For the user
assert str(Time(7, 5)) == "07:05" and str(Time(23, 59)) == "23:59", f"str gives {str(Time(7, 5))!r}."
# For the programmer
assert repr(Time(7, 5)) == "Time(7, 5)", f"repr gives {repr(Time(7, 5))!r}."
```
```wrong
class Time:
    def __init__(self, hour, minute):
        self.hour = hour
        self.minute = minute

    def __repr__(self):
        return f"{self.hour:02}:{self.minute:02}"
```
:::

## Quiz

```quiz
? What does this print?
| class Cat:
|     def __repr__(self):
|         return "Cat!"
|
| print(Cat(), [Cat()])
+ `Cat! [Cat!]` :: Without a `__str__`, `print` uses `__repr__` too.
- `Cat!` :: The list is printed as well.
- `Cat [Cat]` :: Python shows exactly the text you return.

? You wrote `__eq__`, and now your objects don't work in a set. What's missing?
- `__set__` :: That's something else, for descriptors.
+ `__hash__` :: A set needs it to find its items.
- `__str__` :: That's only the text.

? What should `__eq__` do if the other thing is of another type?
- Raise an error :: Then `x == None` would stop your program.
- Return `True` :: Then everything would be equal.
+ Return `NotImplemented` :: Python then tries it the other way around, and finally says `False`.
```
