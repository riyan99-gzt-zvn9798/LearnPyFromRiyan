---
id: 6.10
title: Metaclasses and how classes are made
summary: A class is an object too. See how Python makes one, and how to step in with a small hook.
before: inheritance (lesson 5.6), decorators (lesson 6.5) and attribute lookup (lesson 6.9)
related: 5.6, 6.5, 6.9
source: GE093 | Python documentation | Python Software Foundation | language reference, section 3.3.3, Customizing class creation | https://docs.python.org/3/reference/datamodel.html#customizing-class-creation
source: GE042 | The Hitchhiker's Guide to Python | Kenneth Reitz and others | Structuring Your Project, Object-oriented programming | https://docs.python-guide.org/writing/structure/
---

## What it is and when to use it

`class Dog:` looks like a declaration, but it's a command that runs. It makes an object, the class, and gives it the name `Dog`. So you can put classes in a list, pass them to a function, and make them while the program runs.

If a class is an object, what's its type? It's `type`. The type of a class is called a **metaclass**. You could write your own, and change how classes are made.

You almost never need to. Python has two lighter tools that do nearly everything people used to write metaclasses for:

- a **class decorator**, such as `@dataclass`: changes a class after it was made
- **`__init_subclass__`**: a method in the parent that runs each time someone makes a subclass

Read this lesson to understand what frameworks such as Django do, and to know which tool to reach for first.

## The syntax

### A hook for subclasses

```syntax
class Plugin:
    known = {}

    def __init_subclass__(cls, *, name, **others):
        super().__init_subclass__(**others)
        Plugin.known[name] = cls

class CsvExport(Plugin, name="csv"):
    pass
---
def __init_subclass__(cls, *, name, **others): :: Runs when a subclass has just been made. `cls` is the new class.
super().__init_subclass__(**others) :: Lets other parents do their part. Always include it.
class CsvExport(Plugin, name="csv"): :: Arguments with a name go to the hook.
```

### Make a class without `class`

```syntax
Dog = type("Dog", (Pet,), {"sound": "woof"})
---
type( :: With three arguments, `type` makes a class.
"Dog" :: The name.
(Pet,) :: The parents, as a tuple.
{"sound": "woof"} :: What's in the class.
```

This is what a `class` statement does for you.

### A metaclass

```syntax
class Meta(type):
    def __new__(mcs, name, bases, body):
        return super().__new__(mcs, name, bases, body)

class Thing(metaclass=Meta):
    pass
---
class Meta(type): :: A metaclass inherits from `type`.
def __new__(mcs, name, bases, body): :: Makes the class. Here you can change the name, the parents, or what's in it.
class Thing(metaclass=Meta): :: Uses it. Subclasses of `Thing` get the same metaclass.
```

## Examples

### Classes are objects

```python "In a list, and made on the fly"
class Circle:
    corners = 0

class Square:
    corners = 4

for shape in [Circle, Square]:
    print(shape.__name__, shape.corners, type(shape).__name__)

names = ["Triangle", "Pentagon"]
shapes = {name: type(name, (), {"corners": corners}) for name, corners in zip(names, [3, 5])}
print(shapes["Pentagon"]().corners)
```
```output
Circle 0 type
Square 4 type
5
```

### Register every subclass

```python "Exporters that report for duty"
class Exporter:
    formats = {}

    def __init_subclass__(cls, *, format, **others):
        super().__init_subclass__(**others)
        Exporter.formats[format] = cls

class CsvExporter(Exporter, format="csv"):
    def write(self, row):
        return ",".join(row)

class TextExporter(Exporter, format="txt"):
    def write(self, row):
        return " | ".join(row)

row = ["tea", "2.50"]
for format, exporter in Exporter.formats.items():
    print(f"{format}: {exporter().write(row)}")
```
```output
csv: tea,2.50
txt: tea | 2.50
```

Nobody has to keep a list up to date. Writing the class is enough. Many plug-in systems work like this.

### Check subclasses early

```python "A rule for everyone"
class Page:
    def __init_subclass__(cls, **others):
        super().__init_subclass__(**others)
        if not getattr(cls, "title", ""):
            raise TypeError(f"{cls.__name__} needs a title")

class Home(Page):
    title = "Welcome"

print(Home.title)
try:
    class About(Page):
        pass
except TypeError as problem:
    print(problem)
```
```output
Welcome
About needs a title
```

