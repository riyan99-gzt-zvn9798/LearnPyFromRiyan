---
id: 5.1
title: Classes and objects
summary: Keep data and the functions that work with it together, in a type of your own.
before: functions, dictionaries and handling errors
related: 3.5, 3.8, 5.2, 5.3, 5.10
source: GE013 | Beyond the Basic Stuff with Python | Al Sweigart | chapter 15, Object-Oriented Programming and Classes | https://inventwithpython.com/beyond/chapter15.html
source: GE142 | Think Python, 3rd edition | Allen B. Downey | chapter 15, Classes and Methods | https://allendowney.github.io/ThinkPython/chap15.html
source: GE093 | Python documentation | Python Software Foundation | tutorial, chapter 9, Classes | https://docs.python.org/3/tutorial/classes.html
---

## What it is and when to use it

You've been using objects all along. A string is an object. It holds data (the letters), and it has methods that work with that data (`upper`, `split`). With a **class** you make a type of your own, such as `Account` or `Player`, with its own data and its own methods.

A class is a plan. An **object** is something made after that plan. One class `Account` can make a thousand accounts, each with its own balance.

When does a class help?

- When several pieces of data belong together, and several functions keep passing them around. `deposit(account, 50)`, `withdraw(account, 20)` and `report(account)` are asking to become one class.
- When something has a **state** that changes: a game, a shopping basket, a connection.

And when doesn't it? If there's only one function, write a function. If there's only data, a dictionary or a data class ([[5.10|lesson 5.10]]) is enough. You can write good programs without a single class of your own.

## The syntax

```syntax
class Account:
    def __init__(self, owner, balance=0):
        self.owner = owner
        self.balance = balance

    def deposit(self, amount):
        self.balance += amount

savings = Account("Ana", 100)
savings.deposit(50)
print(savings.balance)
---
class Account: :: Starts the plan. Class names begin with a capital.
def __init__(self, owner, balance=0): :: Runs by itself for every new object, to fill it. Two underscores on each side.
self :: The object it's about. Python fills it in, you don't.
self.owner = owner :: Stores the value in the object. That's an **attribute**.
def deposit(self, amount): :: A function inside a class is a **method**.
Account("Ana", 100) :: Makes an object. The arguments go to `__init__`.
savings.deposit(50) :: Calls the method. `self` is now `savings`, and `amount` is 50.
savings.balance :: Reads an attribute. No brackets.
```

`savings.deposit(50)` is short for `Account.deposit(savings, 50)`. That's all there is to `self`: it's the thing in front of the dot.

## See it happen

```visual "Two objects of one class"
class Cup:
    def __init__(self, drink):
        self.drink = drink
        self.sips = 3
    def sip(self):
        self.sips -= 1

a = Cup("tea")
b = Cup("cola")
a.sip()
---
- The class is only a plan. There are no cups yet.
- `Cup("tea")` makes an empty object, and calls `__init__` with it. Inside, it's called `self`.
- The first attribute is stored in the object.
- And the second one.
- `__init__` is finished, and the new object gets the name `a`.
- For `Cup("cola")` it all happens again, with a new object.
- This `self` is another object than before.
- So each cup gets its own number of sips.
- Two objects, one plan.
- `a.sip()`: now `self` is the same object as `a`.
- One sip less, and only in this cup.
- `b` still has three.
```

## Examples

### Before and after

```python "The same thing, two ways"
# With a dictionary and separate functions
player = {"name": "Ana", "points": 0}

def add_points(player, points):
    player["points"] += points

add_points(player, 10)
print(player["name"], player["points"])


# With a class
class Player:
    def __init__(self, name):
        self.name = name
        self.points = 0

    def add_points(self, points):
        self.points += points

player = Player("Ana")
player.add_points(10)
print(player.name, player.points)
```
```output
Ana 10
Ana 10
```

The second one is longer to make, and easier to use. You can't forget `points`, because `__init__` always sets it. And the functions that belong to a player are found on the player.

### A method that guards the data

```python "An account that says no"
class Account:
    """A simple bank account."""

    def __init__(self, owner, balance=0):
        self.owner = owner
        self.balance = balance

    def deposit(self, amount):
        self.balance += amount

    def withdraw(self, amount):
        if amount > self.balance:
            raise ValueError(f"{self.owner} has only {self.balance}")
        self.balance -= amount

savings = Account("Ana", 100)
savings.deposit(50)
savings.withdraw(30)
print(savings.balance)

try:
    savings.withdraw(500)
except ValueError as problem:
    print("Refused:", problem)
```
```output
120
Refused: Ana has only 120
```

