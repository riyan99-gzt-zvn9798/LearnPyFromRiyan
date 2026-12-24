---
id: 5.6
title: Inheritance
summary: Make a new class out of an existing one, and change only what's different.
before: classes, methods and attributes (lessons 5.1 and 5.2)
related: 5.1, 5.7, 5.12, 5.13, 6.10
source: GE013 | Beyond the Basic Stuff with Python | Al Sweigart | chapter 16, Object-Oriented Programming and Inheritance | https://inventwithpython.com/beyond/chapter16.html
source: GE142 | Think Python, 3rd edition | Allen B. Downey | chapter 17, Inheritance | https://allendowney.github.io/ThinkPython/chap17.html
source: GE093 | Python documentation | Python Software Foundation | tutorial, section 9.5, Inheritance | https://docs.python.org/3/tutorial/classes.html#inheritance
---

## What it is and when to use it

With **inheritance**, a new class starts with everything an existing class can do. You add to it, or replace parts. The existing one is the **parent**, and the new one is the **child** or **subclass**.

A savings account *is an* account, with interest on top. A manager *is an* employee, with a team. If you can say "is a", inheritance may fit. If you'd say "has a" (a car *has an* engine), put one object inside the other: that's [[5.7|the next lesson]].

You'll meet it most often in libraries: you make a subclass of something that Django, Kivy or `unittest` gives you, and fill in your part. In your own programs, use it with care. One level is usually fine. A tower of four classes is hard to follow.

## The syntax

```syntax
class Account:
    def __init__(self, owner):
        self.owner = owner
        self.balance = 0

class Savings(Account):
    def __init__(self, owner, rate):
        super().__init__(owner)
        self.rate = rate

    def add_interest(self):
        self.balance += self.balance * self.rate
---
class Savings(Account): :: The parent goes between brackets.
super().__init__(owner) :: Runs the `__init__` of the parent. That one sets `owner` and `balance`.
self.rate = rate :: And this is what the child adds.
self.balance :: Comes from the parent, and works as if it were defined here.
```

```values "Who's who?"
class Account: pass
class Savings(Account): pass
s = Savings()
---
isinstance(s, Savings) :: True :: is it a Savings?
isinstance(s, Account) :: True :: and also an Account
type(s) is Account :: False :: but its exact type is Savings
issubclass(Savings, Account) :: True :: the same question about the classes
[c.__name__ for c in Savings.__mro__] :: ['Savings', 'Account', 'object'] :: where Python looks, in this order
```

Every class ends up at `object`. That's where the standard `__repr__` and `__eq__` come from.

## See it happen

```visual "Python looks up, step by step"
class Pet:
    legs = 4
    def hello(self):
        return self.sound()
    def sound(self):
        return "..."

class Dog(Pet):
    def sound(self):
        return "Woof"

rex = Dog()
a = rex.hello()
b = rex.legs
---
- The parent. It has a class attribute and two methods.
- The child only has a `sound` of its own. The rest comes from `Pet`.
- A dog. The object itself is empty.
- `rex.hello()`: there's no `hello` in `Dog`, so Python takes the one from `Pet`. `self` is still the dog.
- `self.sound()`: Python starts looking at the class of `self` again. That's `Dog`, and it has one.
- It returns `"Woof"`, not `"..."`.
- Back in `hello`, which passes it on.
- So a method of the parent used a method of the child.
- `legs` isn't in `rex` and not in `Dog`, but it is in `Pet`.
```

## Examples

### Add something

```python "A savings account"
class Account:
    def __init__(self, owner, balance=0):
        self.owner = owner
        self.balance = balance

    def deposit(self, amount):
        self.balance += amount

class Savings(Account):
    def __init__(self, owner, balance=0, rate=0.02):
        super().__init__(owner, balance)
        self.rate = rate

    def add_interest(self):
        self.deposit(self.balance * self.rate)

pot = Savings("Ana", 100)
pot.deposit(100)
pot.add_interest()
print(pot.owner, pot.balance)
```
```output
Ana 204.0
```

