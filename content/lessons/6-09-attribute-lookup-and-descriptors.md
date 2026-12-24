---
id: 6.9
title: Attribute lookup and descriptors
summary: What happens at the dot in `obj.x`, and how to step in between.
before: attributes (lesson 5.2), properties (lesson 5.4) and inheritance (lesson 5.6)
related: 5.2, 5.4, 5.6, 6.10, 6.11
source: GE093 | Python documentation | Python Software Foundation | Descriptor guide | https://docs.python.org/3/howto/descriptor.html
source: GE050 | Intermediate Python | Muhammad Yasoob Ullah Khalid | chapter 10, __slots__ Magic | https://book.pythontips.com/en/latest/__slots__magic.html
source: GE093 | Python documentation | Python Software Foundation | language reference, section 3.3.2, Customizing attribute access | https://docs.python.org/3/reference/datamodel.html#customizing-attribute-access
---

## What it is and when to use it

`rex.name`: a dot and a name. Behind it, Python walks a fixed route to find the value. You know most of it: first the object, then the class, then the parents. This lesson shows the whole route, and the places where you can step in:

- `__getattr__` is called when nothing was found. Handy for passing things on to another object.
- A **descriptor** is an object in the class that decides what the dot gives. `property` is one, and methods work that way too.
- `__slots__` fixes which attributes an object can have.

You'll rarely write a descriptor yourself. A `property` is enough if it's about one attribute. But if the same check is needed for ten attributes in five classes, a descriptor saves a lot of copying. And you'll meet them in Django models and other libraries: `title = CharField(...)`.

## The syntax

### The route of obj.x

1. Is there an `x` in the class (or a parent) that's a descriptor with a `__set__`, such as a property? Then that one decides.
2. Is there an `x` in the object itself? Then that's it.
3. Is there an `x` in the class or a parent? A function becomes a method, and anything else is given as it is.
4. Does the class have a `__getattr__`? Then it's called with the name.
5. `AttributeError`.

### A descriptor

```syntax
class Positive:
    def __set_name__(self, owner, name):
        self.name = "_" + name

    def __get__(self, obj, owner=None):
        return getattr(obj, self.name)

    def __set__(self, obj, value):
        if value <= 0:
            raise ValueError(f"{self.name[1:]} must be more than 0")
        setattr(obj, self.name, value)

class Product:
    price = Positive()
---
def __set_name__(self, owner, name): :: Called once, when the class is made. It tells the descriptor under which name it's stored: `"price"`.
def __get__(self, obj, owner=None): :: For reading `product.price`. `obj` is the product.
def __set__(self, obj, value): :: For `product.price = 5`.
price = Positive() :: The descriptor goes in the class, not in `__init__`.
```

### When nothing is found

```syntax
def __getattr__(self, name):
    return getattr(self._inner, name)
---
def __getattr__(self, name): :: Only called if the normal route found nothing. It gets the name as text.
return getattr(self._inner, name) :: Here: ask another object. If you can't answer either, raise `AttributeError`.
```

## See it happen

```picture "Looking for rex.legs"
class Pet:
    legs = 4

class Dog(Pet):
    sound = "woof"

rex = Dog()
rex.name = "Rex"
a = rex.legs
rex.legs = 3
b = rex.legs
---
def draw(line, v, stack):
    if line not in (8, 9, 10, 11):
        return None
    own = dict(vars(v["rex"]))
    where = "Pet" if line == 9 else "rex" if line == 11 else None
    pic = Picture()
    y = 0
    for name, things in [("rex", own), ("Dog", {"sound": "woof"}), ("Pet", {"legs": 4})]:
        pic.text(0, y + 21, name)
        x = 50
        for key, value in things.items():
            text = f"{key}: {value}"
            pic.cell(x, y, len(text) * 9 + 14, 32, text, "good" if name == where and key == "legs" else "now" if line == 10 and name == "rex" and key == "legs" else "")
            x += len(text) * 9 + 20
        if y:
            looked = where == "Pet"
            pic.line(18, y - 24, 18, y - 2, "now" if looked else "dim", arrow=True)
        y += 62
    return pic
---
- The object has a name. The class `Dog` has a sound, and its parent `Pet` has legs.
- `rex.legs`: not in the object, not in `Dog`, but in `Pet`. The answer is 4.
- An assignment doesn't search. It simply stores something in the object.
- Now `rex.legs` is found at the first stop, so it's 3. `Pet` still says 4.
```