The mistake shows up when the program starts, not when a visitor opens the page.

### A realistic one: a tiny model, as in Django

```python "Fields become columns"
class Column:
    def __init__(self, kind):
        self.kind = kind

    def __set_name__(self, owner, name):
        self.name = name

class Model:
    def __init_subclass__(cls, **others):
        super().__init_subclass__(**others)
        cls.columns = [value for value in vars(cls).values() if isinstance(value, Column)]

    def __init__(self, **values):
        for column in self.columns:
            setattr(self, column.name, values.pop(column.name, None))
        if values:
            raise TypeError(f"unknown columns: {', '.join(values)}")

    @classmethod
    def create_table(cls):
        parts = ", ".join(f"{column.name} {column.kind}" for column in cls.columns)
        return f"CREATE TABLE {cls.__name__.lower()} ({parts})"

class Book(Model):
    title = Column("TEXT")
    pages = Column("INTEGER")

print(Book.create_table())
dune = Book(title="Dune", pages=600)
print(dune.title, dune.pages)
```
```output
CREATE TABLE book (title TEXT, pages INTEGER)
Dune 600
```

You describe a book in two lines, and get an `__init__` and an SQL command. Django does this on a large scale, and does use a metaclass for it. As you see, the simple version doesn't need one.

> **Try this:** add a method `insert()` that gives the SQL command to store one book.

## Common mistakes

### A metaclass for something small

```python wrong "Hard to follow"
class Upper(type):
    def __new__(mcs, name, bases, body):
        body = {key.upper() if not key.startswith("__") else key: value for key, value in body.items()}
        return super().__new__(mcs, name, bases, body)

class Settings(metaclass=Upper):
    size = 3

print(hasattr(Settings, "size"), Settings.SIZE)
```
```output
False 3
```

It works, and whoever reads `size = 3` and then gets an error for `Settings.size` will be lost. Choose the lightest tool: first an ordinary function, then a class decorator, then `__init_subclass__`. Only if none of these can do it, a metaclass.

### Forgetting `super().__init_subclass__`

If a class has two parents that both have this hook, only the first one runs, unless it calls `super()`. It costs one line, so always write it.

### Two metaclasses at once

```python wrong "They don't mix"
from abc import ABC

class Meta(type):
    pass

class Base(metaclass=Meta):
    pass

class Both(Base, ABC):
    pass
```
```output
Traceback (most recent call last):
  File "main.py", line 9, in <module>
    class Both(Base, ABC):
        pass
TypeError: metaclass conflict: the metaclass of a derived class must be a (non-strict) subclass of the metaclasses of all its bases
```

A class has one metaclass. `ABC` brings its own, so it can't be combined with yours. It's one more reason to leave them alone.

## Exercises

::: exercise make-classes "Classes from a list"
Write `make_animals(sounds)`. It gets a dictionary such as `{"Cat": "meow"}`. It returns a dictionary with the same names, and for each a **class** with a class attribute `sound` and a method `speak()` that returns the sound.

```starter
def make_animals(sounds):
    return {}

animals = make_animals({"Cat": "meow", "Dog": "woof"})
print(animals)
```
hint: Write one ordinary class `Animal` with the method `speak`, which returns `self.sound`.
hint: `type(name, (Animal,), {"sound": sound})` makes a subclass.
```solution
class Animal:
    def speak(self):
        return self.sound

def make_animals(sounds):
    return {name: type(name, (Animal,), {"sound": sound}) for name, sound in sounds.items()}

animals = make_animals({"Cat": "meow", "Dog": "woof"})
print(animals["Cat"]().speak(), animals["Dog"].__name__)
```

```tests
# Real classes, with the right names
_a = make_animals({"Cat": "meow", "Dog": "woof"})
assert set(_a) == {"Cat", "Dog"} and all(isinstance(_c, type) for _c in _a.values()), "The values should be classes."
assert _a["Cat"].__name__ == "Cat", f"The name of the class is {_a['Cat'].__name__}."
# They speak
assert _a["Cat"]().speak() == "meow" and _a["Dog"]().speak() == "woof", "Every animal should give its own sound."
assert _a["Dog"].sound == "woof", "sound should be a class attribute."
```
```wrong
def make_animals(sounds):
    animals = {}
    for name, sound in sounds.items():
        class Animal:
            def speak(self):
                return sound
        Animal.sound = sound
        animals[name] = Animal
    return animals
```
:::