`deposit` isn't in `Savings`. Python doesn't find it there, and looks in `Account`.

### Replace something

```python "The same question, different answers"
class Employee:
    def __init__(self, name, salary):
        self.name, self.salary = name, salary

    def bonus(self):
        return self.salary * 0.05

class Manager(Employee):
    def bonus(self):
        return super().bonus() + 1000

class Intern(Employee):
    def bonus(self):
        return 0

for person in [Employee("Ana", 40000), Manager("Bo", 60000), Intern("Cleo", 15000)]:
    print(f"{person.name}: {person.bonus():.0f}")
```
```output
Ana: 2000
Bo: 4000
Cleo: 0
```

A method with the same name in the child replaces the one of the parent. That's called **overriding**. With `super()` you can still use the old one, as `Manager` does.

The loop doesn't ask which kind of employee it is. Each object brings its own `bonus`. That's the real strength of this: a new kind of employee doesn't change the loop.

### Your own version of a built-in type

```python "A dictionary that ignores capitals"
class LooseDict(dict):
    def __missing__(self, key):
        for own in self:
            if own.lower() == key.lower():
                return self[own]
        raise KeyError(key)

headers = LooseDict({"Content-Type": "text/html"})
print(headers["content-type"])
print(len(headers), "Content-Type" in headers)
```
```output
text/html
1 True
```

`dict` calls `__missing__` when a key isn't there. This works for small things like this one. Subclasses of `dict` and `list` have surprises, though: `headers.get("content-type")` still gives `None`, because `get` doesn't use `__missing__`.

### A realistic one: export in several formats

```python "A frame with a hole in it"
class Report:
    """Subclasses fill in how one row looks."""
    header = ""
    footer = ""

    def __init__(self, rows):
        self.rows = rows

    def row(self, name, value):
        raise NotImplementedError("a report needs a row method")

    def text(self):
        lines = [self.row(name, value) for name, value in self.rows]
        return "\n".join(part for part in [self.header, *lines, self.footer] if part)

class PlainReport(Report):
    def row(self, name, value):
        return f"{name:<6}{value:>4}"

class HtmlReport(Report):
    header, footer = "<ul>", "</ul>"

    def row(self, name, value):
        return f"  <li>{name}: {value}</li>"

rows = [("tea", 12), ("cake", 3)]
for kind in [PlainReport, HtmlReport]:
    print(kind(rows).text())
```
```output
tea     12
cake     3
<ul>
  <li>tea: 12</li>
  <li>cake: 3</li>
</ul>
```

The parent decides the order of things, and the children fill in the details. Many libraries work like this: they call *your* method at the right moment.

> **Try this:** add a `MarkdownReport`, with rows such as `- tea: 12`.

## Common mistakes

### Forgetting `super().__init__`

```python wrong "Half an object"
class Account:
    def __init__(self, owner):
        self.owner = owner
        self.balance = 0

class Savings(Account):
    def __init__(self, owner, rate):
        self.rate = rate

print(Savings("Ana", 0.02).balance)
```
```output
Traceback (most recent call last):
  File "main.py", line 10, in <module>
    print(Savings("Ana", 0.02).balance)
          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AttributeError: 'Savings' object has no attribute 'balance'
```

The child has its own `__init__`, so the one of the parent doesn't run, unless you call it. Begin with `super().__init__(owner)`.

### Inheriting to save typing

```python wrong "A stack isn't a list"
class Stack(list):
    def push(self, item):
        self.append(item)

plates = Stack()
plates.push("blue")
plates.push("red")
plates.insert(0, "green")
print(plates)
```
```output
['green', 'blue', 'red']
```

On a stack, you only take from the top or put on the top. But this class also has `insert`, `sort` and everything else a list can do. Nobody can trust it to be a stack. Keep the list *inside* the object instead, as in the next lesson.

