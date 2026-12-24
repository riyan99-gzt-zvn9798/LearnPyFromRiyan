---
title: How do I make print show something useful for my object?
summary: Give the class a `__repr__` method that returns a text, or use a data class.
related: 5.3, 5.10
source: GE093 | Python documentation | Python Software Foundation | language reference, object.__repr__ | https://docs.python.org/3/reference/datamodel.html#object.__repr__
---

## Short answer

```python "With __repr__"
class Player:
    def __init__(self, name, points):
        self.name, self.points = name, points

    def __repr__(self):
        return f"Player({self.name!r}, {self.points!r})"

print(Player("Ana", 12))
print([Player("Bo", 9)])
```
```output
Player('Ana', 12)
[Player('Bo', 9)]
```

Without that method, you'd see something like `<__main__.Player object at 0x000001F3>`.

## With less typing

```python "A data class does it for you"
from dataclasses import dataclass

@dataclass
class Player:
    name: str
    points: int

print(Player("Ana", 12))
```
```output
Player(name='Ana', points=12)
```

## Someone else's object

```python "Look inside"
class Mystery:
    def __init__(self):
        self.colour, self.size = "red", 3

thing = Mystery()
print(vars(thing))
```
```output
{'colour': 'red', 'size': 3}
```

For a long list or dictionary, `pprint.pprint(data)` puts everything on its own line.