The rule is in one place. Everyone who uses `withdraw` gets it for free.

### Objects in a list

```python "Many of the same kind"
class Task:
    def __init__(self, title, minutes):
        self.title = title
        self.minutes = minutes
        self.done = False

    def finish(self):
        self.done = True

tasks = [Task("Shop", 40), Task("Cook", 60), Task("Rest", 30)]
tasks[0].finish()

todo = [task for task in tasks if not task.done]
print([task.title for task in todo])
print(sum(task.minutes for task in todo), "minutes to go")
```
```output
['Cook', 'Rest']
90 minutes to go
```

### A realistic one: a shopping basket

```python "A basket with a discount"
class Basket:
    def __init__(self):
        self.lines = []

    def add(self, name, price, amount=1):
        self.lines.append((name, price, amount))

    def total(self):
        return sum(price * amount for name, price, amount in self.lines)

    def to_pay(self):
        total = self.total()
        return total * 0.9 if total >= 50 else total

    def receipt(self):
        rows = [f"{amount} x {name:<8}{price * amount:>7.2f}" for name, price, amount in self.lines]
        rows.append(f"{'To pay':<12}{self.to_pay():>7.2f}")
        return "\n".join(rows)

basket = Basket()
basket.add("coffee", 12.5, 2)
basket.add("teapot", 32)
print(basket.receipt())
```
```output
2 x coffee    25.00
1 x teapot    32.00
To pay        51.30
```

Methods can use each other: `receipt` calls `self.to_pay()`, and that one calls `self.total()`. How the lines are stored is the business of the basket. The rest of the program only uses `add` and `receipt`.

> **Try this:** add a method `remove(name)` that takes all lines with that name out of the basket.

## Common mistakes

### Forgetting `self` in the definition

```python wrong "One argument too many"
class Counter:
    def __init__(self):
        self.count = 0

    def add(number):
        self.count += number

counter = Counter()
counter.add(1)
```
```output
Traceback (most recent call last):
  File "main.py", line 9, in <module>
    counter.add(1)
    ~~~~~~~~~~~^^^
TypeError: Counter.add() takes 1 positional argument but 2 were given
```

You gave one argument, and Python counts two: the object itself is always the first. Write `def add(self, number):`.

### Forgetting `self.` inside

```python wrong "A variable that disappears"
class Counter:
    def __init__(self):
        count = 0

    def add(self):
        self.count += 1

counter = Counter()
counter.add()
```
```output
Traceback (most recent call last):
  File "main.py", line 9, in <module>
    counter.add()
    ~~~~~~~~~~~^^
  File "main.py", line 6, in add
    self.count += 1
    ^^^^^^^^^^
AttributeError: 'Counter' object has no attribute 'count'
```

`count = 0` makes an ordinary variable in the function, which is gone when `__init__` ends. Only `self.count` stays with the object:

```python fixed "Stored in the object"
class Counter:
    def __init__(self):
        self.count = 0

    def add(self):
        self.count += 1

counter = Counter()
counter.add()
print(counter.count)
```
```output
1
```

### Forgetting the brackets

```python wrong "The plan instead of the thing"
class Counter:
    def __init__(self):
        self.count = 0

counter = Counter
print(counter.count)
```
```output
Traceback (most recent call last):
  File "main.py", line 6, in <module>
    print(counter.count)
          ^^^^^^^^^^^^^
AttributeError: type object 'Counter' has no attribute 'count'
```

`Counter` is the class, and `Counter()` makes an object. Without the brackets, `counter` is only another name for the class.

### `init` with one underscore too few

`def _init_(self)` is a method like any other, and Python never calls it by itself. It must be two underscores on both sides: `__init__`.

## Exercises

::: exercise make-plant "Your first class"
Make a class `Plant`. `Plant("fern")` gives a plant with a `kind`, and a `height` of 10. The method `water()` makes it 2 higher.

```starter
class Plant:
    pass

fern = Plant()
```
hint: You need `__init__(self, kind)`, with two lines that start with `self.`.
hint: `water(self)` does `self.height += 2`.
```solution
class Plant:
    def __init__(self, kind):
        self.kind = kind
        self.height = 10

    def water(self):
        self.height += 2

fern = Plant("fern")
fern.water()
print(fern.kind, fern.height)
```

```tests
# A new plant has a kind and a height
_plant = Plant("rose")
assert _plant.kind == "rose" and _plant.height == 10, f"The kind is {_plant.kind!r}, and the height {_plant.height!r}."
# It grows
_plant.water()
_plant.water()
assert _plant.height == 14, f"After watering twice, the height is {_plant.height}."
# Another plant doesn't grow along
assert Plant("moss").height == 10
```
```wrong
class Plant:
    def __init__(self, kind):
        self.kind = kind
        self.height = 10

    def water(self):
        self.height = 12
```
:::

