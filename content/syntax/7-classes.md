---
title: Classes
summary: Classes, properties, inheritance, special methods, data classes and enumerations, all on one page.
related: 5.1, 5.2, 5.4, 5.6, 5.8, 5.10, 5.11
source: GE093 | Python documentation | Python Software Foundation | tutorial, chapter 9, Classes | https://docs.python.org/3/tutorial/classes.html
source: GE093 | Python documentation | Python Software Foundation | language reference, section 3.3, Special method names | https://docs.python.org/3/reference/datamodel.html#special-method-names
---

## A class

```syntax
class Account:
    """A bank account."""
    currency = "EUR"

    def __init__(self, owner, balance=0):
        self.owner = owner
        self._balance = balance

    def deposit(self, amount):
        self._balance += amount

    @property
    def balance(self):
        return self._balance

    @classmethod
    def from_text(cls, text):
        owner, balance = text.split(":")
        return cls(owner, int(balance))

    @staticmethod
    def is_valid(text):
        return ":" in text
---
currency = "EUR" :: A class attribute, shared by all objects.
def __init__(self, owner, balance=0): :: Runs for every new object.
self.owner = owner :: An attribute of this object.
self._balance :: The underscore says: for the class itself.
def deposit(self, amount): :: A method. You call it as `account.deposit(50)`.
@property :: You read it without brackets: `account.balance`.
@classmethod :: Gets the class. Often used to make objects: `Account.from_text("Ana:5")`.
@staticmethod :: Gets neither the object nor the class.
```

Lessons [[5.1|5.1]], [[5.2|5.2]], [[5.4|5.4]] and [[5.5|5.5]].

## Set a property

```syntax
@balance.setter
def balance(self, value):
    if value < 0:
        raise ValueError("below zero")
    self._balance = value
---
@balance.setter :: Goes below the property with the same name, in the class. It runs for `account.balance = 5`.
```

## Inheritance

```syntax
class Savings(Account):
    def __init__(self, owner, rate):
        super().__init__(owner)
        self.rate = rate
---
class Savings(Account): :: `Savings` starts with everything from `Account`.
super().__init__(owner) :: Runs the method of the parent.
```

```values "Questions about types"
class Account: pass
class Savings(Account): pass
pot = Savings()
---
isinstance(pot, Account) :: True :: also for a subclass
type(pot) is Account :: False :: only for the exact type
issubclass(Savings, Account) :: True :: about the classes
hasattr(pot, "rate") :: False :: does this attribute exist?
getattr(pot, "rate", 0) :: 0 :: read it, with a default
```

Lesson [[5.6|5.6]]. For an abstract class, inherit from `abc.ABC` and put `@abstractmethod` above the methods that must be filled in: lesson [[5.13|5.13]].

## Special methods

### Text, comparing, and use in a set

| Method | For |
|---|---|
| `__repr__(self)` | `repr(x)`, and `print(x)` if there's no `__str__` |
| `__str__(self)` | `print(x)`, `str(x)`, `f"{x}"` |
| `__eq__(self, other)` | `x == y` |
| `__lt__(self, other)` | `x < y`, `sorted` |
| `__hash__(self)` | sets, and keys of a dictionary |
| `__bool__(self)` | `if x:` |

### Collections

| Method | For |
|---|---|
| `__len__(self)` | `len(x)` |
| `__contains__(self, item)` | `item in x` |
| `__getitem__(self, key)` | `x[key]` |
| `__setitem__(self, key, value)` | `x[key] = value` |
| `__delitem__(self, key)` | `del x[key]` |
| `__iter__(self)` | `for item in x` |

### Calculating, calling, and `with`

| Method | For |
|---|---|
| `__add__`, `__sub__`, `__mul__`, `__truediv__` | `+`, `-`, `*`, `/` |
| `__radd__(self, other)` | `other + x`, if `other` can't do it |
| `__call__(self, ...)` | `x(...)` |
| `__enter__`, `__exit__` | `with x:` |

Lessons [[5.3|5.3]] and [[5.8|5.8]].

## Data classes

```syntax
@dataclass(frozen=True)
class Product:
    name: str
    price: float = 0.0
    tags: list[str] = field(default_factory=list)
---
@dataclass :: From `dataclasses`. Makes `__init__`, `__repr__` and `__eq__`.
frozen=True :: Can't be changed. Other options: `order`, `kw_only`, `slots`.
name: str :: A field. The type is required.
field(default_factory=list) :: A new list for every object.
```

`asdict(p)` makes a dictionary, and `replace(p, price=3)` makes a changed copy. Lesson [[5.10|5.10]].

## Enumerations

```syntax
class Status(Enum):
    NEW = "new"
    PAID = auto()
---
class Status(Enum): :: `Enum` and `auto` come from the module `enum`.
NEW = "new" :: A member. Use it as `Status.NEW`.
auto() :: A value that Python picks.
```

`Status("new")` finds a member by its value, `Status["NEW"]` by its name, and `for s in Status` goes through all of them. Lesson [[5.11|5.11]].

## Your own errors

```still "An error and a special kind of it"
class ShopError(Exception):
    """Something went wrong in the shop."""

class OutOfStock(ShopError):
    """There isn't enough of it."""
```

Lesson [[5.12|5.12]].
