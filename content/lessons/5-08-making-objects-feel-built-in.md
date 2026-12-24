---
id: 5.8
title: Making objects feel built in
summary: Let your own objects work with `len`, `in`, `+`, `<`, square brackets and `for`.
before: printing and comparing objects (lesson 5.3)
related: 5.3, 5.7, 6.1, 6.7
source: GE142 | Think Python, 3rd edition | Allen B. Downey | chapter 15.7, Operator overloading | https://allendowney.github.io/ThinkPython/chap15.html
source: GE013 | Beyond the Basic Stuff with Python | Al Sweigart | chapter 17, Python's Dunder Methods | https://inventwithpython.com/beyond/chapter17.html
source: GE093 | Python documentation | Python Software Foundation | language reference, sections 3.3.7 and 3.3.8 | https://docs.python.org/3/reference/datamodel.html#emulating-container-types
---

## What it is and when to use it

`len("tea")`, `3 + 4`, `"a" in "tea"`. How does Python know what `len` means for a string and for a list? It asks the object. `len(x)` calls `x.__len__()`, and `a + b` calls `a.__add__(b)`.

If your class has these methods, your objects work the same way. A playlist has a length. Two amounts of money can be added. A new programmer who uses your class already knows how, because it behaves like everything else in Python.

Do it when the meaning is obvious. `money + money` is clear. What `player + player` does is anybody's guess, so give that one a method with a name.

These methods are called special methods, or **dunder** methods, after *double underscore*.

## The syntax

```syntax
class Playlist:
    def __init__(self, songs):
        self.songs = list(songs)

    def __len__(self):
        return len(self.songs)

    def __contains__(self, song):
        return song in self.songs

    def __getitem__(self, position):
        return self.songs[position]

    def __add__(self, other):
        return Playlist(self.songs + other.songs)
---
def __len__(self): :: For `len(playlist)`. Must give a whole number.
def __contains__(self, song): :: For `song in playlist`.
def __getitem__(self, position): :: For `playlist[0]`. It gets what's between the square brackets.
def __add__(self, other): :: For `a + b`. `other` is what's on the right. Return a **new** object.
```

### The most useful ones

| You write | Python calls |
|---|---|
| `len(a)` | `a.__len__()` |
| `x in a` | `a.__contains__(x)` |
| `a[k]` | `a.__getitem__(k)` |
| `a[k] = v` | `a.__setitem__(k, v)` |
| `for x in a` | `a.__iter__()` |
| `a + b`, `a - b`, `a * b` | `__add__`, `__sub__`, `__mul__` |
| `a < b`, `sorted(...)` | `a.__lt__(b)` |
| `if a:` | `a.__bool__()`, or else `len(a) != 0` |
| `a(1, 2)` | `a.__call__(1, 2)` |

## Examples

### A collection

```python "Length, in, and square brackets"
class Playlist:
    def __init__(self, songs):
        self.songs = list(songs)

    def __len__(self):
        return len(self.songs)

    def __contains__(self, song):
        return song in self.songs

    def __getitem__(self, position):
        return self.songs[position]

party = Playlist(["One", "Two", "Three"])
print(len(party), "Two" in party)
print(party[0], party[-1], party[:2])
for song in party:
    print("-", song)
print(bool(Playlist([])))
```
```output
3 True
One Three ['One', 'Two']
- One
- Two
- Three
False
```

You get more than you wrote. Slices work, because the list handles them. `for` works, because Python tries `[0]`, `[1]`, `[2]` until there's an `IndexError`. And an object with length 0 counts as false.

### Calculate with objects

```python "Money"
class Money:
    def __init__(self, cents):
        self.cents = cents

    def __add__(self, other):
        if not isinstance(other, Money):
            return NotImplemented
        return Money(self.cents + other.cents)

    def __mul__(self, times):
        return Money(round(self.cents * times))

    def __eq__(self, other):
        return isinstance(other, Money) and self.cents == other.cents

    def __repr__(self):
        return f"Money({self.cents})"

    def __str__(self):
        return f"{self.cents / 100:.2f}"

tea, cake = Money(250), Money(1800)
print(tea + cake, tea * 3)
print(tea + tea == tea * 2)
print(sum([tea, cake, tea], start=Money(0)))
```
```output
20.50 7.50
True
23.00
```

