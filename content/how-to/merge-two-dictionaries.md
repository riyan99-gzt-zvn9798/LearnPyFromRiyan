---
title: How do I merge two dictionaries?
summary: Use `a | b` for a new dictionary, or `a.update(b)` to change `a`.
related: 3.5, 3.6, how-to/copy-a-list-or-dictionary
source: GE093 | Python documentation | Python Software Foundation | the dict type | https://docs.python.org/3/library/stdtypes.html#dict
---

## Short answer

```python "The right one wins"
standard = {"colour": "blue", "size": 12}
mine = {"size": 16, "font": "Arial"}

print(standard | mine)
print(standard)
```
```output
{'colour': 'blue', 'size': 16, 'font': 'Arial'}
{'colour': 'blue', 'size': 12}
```

If a key is in both, you get the value of the one on the **right**. The two dictionaries themselves don't change.

## Change the first one

```python "Add to it"
settings = {"colour": "blue", "size": 12}
settings.update({"size": 16})
print(settings)
```
```output
{'colour': 'blue', 'size': 16}
```

`settings |= {...}` does the same.

## Add up the values

If the values are numbers that you want to add, use a `Counter`:

```python "Two days of sales"
from collections import Counter

monday = Counter({"tea": 3, "cake": 1})
tuesday = Counter({"tea": 2, "soup": 4})
print(dict(monday + tuesday))
```
```output
{'tea': 5, 'cake': 1, 'soup': 4}
```