## Examples

### Follow the route

```python "Where does it come from?"
class Pet:
    legs = 4

    def walk(self):
        return f"walks on {self.legs}"

class Dog(Pet):
    pass

rex = Dog()
print("legs" in vars(rex), "legs" in vars(Dog), "legs" in vars(Pet))
print(rex.legs)

print(type(vars(Pet)["walk"]).__name__, "becomes a", type(rex.walk).__name__)
print(rex.walk(), "=", Pet.walk(rex))
```
```output
False False True
4
function becomes a method
walks on 4 = walks on 4
```

In the class, `walk` is an ordinary function. At the dot, it's tied to `rex`. That's how `self` gets filled in.

### Pass everything on

```python "A wrapper that logs"
class Logged:
    """Looks like the object inside, but notes down what's used."""

    def __init__(self, inner):
        self._inner = inner
        self.used = []

    def __getattr__(self, name):
        self.used.append(name)
        return getattr(self._inner, name)

words = Logged(["tea", "cake"])
words.append("pie")
print(words.count("tea"), words.index("pie"))
print(words.used)
```
```output
1 2
['append', 'count', 'index']
```

`used` and `_inner` are found the normal way, so `__getattr__` isn't called for those. Everything else goes to the list.

### Read it once

```python "cached_property"
from functools import cached_property

class Report:
    def __init__(self, numbers):
        self.numbers = numbers

    @cached_property
    def total(self):
        print("(adding up)")
        return sum(self.numbers)

report = Report([1, 2, 3])
print(report.total)
print(report.total)
print(vars(report))
```
```output
(adding up)
6
6
{'numbers': [1, 2, 3], 'total': 6}
```

This one makes good use of the route. The first time, the class does the work and stores the answer in the object under the same name. The second time, Python finds it in the object, at step 2, and never reaches the class.

### A realistic one: checks that you can reuse

```python "Fields with rules"
class Field:
    """Checks the type, and an extra rule if there is one."""

    def __init__(self, kind, rule=None, message="isn't allowed"):
        self.kind, self.rule, self.message = kind, rule, message

    def __set_name__(self, owner, name):
        self.name = name

    def __get__(self, obj, owner=None):
        if obj is None:
            return self                      # asked on the class: Product.price
        return vars(obj)[self.name]

    def __set__(self, obj, value):
        if not isinstance(value, self.kind):
            raise TypeError(f"{self.name} must be {self.kind.__name__}, not {value!r}")
        if self.rule and not self.rule(value):
            raise ValueError(f"{self.name} {self.message}: {value!r}")
        vars(obj)[self.name] = value

class Product:
    name = Field(str, lambda text: text.strip(), "can't be empty")
    amount = Field(int, lambda n: n >= 0, "can't be negative")

    def __init__(self, name, amount):
        self.name, self.amount = name, amount

tea = Product("tea", 5)
tea.amount -= 2
print(tea.amount, vars(tea))

for name, amount in [("", 1), ("cake", -1), ("pie", "two")]:
    try:
        Product(name, amount)
    except (TypeError, ValueError) as problem:
        print(problem)
```
```output
3 {'name': 'tea', 'amount': 3}
name can't be empty: ''
amount can't be negative: -1
amount must be int, not 'two'
```

With properties, this would take eight lines per attribute. Now it's one. Django and SQLAlchemy describe the columns of a database in the same way.