`sum` starts with 0, and `0 + Money(250)` doesn't work. So you give it a better start. Counting in whole cents avoids the rounding problems of floats.

### Sort them

```python "Which comes first?"
class Version:
    def __init__(self, text):
        self.parts = [int(part) for part in text.split(".")]

    def __lt__(self, other):
        return self.parts < other.parts

    def __repr__(self):
        return ".".join(str(part) for part in self.parts)

versions = [Version("1.10"), Version("1.9.2"), Version("0.8")]
print(sorted(versions))
print(max(versions))
print(Version("1.2") > Version("1.1"))
```
```output
[0.8, 1.9.2, 1.10]
1.10
True
```

`sorted`, `min` and `max` only need `__lt__`. For `a > b`, Python turns it around and tries `b < a`. If you need `<=` and `>=` as well, put `@functools.total_ordering` above the class. It makes them out of `__lt__` and `__eq__`.

### A realistic one: a grid

```python "Two numbers between the brackets"
class Grid:
    def __init__(self, width, height, empty="."):
        self.width, self.height = width, height
        self.rows = [[empty] * width for _ in range(height)]

    def __getitem__(self, place):
        x, y = place
        return self.rows[y][x]

    def __setitem__(self, place, value):
        x, y = place
        self.rows[y][x] = value

    def __contains__(self, place):
        x, y = place
        return 0 <= x < self.width and 0 <= y < self.height

    def __str__(self):
        return "\n".join("".join(row) for row in self.rows)

board = Grid(4, 3)
board[1, 0] = "X"
board[3, 2] = "O"
print(board)
print(board[1, 0], (9, 9) in board)
```
```output
.X..
....
...O
X False
```

`board[1, 0]` passes the tuple `(1, 0)`. So a board game reads almost like normal language, and nobody has to think about which index is the row.

> **Try this:** let `__setitem__` raise an `IndexError` with a clear message if the place isn't on the board.

## Common mistakes

### Changing the object in `__add__`

```python wrong "The tea got more expensive"
class Money:
    def __init__(self, cents):
        self.cents = cents

    def __add__(self, other):
        self.cents += other.cents
        return self

tea, cake = Money(250), Money(1800)
total = tea + cake
print(tea.cents)
```
```output
2050
```

`3 + 4` doesn't change the 3 either. Make a new object: `return Money(self.cents + other.cents)`.

### Calling them yourself

```python wrong "It works, but nobody writes it"
songs = ["One", "Two"]
print(songs.__len__())
print(songs.__contains__("Two"))
```
```output
2
True
```

Special methods are for Python to call. You write `len(songs)` and `"Two" in songs`.

### Inventing your own

Names with two underscores on both sides belong to Python. A method `__double__` does nothing special, and a later version of Python may use that name. Call it `double`.

## Exercises

::: exercise team-len "A team with a length"
Let `len(team)` give the number of members, and let `"Ana" in team` work.

```starter
class Team:
    def __init__(self, *names):
        self.names = list(names)

team = Team("Ana", "Bo")
print(team.names)
```
hint: `__len__(self)` and `__contains__(self, name)`.
```solution
class Team:
    def __init__(self, *names):
        self.names = list(names)

    def __len__(self):
        return len(self.names)

    def __contains__(self, name):
        return name in self.names

team = Team("Ana", "Bo")
print(len(team), "Ana" in team)
```

```tests
# The length
assert hasattr(Team, "__len__"), "The class needs a __len__ method."
assert len(Team("Ana", "Bo")) == 2 and len(Team()) == 0
# in
assert hasattr(Team, "__contains__"), "The class needs a __contains__ method."
assert "Ana" in Team("Ana", "Bo") and "Cleo" not in Team("Ana", "Bo")
```
```wrong
class Team:
    def __init__(self, *names):
        self.names = list(names)

    def __len__(self):
        return 2

    def __contains__(self, name):
        return name in self.names
```
:::

::: exercise vector "Add two vectors"
Make `Vector(x, y)`. `Vector(1, 2) + Vector(3, 4)` gives a new `Vector(4, 6)`, `Vector(1, 2) * 3` gives `Vector(3, 6)`, and `==` compares both numbers.