::: exercise thermostat "A thermostat"
Make a class `Thermostat`. It starts at 20 degrees. `warmer()` and `colder()` change `degrees` by one, but never above 25 or below 15.

```starter
class Thermostat:
    def __init__(self):
        self.degrees = 20

t = Thermostat()
print(t.degrees)
```
hint: In `warmer`, check `if self.degrees < 25:` first.
hint: Or use `min(25, self.degrees + 1)`.
```solution
class Thermostat:
    def __init__(self):
        self.degrees = 20

    def warmer(self):
        self.degrees = min(25, self.degrees + 1)

    def colder(self):
        self.degrees = max(15, self.degrees - 1)

t = Thermostat()
t.warmer()
print(t.degrees)
```

```tests
# One up, one down
_t = Thermostat()
_t.warmer()
assert _t.degrees == 21, f"After warmer() it's {_t.degrees}."
_t.colder()
_t.colder()
assert _t.degrees == 19, f"After colder() twice it's {_t.degrees}."
# Not above 25
for _ in range(20):
    _t.warmer()
assert _t.degrees == 25, f"After many times warmer() it's {_t.degrees}."
# Not below 15
for _ in range(20):
    _t.colder()
assert _t.degrees == 15, f"After many times colder() it's {_t.degrees}."
```
```wrong
class Thermostat:
    def __init__(self):
        self.degrees = 20

    def warmer(self):
        if self.degrees <= 25:
            self.degrees += 1

    def colder(self):
        if self.degrees >= 15:
            self.degrees -= 1
```
:::

::: exercise from-dict-to-class "From a dictionary to a class"
This code keeps a song list in a dictionary. Make a class `Playlist` of it, so that this works: `Playlist("Party")`, `add(song, seconds)`, `length()` (all the seconds together) and `longest()` (the name of the longest song).

```starter
playlist = {"name": "Party", "songs": []}

def add(playlist, song, seconds):
    playlist["songs"].append((song, seconds))

def length(playlist):
    return sum(seconds for song, seconds in playlist["songs"])

add(playlist, "One", 200)
print(length(playlist))
```
hint: In `__init__`, make `self.name` and an empty list `self.songs`.
hint: For `longest`, use `max(self.songs, key=lambda pair: pair[1])[0]`.
```solution
class Playlist:
    def __init__(self, name):
        self.name = name
        self.songs = []

    def add(self, song, seconds):
        self.songs.append((song, seconds))

    def length(self):
        return sum(seconds for song, seconds in self.songs)

    def longest(self):
        return max(self.songs, key=lambda pair: pair[1])[0]

party = Playlist("Party")
party.add("One", 200)
party.add("Two", 260)
print(party.length(), party.longest())
```

```tests
# Two songs
_list = Playlist("Rest")
_list.add("Zzz", 100)
_list.add("Aaa", 250)
assert _list.name == "Rest", f"The name is {_list.name!r}."
assert _list.length() == 350, f"The length is {_list.length()}."
# The longest one
assert _list.longest() == "Aaa", f"longest() gives {_list.longest()!r}."
# A new list is empty
assert Playlist("New").length() == 0, "A second playlist should start without songs."
```
```wrong
class Playlist:
    songs = []

    def __init__(self, name):
        self.name = name

    def add(self, song, seconds):
        self.songs.append((song, seconds))

    def length(self):
        return sum(seconds for song, seconds in self.songs)

    def longest(self):
        return max(self.songs)[0]
```
:::

## Quiz

```quiz
? What does this print?
| class Box:
|     def __init__(self, size):
|         self.size = size
|
| a = Box(3)
| b = Box(5)
| a.size = 4
| print(a.size, b.size)
- `4 4` :: Each object has its own `size`.
+ `4 5` :: Only `a` was changed.
- `3 5` :: You can change an attribute from outside, as here.

? When does `__init__` run?
- When Python reads the class :: Then it's only defined.
+ Every time an object is made :: `Box(3)` calls it with `size` = 3.
- When you call `box.__init__()` yourself :: You could, but you never have to.

? What is `self` in `fern.water()`?
- The class `Plant` :: It's one plant, not the plan.
+ The object `fern` :: What's in front of the dot.
- The function `water` :: That's what is called.

? You have one function that calculates the area of a circle. Should it be a class?
- Yes, everything should be a class :: Python doesn't ask for that.
+ No, a function is enough :: There's no data to keep between calls.
- Yes, because it has a radius :: That's just an argument.
```
