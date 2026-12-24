---
id: 5.4
title: Properties
summary: Attributes that check what you put in them, or that are worked out when you ask.
before: methods and attributes (lesson 5.2) and raising errors (lesson 4.2)
related: 4.2, 5.2, 5.10, 6.5, 6.9
source: GE013 | Beyond the Basic Stuff with Python | Al Sweigart | chapter 17, Pythonic OOP: Properties and Dunder Methods | https://inventwithpython.com/beyond/chapter17.html
source: GE093 | Python documentation | Python Software Foundation | library, property() | https://docs.python.org/3/library/functions.html#property
---

## What it is and when to use it

`account.balance = -500`. Nothing stops anyone from writing that. A **property** looks like an ordinary attribute from outside, but there's a method behind it. So you can check a new value, or calculate the answer at the moment someone asks.

You'd use one for:

- a value that follows from others: the area of a rectangle, someone's full name. If you store it, it can get out of date
- a value that has rules: an age can't be negative
- something that people may read, but not change

Begin with plain attributes. If you need a check later, you can turn one into a property, and nobody who uses your class has to change their code. In Python, you don't write methods such as `get_age()` and `set_age()` just in case.

## The syntax

```syntax
class Circle:
    def __init__(self, radius):
        self.radius = radius

    @property
    def radius(self):
        return self._radius

    @radius.setter
    def radius(self, value):
        if value < 0:
            raise ValueError("a radius can't be negative")
        self._radius = value

    @property
    def area(self):
        return 3.14159 * self._radius ** 2
---
@property :: Goes on the line above a method. From now on, you read it without brackets: `circle.radius`.
self._radius :: The real value needs another name. By habit, that's the same name with an underscore.
@radius.setter :: The method below it runs for `circle.radius = 5`. The name must be the same.
self.radius = radius :: This goes through the setter too. So a wrong value is refused from the start.
def area(self): :: A property without a setter: you can read it, but not change it.
```

The line with `@` is called a **decorator**. [[6.5|Lesson 6.5]] shows how those work. For now, it's enough to know that it changes how the method below it is used.

### One underscore means "private"

`_radius` begins with an underscore. That tells other programmers: this is for the class itself, leave it alone. Python doesn't stop you. It's an agreement, and everyone keeps to it.

You may also see two underscores, `self.__radius`. Then Python changes the name behind the scenes, so that a subclass can't use the same name by accident. You rarely need that.

## Examples

### Worked out when you ask

```python "Always up to date"
class Rectangle:
    def __init__(self, width, height):
        self.width = width
        self.height = height

    @property
    def area(self):
        return self.width * self.height

box = Rectangle(3, 4)
print(box.area)
box.width = 10
print(box.area)
```
```output
12
40
```

If `area` were stored in `__init__`, it would still say 12.

### Check what comes in

```python "An age that makes sense"
class Person:
    def __init__(self, name, age):
        self.name = name
        self.age = age

    @property
    def age(self):
        return self._age

    @age.setter
    def age(self, value):
        if not 0 <= value <= 150:
            raise ValueError(f"that can't be an age: {value}")
        self._age = value

ana = Person("Ana", 31)
ana.age += 1
print(ana.age)

for bad in [-1, 1000]:
    try:
        ana.age = bad
    except ValueError as problem:
        print(problem)
print(ana.age)
```
```output
32
that can't be an age: -1
that can't be an age: 1000
32
```

`ana.age += 1` first reads (with the first method) and then writes (with the second). For the user, it's an ordinary attribute.

### Read, but don't change

```python wrong "No setter"
class Order:
    def __init__(self, number):
        self._number = number

    @property
    def number(self):
        return self._number

order = Order(17)
print(order.number)
order.number = 18
```
```output
17
Traceback (most recent call last):
  File "main.py", line 11, in <module>
    order.number = 18
    ^^^^^^^^^^^^
AttributeError: property 'number' of 'Order' object has no setter
```

### A realistic one: one value, two units

```python "Celsius and Fahrenheit"
class Temperature:
    def __init__(self, celsius=0):
        self.celsius = celsius

    @property
    def celsius(self):
        return self._celsius

    @celsius.setter
    def celsius(self, value):
        if value < -273.15:
            raise ValueError("colder than possible")
        self._celsius = value

    @property
    def fahrenheit(self):
        return round(self.celsius * 9 / 5 + 32, 1)

    @fahrenheit.setter
    def fahrenheit(self, value):
        self.celsius = (value - 32) * 5 / 9

oven = Temperature(180)
print(oven.fahrenheit)
oven.fahrenheit = 392
print(oven.celsius)
```
```output
356.0
200.0
```

There's one stored value, `_celsius`. The other one is always calculated from it, so they can't disagree. And setting `fahrenheit` goes through `self.celsius`, so the check works for both.

> **Try this:** add `kelvin`, also to read and to set.

## Common mistakes

### The same name inside

```python wrong "It calls itself for ever"
class Person:
    def __init__(self, age):
        self._age = age

    @property
    def age(self):
        return self.age

try:
    print(Person(30).age)
except RecursionError as problem:
    print("RecursionError:", problem)
```
```output
RecursionError: maximum recursion depth exceeded
```

`self.age` is the property, so it calls the same method again and again. Inside, use the name with the underscore: `return self._age`.

### Brackets behind a property