::: exercise register-commands "Commands that register themselves"
Finish `Command`, so that every subclass is stored in `Command.all`, under its class name in small letters: `class Add(Command)` goes under `"add"`. Then write `run(line)`, which finds the command by the first word, and returns the result of its method `do(*words)` with the other words. For an unknown command, return `"unknown"`.

```starter
class Command:
    all = {}

def run(line):
    return "unknown"

class Add(Command):
    def do(self, a, b):
        return int(a) + int(b)

print(run("add 2 3"))
```
hint: `def __init_subclass__(cls, **others):` and in it `Command.all[cls.__name__.lower()] = cls`.
hint: `name, *words = line.split()`
```solution
class Command:
    all = {}

    def __init_subclass__(cls, **others):
        super().__init_subclass__(**others)
        Command.all[cls.__name__.lower()] = cls

def run(line):
    name, *words = line.split()
    if name not in Command.all:
        return "unknown"
    return Command.all[name]().do(*words)

class Add(Command):
    def do(self, a, b):
        return int(a) + int(b)

print(run("add 2 3"))
```

```tests
# The command add
assert run("add 2 3") == 5, f"run('add 2 3') gives {run('add 2 3')!r}."
# A new one is found by itself
class Shout(Command):
    def do(self, *words):
        return " ".join(words).upper()
assert run("shout hey you") == "HEY YOU", f"After adding a class Shout, run('shout hey you') gives {run('shout hey you')!r}."
# An unknown one
assert run("dance") == "unknown"
```
```wrong
class Command:
    all = {}

def run(line):
    name, *words = line.split()
    if name == "add":
        return Add().do(*words)
    return "unknown"

class Add(Command):
    def do(self, a, b):
        return int(a) + int(b)
```
:::

::: exercise class-decorator "A decorator for classes"
Write a class decorator `with_repr`. It gives a class a `__repr__` that shows its name and attributes: `Point(x=1, y=2)`. Then return the class.

```starter
def with_repr(cls):
    return cls

@with_repr
class Point:
    def __init__(self, x, y):
        self.x, self.y = x, y

print(isinstance(Point(1, 2), Point))
```
hint: Define a function `show(self)` in the decorator, and store it: `cls.__repr__ = show`.
hint: `", ".join(f"{name}={value!r}" for name, value in vars(self).items())`
```solution
def with_repr(cls):
    def show(self):
        parts = ", ".join(f"{name}={value!r}" for name, value in vars(self).items())
        return f"{type(self).__name__}({parts})"

    cls.__repr__ = show
    return cls

@with_repr
class Point:
    def __init__(self, x, y):
        self.x, self.y = x, y

print(Point(1, 2))
```

```tests
# A point
assert isinstance(Point, type), "The decorator should return the class."
assert repr(Point(1, 2)) == "Point(x=1, y=2)", f"I got {Point(1, 2)!r}."
# Another class, with text in it
@with_repr
class _Cup:
    def __init__(self):
        self.drink = "tea"
assert repr(_Cup()) == "_Cup(drink='tea')", f"I got {_Cup()!r}."
```
```wrong
def with_repr(cls):
    cls.__repr__ = lambda self: f"Point(x={self.x}, y={self.y})"
    return cls

@with_repr
class Point:
    def __init__(self, x, y):
        self.x, self.y = x, y
```
:::

## Quiz

```quiz
? What does this print?
| class Dog:
|     pass
|
| print(type(Dog()).__name__, type(Dog).__name__)
- `Dog Dog` :: The type of the class itself is something else.
+ `Dog type` :: An object of `Dog` has the type `Dog`, and the class itself has the type `type`.
- `object type` :: Its type is `Dog`. `object` is the parent.

? When does `__init_subclass__` run?
- When you make an object of the subclass :: That's `__init__`.
+ When Python has just made a subclass :: So once for each `class ...(Parent):`.
- When the parent class is made :: It only runs for the children.

? You want to add something to one class. What do you try first?
- A metaclass :: That's the heaviest tool.
+ Just write it in the class, or use a class decorator :: The simplest thing that works.
- `__init_subclass__` :: That's for all the subclasses of a parent.
```