> **Try this:** let `Field` also accept a default value, for an attribute that hasn't been set yet.

## Common mistakes

### `__getattr__` that calls itself

```still wrong "It never gets there"
class Wrapper:
    def __getattr__(self, name):
        return getattr(self.inner, name)

Wrapper().size          # RecursionError
```

There's no `__init__`, so `self.inner` doesn't exist. Looking for it calls `__getattr__` again, which looks for `self.inner`, and so on. Make sure that everything `__getattr__` uses itself has been set.

### A descriptor in `__init__`

```python wrong "Just an ordinary value"
class Ten:
    def __get__(self, obj, owner=None):
        return 10

class Box:
    right = Ten()

    def __init__(self):
        self.wrong = Ten()

box = Box()
print(box.right, type(box.wrong).__name__)
```
```output
10 Ten
```

Descriptors only work when they're in the class.

### The value in the descriptor itself

```python wrong "One value for everyone"
class Shared:
    def __get__(self, obj, owner=None):
        return self.value

    def __set__(self, obj, value):
        self.value = value

class Cup:
    drink = Shared()

a, b = Cup(), Cup()
a.drink = "tea"
b.drink = "cola"
print(a.drink)
```
```output
cola
```

There's one descriptor for the whole class, so `self.value` is shared by all cups. Store the value in the object, as `Field` does.

### Saving memory too early

```python "Fixed attributes with __slots__"
class Point:
    __slots__ = ("x", "y")

    def __init__(self, x, y):
        self.x, self.y = x, y

p = Point(1, 2)
print(p.x, hasattr(p, "__dict__"))
try:
    p.z = 3
except AttributeError as problem:
    print(type(problem).__name__)
```
```output
1 False
AttributeError
```

With `__slots__`, an object has no dictionary of its own. That saves memory if you have a million of them, and it stops spelling mistakes. But things like `cached_property` and `vars(p)` no longer work. For a data class, write `@dataclass(slots=True)`. Don't do it for a hundred objects.

## Exercises

::: exercise default-attribute "Everything has an answer"
Make a class `Settings`. `Settings(theme="dark")` stores what you give it. Every other attribute gives `None`, instead of an error. Names that start with an underscore still give an `AttributeError`.

```starter
class Settings:
    def __init__(self, **values):
        for name, value in values.items():
            setattr(self, name, value)

s = Settings(theme="dark")
print(s.theme)
```
hint: Write `__getattr__(self, name)`. It's only called for what wasn't found.
hint: `if name.startswith("_"): raise AttributeError(name)`
```solution
class Settings:
    def __init__(self, **values):
        for name, value in values.items():
            setattr(self, name, value)

    def __getattr__(self, name):
        if name.startswith("_"):
            raise AttributeError(name)
        return None

s = Settings(theme="dark")
print(s.theme, s.size)
```

```tests
# What's there
_s = Settings(theme="dark", size=0)
assert _s.theme == "dark" and _s.size == 0
# What isn't
try:
    assert _s.colour is None
except AttributeError:
    raise AssertionError("s.colour still gives an AttributeError.") from None
# Private names
try:
    _s._secret
except AttributeError:
    pass
else:
    assert False, "_s._secret should give an AttributeError."
```
```wrong
class Settings:
    def __init__(self, **values):
        for name, value in values.items():
            setattr(self, name, value)

    def __getattr__(self, name):
        return None
```
:::

::: exercise clamp-descriptor "Between two limits"
Write a descriptor `Between(low, high)`. If a value is too low or too high, it's brought back to the limit. It must work for several attributes in one class, and each object must have its own values.