```python wrong "It's already a number"
class Square:
    def __init__(self, side):
        self.side = side

    @property
    def area(self):
        return self.side ** 2

print(Square(3).area())
```
```output
Traceback (most recent call last):
  File "main.py", line 9, in <module>
    print(Square(3).area())
          ~~~~~~~~~~~~~~^^
TypeError: 'int' object is not callable
```

`Square(3).area` is already 9. The brackets then try to call the number.

### Slow work in a property

Someone who reads `shop.report` expects an answer at once. If it takes a second, or changes something, or gets data from the internet, make it an ordinary method: `shop.make_report()`. The brackets warn the reader that something happens.

## Exercises

::: exercise full-name "A full name"
Give `Person` a property `full_name`, which puts the first and last name together with a space. It must follow when one of them changes.

```starter
class Person:
    def __init__(self, first, last):
        self.first = first
        self.last = last

ana = Person("Ana", "Mora")
print(ana.first)
```
hint: `@property` on the line above `def full_name(self):`.
```solution
class Person:
    def __init__(self, first, last):
        self.first = first
        self.last = last

    @property
    def full_name(self):
        return f"{self.first} {self.last}"

ana = Person("Ana", "Mora")
print(ana.full_name)
```

```tests
# It's read without brackets
_p = Person("Ana", "Mora")
assert hasattr(_p, "full_name"), "There's no full_name yet."
assert _p.full_name == "Ana Mora", f"full_name gives {_p.full_name!r}."
# It follows a change
_p.last = "Diaz"
assert _p.full_name == "Ana Diaz", f"After changing the last name, it gives {_p.full_name!r}."
```
```wrong
class Person:
    def __init__(self, first, last):
        self.first = first
        self.last = last
        self.full_name = f"{first} {last}"
```
:::

::: exercise volume "Between 0 and 10"
A `Radio` has a `volume`. If someone sets it too high, it becomes 10. Too low, and it becomes 0. There's no error. That goes for `Radio(99)` too.

```starter
class Radio:
    def __init__(self, volume=5):
        self.volume = volume

radio = Radio()
radio.volume = 99
print(radio.volume)
```
hint: A property to read `self._volume`, and a setter that stores it.
hint: `max(0, min(10, value))` keeps a number between 0 and 10.
```solution
class Radio:
    def __init__(self, volume=5):
        self.volume = volume

    @property
    def volume(self):
        return self._volume

    @volume.setter
    def volume(self, value):
        self._volume = max(0, min(10, value))

radio = Radio()
radio.volume = 99
print(radio.volume)
```

```tests
# A normal value
_r = Radio()
assert _r.volume == 5, f"A new radio has volume {_r.volume}."
_r.volume = 7
assert _r.volume == 7
# Too high and too low
_r.volume = 99
assert _r.volume == 10, f"After setting it to 99, it's {_r.volume}."
_r.volume = -3
assert _r.volume == 0, f"After setting it to -3, it's {_r.volume}."
# From the start too
assert Radio(99).volume == 10, f"Radio(99) has volume {Radio(99).volume}."
```
```wrong
class Radio:
    def __init__(self, volume=5):
        self._volume = volume

    @property
    def volume(self):
        return self._volume

    @volume.setter
    def volume(self, value):
        self._volume = max(0, min(10, value))
```
:::

::: exercise read-only "Nobody touches the total"
Rewrite `Till` so that `total` can be read but not changed from outside. Only `sell(price)` changes it. A price below 0 gives a `ValueError`.

```starter
class Till:
    def __init__(self):
        self.total = 0

    def sell(self, price):
        self.total += price

till = Till()
till.sell(5)
print(till.total)
```
hint: Store it in `self._total`, and make a property `total` without a setter.
```solution
class Till:
    def __init__(self):
        self._total = 0

    @property
    def total(self):
        return self._total

    def sell(self, price):
        if price < 0:
            raise ValueError(f"price can't be negative: {price}")
        self._total += price

till = Till()
till.sell(5)
print(till.total)
```

```tests
# Selling adds up
_t = Till()
_t.sell(5)
_t.sell(2.5)
assert _t.total == 7.5, f"After selling for 5 and 2.5, the total is {_t.total}."
# It can't be changed from outside
try:
    _t.total = 1000
except AttributeError:
    pass
else:
    assert False, "till.total = 1000 should give an error."
# Negative prices are refused
try:
    _t.sell(-1)
except ValueError:
    pass
else:
    assert False, "sell(-1) should give a ValueError."
```
```wrong
class Till:
    def __init__(self):
        self._total = 0

    @property
    def total(self):
        return self._total

    @total.setter
    def total(self, value):
        self._total = value

    def sell(self, price):
        if price < 0:
            raise ValueError("no")
        self._total += price
```
:::

## Quiz

```quiz
? What does this print?
| class Box:
|     def __init__(self, side):
|         self.side = side
|     @property
|     def volume(self):
|         return self.side ** 3
|
| b = Box(2)
| b.side = 3
| print(b.volume)
- `8` :: A property is calculated when you ask, not when the object is made.
+ `27` :: The side is 3 at the moment you ask.
- `<bound method Box.volume>` :: That's what you'd see without `@property`.

? What does the underscore in `self._price` mean?
- Python hides it :: You can still read and change it.
+ It's meant for the class itself :: An agreement between programmers.
- It's a constant :: Constants are written in capitals.

? You have a plain attribute `age`, and now it needs a check. What do you do?
- Replace it by `get_age()` and `set_age()` :: Then everyone who uses the class has to change their code.
+ Make it a property with a setter :: From outside, nothing changes.
- Check it everywhere you use it :: Sooner or later you forget one place.
```