```starter
class Vector:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __repr__(self):
        return f"Vector({self.x}, {self.y})"

print(Vector(1, 2))
```
hint: `__add__(self, other)` returns `Vector(self.x + other.x, self.y + other.y)`.
hint: `__mul__(self, number)` gets a number, not a vector.
```solution
class Vector:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __add__(self, other):
        return Vector(self.x + other.x, self.y + other.y)

    def __mul__(self, number):
        return Vector(self.x * number, self.y * number)

    def __eq__(self, other):
        if not isinstance(other, Vector):
            return NotImplemented
        return (self.x, self.y) == (other.x, other.y)

    def __repr__(self):
        return f"Vector({self.x}, {self.y})"

print(Vector(1, 2) + Vector(3, 4), Vector(1, 2) * 3)
```

```tests
# Adding
for _name in ["__add__", "__mul__"]:
    assert hasattr(Vector, _name), f"The class needs a {_name} method."
_a, _b = Vector(1, 2), Vector(3, 4)
_c = _a + _b
assert (_c.x, _c.y) == (4, 6), f"The sum is {_c}."
# The old ones didn't change
assert (_a.x, _a.y) == (1, 2), f"Adding changed the first vector to {_a}."
# Times a number
_d = _a * 3
assert (_d.x, _d.y) == (3, 6), f"Vector(1, 2) * 3 gives {_d}."
# Comparing
assert Vector(1, 2) == Vector(1, 2) and Vector(1, 2) != Vector(1, 3), "== should compare both numbers."
```
```wrong
class Vector:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __add__(self, other):
        self.x += other.x
        self.y += other.y
        return self

    def __mul__(self, number):
        return Vector(self.x * number, self.y * number)

    def __eq__(self, other):
        return (self.x, self.y) == (other.x, other.y)
```
:::

::: exercise sort-tasks "Most urgent first"
A `Task` has a `title` and a `priority` (1 is the most urgent). Write `__lt__`, so that `sorted(tasks)` puts the most urgent first. With the same priority, sort by title.

```starter
class Task:
    def __init__(self, title, priority):
        self.title = title
        self.priority = priority

tasks = [Task("Rest", 3), Task("Pay rent", 1), Task("Cook", 2)]
print([task.title for task in tasks])
```
hint: `__lt__(self, other)` answers the question: does `self` come first?
hint: Tuples are compared from left to right: `(self.priority, self.title) < (other.priority, other.title)`.
```solution
class Task:
    def __init__(self, title, priority):
        self.title = title
        self.priority = priority

    def __lt__(self, other):
        return (self.priority, self.title) < (other.priority, other.title)

tasks = [Task("Rest", 3), Task("Pay rent", 1), Task("Cook", 2)]
print([task.title for task in sorted(tasks)])
```

```tests
# By priority
assert "__lt__" in vars(Task), "The class needs a __lt__ method."
_got = [_t.title for _t in sorted([Task("Rest", 3), Task("Pay rent", 1), Task("Cook", 2)])]
assert _got == ["Pay rent", "Cook", "Rest"], f"I got {_got}."
# Then by title
_got = [_t.title for _t in sorted([Task("b", 1), Task("c", 1), Task("a", 1)])]
assert _got == ["a", "b", "c"], f"With the same priority, I got {_got}."
```
```wrong
class Task:
    def __init__(self, title, priority):
        self.title = title
        self.priority = priority

    def __lt__(self, other):
        return self.priority < other.priority
```
:::

## Quiz

```quiz
? What does this print?
| class Bag:
|     def __init__(self, n):
|         self.n = n
|     def __len__(self):
|         return self.n
|
| print("full" if Bag(0) else "empty")
- `full` :: An object counts as true, unless it has a length of 0.
+ `empty` :: Python uses `__len__`, because there's no `__bool__`.
- `0` :: The `if` chooses one of the two texts.

? What should `a + b` return for your own class?
- `a`, after changing it :: Then the calculation changes your data.
+ A new object :: `a` and `b` stay as they were.
- `None` :: Then you can't do anything with the result.

? Which method makes `sorted(items)` work?
- `__sort__` :: That one doesn't exist.
+ `__lt__` :: Sorting only asks: is this one smaller than that one?
- `__len__` :: That's for `len`.
```
