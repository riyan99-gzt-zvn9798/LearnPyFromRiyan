---
title: How do I copy a list or dictionary?
summary: Use `.copy()` for simple contents, and `copy.deepcopy()` when there are lists or dictionaries inside.
related: 3.6
source: GE093 | Python documentation | Python Software Foundation | the copy module | https://docs.python.org/3/library/copy.html
---

## Short answer

Call `.copy()`. It works the same way on lists and dictionaries.

```python "Copy a list and a dictionary"
colours = ["red", "green"]
more = colours.copy()
more.append("blue")

prices = {"tea": 3}
sale = prices.copy()
sale["tea"] = 2

print(colours, more)
print(prices, sale)
```
```output
['red', 'green'] ['red', 'green', 'blue']
{'tea': 3} {'tea': 2}
```

Don't write `more = colours`. That gives the same list a second name, so a change through one name shows up in the other.

## If there are lists or dictionaries inside

`.copy()` copies only the outside. To copy what's inside as well, use `deepcopy` from the `copy` module.

```python "Copy a list of dictionaries"
import copy

team = [{"name": "Ana", "points": 4}, {"name": "Ben", "points": 7}]
new_season = copy.deepcopy(team)

for player in new_season:
    player["points"] = 0

print("Last season:", team)
print("New season: ", new_season)
```
```output
Last season: [{'name': 'Ana', 'points': 4}, {'name': 'Ben', 'points': 7}]
New season:  [{'name': 'Ana', 'points': 0}, {'name': 'Ben', 'points': 0}]
```

## Which one to use

| Your data | Use |
|---|---|
| a list of numbers or strings | `items.copy()` |
| a dictionary of numbers or strings | `prices.copy()` |
| lists or dictionaries with others inside | `copy.deepcopy(data)` |
| a tuple or string of plain values | no copy needed, it can't change |

## Want to know why?

[[3.6|References and copying]] shows what happens in memory, step by step.
