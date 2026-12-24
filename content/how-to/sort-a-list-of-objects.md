---
title: How do I sort a list of my own objects?
summary: Use `sorted(people, key=lambda person: person.age)`, or `operator.attrgetter("age")`.
related: 3.10, 5.8, 5.10, how-to/sort-a-list-of-dictionaries
source: GE093 | Python documentation | Python Software Foundation | Sorting techniques | https://docs.python.org/3/howto/sorting.html
---

## Short answer

```python "By one attribute, or by two"
from dataclasses import dataclass
from operator import attrgetter

@dataclass
class Person:
    name: str
    age: int

people = [Person("Cleo", 28), Person("Ana", 31), Person("Bo", 28)]

print([p.name for p in sorted(people, key=lambda person: person.age)])
print([p.name for p in sorted(people, key=attrgetter("age", "name"))])
print(max(people, key=attrgetter("age")).name)
```
```output
['Cleo', 'Bo', 'Ana']
['Bo', 'Cleo', 'Ana']
Ana
```

With the same age, the first one keeps the order of the list. The second one then looks at the name.

## Always the same order?

If there's one natural order for your class, put it in the class. Then `sorted(people)` works without a key.

```python "In the class itself"
from dataclasses import dataclass

@dataclass(order=True)
class Version:
    major: int
    minor: int

print(sorted([Version(1, 10), Version(1, 9), Version(0, 20)]))
```
```output
[Version(major=0, minor=20), Version(major=1, minor=9), Version(major=1, minor=10)]
```

For a class that isn't a data class, write a method `__lt__`. See lesson [[5.8|5.8]].