### Asking for the type

```python wrong "It grows with every new kind"
def bonus(person):
    if type(person).__name__ == "Manager":
        return 1000
    elif type(person).__name__ == "Intern":
        return 0

class Boss:
    pass

print(bonus(Boss()))
```
```output
None
```

Every new class needs a new branch, and one is easily forgotten. Give every class its own method `bonus()`.

## Exercises

::: exercise electric-car "An electric car"
`Car` has a `brand` and can `drive(km)`. Make a subclass `ElectricCar` that also has a `battery`, which starts at 100. Driving takes 1 percent for every 5 km, and also adds the kilometres as usual.

```starter
class Car:
    def __init__(self, brand):
        self.brand = brand
        self.km = 0

    def drive(self, km):
        self.km += km

car = Car("Volta")
car.drive(50)
print(car.km)
```
hint: In both methods, first let the parent do its part: `super().__init__(brand)` and `super().drive(km)`.
hint: Then `self.battery -= km / 5`.
```solution
class Car:
    def __init__(self, brand):
        self.brand = brand
        self.km = 0

    def drive(self, km):
        self.km += km

class ElectricCar(Car):
    def __init__(self, brand):
        super().__init__(brand)
        self.battery = 100

    def drive(self, km):
        super().drive(km)
        self.battery -= km / 5

car = ElectricCar("Volta")
car.drive(50)
print(car.km, car.battery)
```

```tests
# It's a car, with a battery
_c = ElectricCar("Volta")
assert isinstance(_c, Car), "ElectricCar should inherit from Car."
assert (_c.brand, _c.km, _c.battery) == ("Volta", 0, 100), f"A new one has {vars(_c)}."
# Driving counts the kilometres and uses the battery
_c.drive(50)
_c.drive(25)
assert _c.km == 75, f"After 75 km, it says {_c.km}."
assert _c.battery == 85, f"After 75 km, the battery is at {_c.battery}."
# An ordinary car still works
_d = Car("Old")
_d.drive(5)
assert _d.km == 5 and not hasattr(_d, "battery")
```
```wrong
class Car:
    def __init__(self, brand):
        self.brand = brand
        self.km = 0

    def drive(self, km):
        self.km += km

class ElectricCar(Car):
    def __init__(self, brand):
        super().__init__(brand)
        self.battery = 100

    def drive(self, km):
        self.battery -= km / 5
```
:::

::: exercise shapes "Shapes with an area"
Make `Rectangle(width, height)` and `Circle(radius)`, both subclasses of `Shape`. Each has a method `area()`. The method `describe()` in `Shape` should then work for both, without any change. Use `math.pi` for the circle.

```starter
import math

class Shape:
    def area(self):
        raise NotImplementedError

    def describe(self):
        return f"{type(self).__name__} of {self.area():.1f}"
```
hint: Write only `__init__` and `area` in each subclass.
hint: The area of a circle is `math.pi * radius ** 2`.
```solution
import math

class Shape:
    def area(self):
        raise NotImplementedError

    def describe(self):
        return f"{type(self).__name__} of {self.area():.1f}"

class Rectangle(Shape):
    def __init__(self, width, height):
        self.width, self.height = width, height

    def area(self):
        return self.width * self.height

class Circle(Shape):
    def __init__(self, radius):
        self.radius = radius

    def area(self):
        return math.pi * self.radius ** 2

for shape in [Rectangle(2, 3), Circle(1)]:
    print(shape.describe())
```

