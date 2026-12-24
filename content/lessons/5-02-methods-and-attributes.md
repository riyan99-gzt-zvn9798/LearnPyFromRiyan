---
id: 5.2
title: Methods and attributes
summary: What belongs to one object, and what do all objects of the class share?
before: classes and objects (lesson 5.1) and references (lesson 3.6)
related: 3.6, 5.1, 5.5, 6.9
source: GE093 | Python documentation | Python Software Foundation | tutorial, sections 9.3.5 and 9.4 | https://docs.python.org/3/tutorial/classes.html#class-and-instance-variables
source: GE142 | Think Python, 3rd edition | Allen B. Downey | chapter 17, Inheritance (class variables) | https://allendowney.github.io/ThinkPython/chap17.html
source: GE013 | Beyond the Basic Stuff with Python | Al Sweigart | chapter 15, Object-Oriented Programming and Classes | https://inventwithpython.com/beyond/chapter15.html
---

## What it is and when to use it

An attribute can live in two places:

- In the **object**. Each one has its own. The name of a player, the balance of an account. You make these with `self.name = ...`, usually in `__init__`.
- In the **class**. There's one, and all the objects share it. The tax rate, the highest number of players. You write these directly under `class`, outside the methods.

When you ask for `ana.name`, Python looks in the object first, and then in the class. That's also how it finds methods: they're in the class.

Use a class attribute for a constant that belongs to the class, or for a default value. If you put a list there by mistake, every object uses the same list. That's one of the best known traps in Python, and you'll see it below.

## The syntax

```syntax
class Ticket:
    tax = 0.2

    def __init__(self, price):
        self.price = price

    def total(self):
        return self.price * (1 + self.tax)
---
tax = 0.2 :: A **class attribute**. One value for all tickets.
self.price = price :: An **instance attribute**. Every ticket has its own.
self.tax :: Not in the object? Then Python looks in the class.
```

```values "Where is it?"
class Ticket:
    tax = 0.2
    def __init__(self, price):
        self.price = price

t = Ticket(10)
---
t.price :: 10 :: from the object
t.tax :: 0.2 :: from the class
Ticket.tax :: 0.2 :: the class itself has it too
vars(t) :: {'price': 10} :: only what's in the object
hasattr(t, "price") :: True :: is there an attribute with this name?
getattr(t, "colour", "none") :: 'none' :: read by name, with a default
Ticket.price :: AttributeError :: the class has no price, only the tickets do
```

*Instance* is another word for an object of a class. `t` is an instance of `Ticket`.

## See it happen

```visual "The shared list"
class Bag:
    items = []

a = Bag()
b = Bag()
a.items.append("map")
b.items = ["key"]
---
- The list is made once, together with the class.
- The first bag. It's empty: it has no attribute of its own.
- The second one is the same.
- `a.items` isn't in `a`, so Python takes the list of the class. Now every bag has a map.
- An assignment is different: it gives `b` an attribute of its own. The class doesn't change.
```

## Examples

### One value for everyone

```python "Change it in one place"
class Ticket:
    tax = 0.2

    def __init__(self, price):
        self.price = price

    def total(self):
        return round(self.price * (1 + self.tax), 2)

a, b = Ticket(10), Ticket(20)
print(a.total(), b.total())

Ticket.tax = 0.25
print(a.total(), b.total())

b.tax = 0
print(a.total(), b.total())
print(vars(a), vars(b))
```
```output
12.0 24.0
12.5 25.0
12.5 20
{'price': 10} {'price': 20, 'tax': 0}
```

`b.tax = 0` doesn't change the class. It gives `b` an attribute of its own, and from then on Python finds that one first.

### Count the objects

```python "A number for everyone"
class Order:
    count = 0

    def __init__(self, product):
        Order.count += 1
        self.number = Order.count
        self.product = product

first, second = Order("tea"), Order("cake")
print(first.number, second.number, Order.count)
```
```output
1 2 2
```

Here you have to write `Order.count += 1`, with the name of the class. `self.count += 1` would read the 0 from the class and store the 1 in the object.

### Methods are attributes too

```python "Keep a method for later"
class Lamp:
    def __init__(self):
        self.on = False

    def switch(self):
        self.on = not self.on

lamp = Lamp()
press = lamp.switch        # no brackets: this is the method itself
press()
print(lamp.on)
press()
press()
print(lamp.on)
```
```output
True
True
```

`press` remembers which lamp it belongs to. You can hand such a method to another function, such as a button in a window that has to call something.

### A realistic one: chess pieces and constants

```python "Constants in the class"
class Piece:
    VALUES = {"pawn": 1, "knight": 3, "bishop": 3, "rook": 5, "queen": 9, "king": 0}

    def __init__(self, kind, colour):
        if kind not in self.VALUES:
            raise ValueError(f"unknown piece: {kind}")
        self.kind = kind
        self.colour = colour

    def value(self):
        return self.VALUES[self.kind]

board = [Piece("queen", "white"), Piece("rook", "black"), Piece("pawn", "white"), Piece("knight", "black")]
for colour in ["white", "black"]:
    print(colour, sum(piece.value() for piece in board if piece.colour == colour))
```
```output
white 10
black 8
```

Nobody changes `VALUES`, so it's fine that all pieces share it. Capitals tell the reader: this is a constant.

> **Try this:** what does `Piece.VALUES["pawn"]` give, without any piece on the board?

## Common mistakes

### A list in the class