```starter
class Between:
    def __init__(self, low, high):
        self.low, self.high = low, high

class Lamp:
    brightness = Between(0, 100)

lamp = Lamp()
lamp.brightness = 150
print(lamp.brightness)
```
hint: You need `__set_name__`, `__get__` and `__set__`.
hint: Store it in the object: `vars(obj)[self.name] = max(self.low, min(self.high, value))`.
```solution
class Between:
    def __init__(self, low, high):
        self.low, self.high = low, high

    def __set_name__(self, owner, name):
        self.name = name

    def __get__(self, obj, owner=None):
        return vars(obj)[self.name]

    def __set__(self, obj, value):
        vars(obj)[self.name] = max(self.low, min(self.high, value))

class Lamp:
    brightness = Between(0, 100)

lamp = Lamp()
lamp.brightness = 150
print(lamp.brightness)
```

```tests
# The limits
class _Room:
    light = Between(0, 100)
    heat = Between(15, 25)
_a, _b = _Room(), _Room()
_a.light, _a.heat = 150, 3
assert (_a.light, _a.heat) == (100, 15), f"After light = 150 and heat = 3, I got {(_a.light, _a.heat)}."
_a.light = 40
assert _a.light == 40, "A value between the limits stays as it is."
# Every object has its own
_b.light, _b.heat = 7, 20
assert (_a.light, _a.heat, _b.light, _b.heat) == (40, 15, 7, 20), "Two rooms shouldn't share a value."
```
```wrong
class Between:
    def __init__(self, low, high):
        self.low, self.high = low, high

    def __get__(self, obj, owner=None):
        return self.value

    def __set__(self, obj, value):
        self.value = max(self.low, min(self.high, value))
```
:::

::: exercise who-has-it "Who has it?"
Write `found_in(obj, name)`. It returns `"object"` if the attribute is in the object itself, the name of the class if it's in the class or a parent, and `None` if it's nowhere.

```starter
def found_in(obj, name):
    return None

class Pet:
    legs = 4

class Dog(Pet):
    sound = "woof"

rex = Dog()
rex.name = "Rex"
print([found_in(rex, n) for n in ["name", "sound", "legs", "wings"]])
```
hint: `vars(obj)` holds what's in the object. `type(obj).__mro__` is the list of classes, in the order of searching.
hint: `if name in vars(cls): return cls.__name__`
```solution
def found_in(obj, name):
    if name in vars(obj):
        return "object"
    for cls in type(obj).__mro__:
        if name in vars(cls):
            return cls.__name__
    return None

class Pet:
    legs = 4

class Dog(Pet):
    sound = "woof"

rex = Dog()
rex.name = "Rex"
print([found_in(rex, n) for n in ["name", "sound", "legs", "wings"]])
```

```tests
# The four cases
class _P:
    legs = 4
class _D(_P):
    sound = "woof"
_r = _D()
_r.name = "Rex"
_got = [found_in(_r, _n) for _n in ["name", "sound", "legs", "wings"]]
assert _got == ["object", "_D", "_P", None], f"I got {_got}."
# The object goes first
_r.legs = 3
assert found_in(_r, "legs") == "object", "After r.legs = 3, it's in the object."
```
```wrong
def found_in(obj, name):
    if name in vars(obj):
        return "object"
    if hasattr(type(obj), name):
        return type(obj).__name__
    return None
```
:::

## Quiz

```quiz
? When is `__getattr__` called?
- For every attribute :: That's `__getattribute__`, and you'd better leave that one alone.
+ Only if the attribute wasn't found in the normal way :: So it's a last chance.
- When you set an attribute :: That's `__setattr__`.

? What does this print?
| class A:
|     x = 1
|
| a = A()
| a.x = 2
| del a.x
| print(a.x)
+ `1` :: The one in the object is gone, so Python finds the one in the class again.
- `2` :: That one was deleted.
- `AttributeError` :: The class still has an `x`.

? Where do you put a descriptor?
- In `__init__`, as `self.price = Positive()` :: There it's an ordinary value.
+ In the class, as `price = Positive()` :: Only then does the dot use it.
- In a global variable :: The dot never looks there.
```