```tests
# The rectangle
assert Rectangle(2, 3).describe() == "Rectangle of 6.0", f"I got {Rectangle(2, 3).describe()!r}."
# The circle
assert Circle(1).describe() == "Circle of 3.1", f"I got {Circle(1).describe()!r}."
# describe is only in Shape
assert "describe" not in vars(Rectangle) and "describe" not in vars(Circle) and issubclass(Circle, Shape), "Let both classes inherit describe from Shape."
```
```wrong
import math

class Shape:
    def area(self):
        raise NotImplementedError

    def describe(self):
        return f"{type(self).__name__} of {self.area():.1f}"

class Rectangle(Shape):
    def __init__(self, width, height):
        self.width, self.height = width, height

    def area(self):
        return self.width * self.height

class Circle(Rectangle):
    def __init__(self, radius):
        super().__init__(radius, radius)
```
:::

::: exercise history "A list that remembers"
Make `LoggedAccount`, a subclass of `Account`. It has a list `history`. Every `deposit` and `withdraw` adds a text to it: `"+50"` or `"-20"`. Let the parent do the counting. If the parent refuses a withdrawal, nothing is added.

```starter
class Account:
    def __init__(self):
        self.balance = 0

    def deposit(self, amount):
        self.balance += amount

    def withdraw(self, amount):
        if amount > self.balance:
            raise ValueError("not enough")
        self.balance -= amount
```
hint: Three methods in the subclass, and each begins with `super()`.
hint: Call `super().withdraw(amount)` **before** you add to the history. If it raises an error, the next line doesn't run.
```solution
class Account:
    def __init__(self):
        self.balance = 0

    def deposit(self, amount):
        self.balance += amount

    def withdraw(self, amount):
        if amount > self.balance:
            raise ValueError("not enough")
        self.balance -= amount

class LoggedAccount(Account):
    def __init__(self):
        super().__init__()
        self.history = []

    def deposit(self, amount):
        super().deposit(amount)
        self.history.append(f"+{amount}")

    def withdraw(self, amount):
        super().withdraw(amount)
        self.history.append(f"-{amount}")

account = LoggedAccount()
account.deposit(50)
account.withdraw(20)
print(account.balance, account.history)
```

```tests
# In and out
_a = LoggedAccount()
_a.deposit(50)
_a.withdraw(20)
assert _a.balance == 30, f"The balance is {_a.balance}."
assert _a.history == ["+50", "-20"], f"The history is {_a.history}."
# A refused withdrawal isn't in the history
try:
    _a.withdraw(1000)
except ValueError:
    pass
else:
    assert False, "Withdrawing too much should still give an error."
assert _a.history == ["+50", "-20"], f"After a refused withdrawal, the history is {_a.history}."
# Every account has its own history
assert LoggedAccount().history == [], "A new account should start with an empty history."
```
```wrong
class Account:
    def __init__(self):
        self.balance = 0

    def deposit(self, amount):
        self.balance += amount

    def withdraw(self, amount):
        if amount > self.balance:
            raise ValueError("not enough")
        self.balance -= amount

class LoggedAccount(Account):
    def __init__(self):
        super().__init__()
        self.history = []

    def deposit(self, amount):
        self.history.append(f"+{amount}")
        super().deposit(amount)

    def withdraw(self, amount):
        self.history.append(f"-{amount}")
        super().withdraw(amount)
```
:::

## Quiz

```quiz
? What does this print?
| class A:
|     def who(self):
|         return "A"
|     def hello(self):
|         return "I am " + self.who()
|
| class B(A):
|     def who(self):
|         return "B"
|
| print(B().hello())
- `I am A` :: `self` is a `B`, so Python looks for `who` in `B` first.
+ `I am B` :: Also when the call is in the parent, the search starts at the object's own class.
- `B` :: `hello` puts text in front of it.

? What does `super().__init__(name)` do?
- It makes an object of the parent class :: There's still only one object.
+ It runs the `__init__` of the parent on this object :: So the parent can set its own attributes.
- It renames the class :: Nothing is renamed.

? A car has an engine. How do you put that in classes?
- `class Car(Engine)` :: Then a car would *be* an engine.
- `class Engine(Car)` :: Then an engine would be a car.
+ A `Car` with an attribute `self.engine` :: "Has a" means: one object in another.
```