```python wrong "Everyone has the same friends"
class Person:
    friends = []

    def __init__(self, name):
        self.name = name

ana, bo = Person("Ana"), Person("Bo")
ana.friends.append("Cleo")
print(bo.friends)
```
```output
['Cleo']
```

There's only one list, and it's in the class. Make a new one for every object, in `__init__`:

```python fixed "A list for each"
class Person:
    def __init__(self, name):
        self.name = name
        self.friends = []

ana, bo = Person("Ana"), Person("Bo")
ana.friends.append("Cleo")
print(ana.friends, bo.friends)
```
```output
['Cleo'] []
```

### A spelling mistake makes a new attribute

```python wrong "Nothing seems to happen"
class Account:
    def __init__(self):
        self.balance = 0

account = Account()
account.balence = 100
print(account.balance)
```
```output
0
```

Python lets you add any attribute to an object, so a typing mistake isn't an error. Change data through methods, such as `account.deposit(100)`. A misspelled method does give an error.

### An attribute and a method with the same name

```python wrong "The method is gone"
class Order:
    def __init__(self):
        self.total = 0

    def total(self):
        return self.total

print(Order().total())
```
```output
Traceback (most recent call last):
  File "main.py", line 8, in <module>
    print(Order().total())
          ~~~~~~~~~~~~~^^
TypeError: 'int' object is not callable
```

Python finds the attribute in the object first, and that's the number 0. Give one of them another name.

## Exercises

::: exercise own-list "Repair the notebook"
All notebooks have the same pages. Repair the class so that each has its own.

```starter
class Notebook:
    pages = []

    def write(self, text):
        self.pages.append(text)

a, b = Notebook(), Notebook()
a.write("Hello")
print(b.pages)
```
hint: The class has no `__init__` yet.
```solution
class Notebook:
    def __init__(self):
        self.pages = []

    def write(self, text):
        self.pages.append(text)

a, b = Notebook(), Notebook()
a.write("Hello")
print(b.pages)
```

```tests
# Writing in one doesn't change the other
_a, _b = Notebook(), Notebook()
_a.write("x")
_a.write("y")
assert _a.pages == ["x", "y"], f"The first notebook has {_a.pages}."
assert _b.pages == [], f"The second notebook has {_b.pages}."
```
```wrong
class Notebook:
    pages = []

    def write(self, text):
        self.pages = [text]
```
:::

::: exercise count-robots "How many are there?"
Every `Robot` gets a serial number: `R1`, `R2` and so on, in the attribute `serial`. The class keeps count in `Robot.made`.

```starter
class Robot:
    made = 0

    def __init__(self):
        self.serial = "R1"

print(Robot().serial, Robot().serial)
```
hint: In `__init__`, add one to `Robot.made`, and then use that number.
```solution
class Robot:
    made = 0

    def __init__(self):
        Robot.made += 1
        self.serial = f"R{Robot.made}"

print(Robot().serial, Robot().serial)
```

```tests
# Every robot has the next number
_before = Robot.made
_a, _b = Robot(), Robot()
assert Robot.made == _before + 2, f"After making two more, Robot.made went from {_before} to {Robot.made}."
assert (_a.serial, _b.serial) == (f"R{_before + 1}", f"R{_before + 2}"), f"The serials are {_a.serial} and {_b.serial}."
```
```wrong
class Robot:
    made = 0

    def __init__(self):
        self.made += 1
        self.serial = f"R{self.made}"
```
:::

::: exercise default-colour "A default for everyone"
Write a class `Pen` with a class attribute `colour` that is `"blue"`. `paint(colour)` changes the colour of **one** pen. `Pen.colour = "black"` must change all the pens that weren't painted.

```starter
class Pen:
    def __init__(self):
        self.colour = "blue"

print(Pen().colour)
```
hint: Don't set `self.colour` in `__init__`. You don't even need an `__init__`.
hint: Set it only in `paint`.
```solution
class Pen:
    colour = "blue"

    def paint(self, colour):
        self.colour = colour

print(Pen().colour)
```

```tests
# A new pen is blue
_a, _b = Pen(), Pen()
assert _a.colour == "blue", f"A new pen is {_a.colour}."
# Painting changes only one
_a.paint("red")
assert (_a.colour, _b.colour) == ("red", "blue"), f"After painting the first one red, they're {_a.colour} and {_b.colour}."
# The class changes the rest
Pen.colour = "black"
_result = (_a.colour, _b.colour)
Pen.colour = "blue"
assert _result == ("red", "black"), f"After Pen.colour = 'black', they're {_result}."
```
```wrong
class Pen:
    colour = "blue"

    def __init__(self):
        self.colour = Pen.colour

    def paint(self, colour):
        self.colour = colour
```
:::

## Quiz

```quiz
? What does this print?
| class A:
|     n = 1
|
| x, y = A(), A()
| x.n = 5
| print(x.n, y.n, A.n)
- `5 5 5` :: `x.n = 5` only stores something in `x`.
+ `5 1 1` :: `x` has its own now. `y` still finds the one in the class.
- `1 1 1` :: `x` has an `n` of its own, and Python finds that first.

? Where do you put a list that every object should have for itself?
- Directly under `class` :: Then there's one list for all of them.
+ In `__init__`, as `self.items = []` :: That line runs for each object, and makes a new list each time.
- In a global variable :: That one is shared by the whole program.

? What does `vars(t)` show?
+ The attributes that are in the object itself :: Class attributes aren't in it.
- All the methods :: Those are in the class.
- The variables of the program :: That would be `vars()` without anything.
```
