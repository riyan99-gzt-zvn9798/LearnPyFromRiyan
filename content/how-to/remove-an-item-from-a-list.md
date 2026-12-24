---
title: How do I remove an item from a list or a dictionary?
summary: By value with `remove`, by place with `pop` or `del`. For a dictionary: `pop(key, None)`.
related: 3.2, 3.5, how-to/filter-a-list, how-to/remove-duplicates-from-a-list
source: GE093 | Python documentation | Python Software Foundation | tutorial, Data Structures | https://docs.python.org/3/tutorial/datastructures.html
---

## Short answer

```python "By value, or by place"
items = ["tea", "pie", "cake", "pie"]
items.remove("pie")
print(items)

last = items.pop()
print(last, items)

del items[0]
print(items)
```
```output
['tea', 'cake', 'pie']
pie ['tea', 'cake']
['cake']
```

- `remove` takes away the **first** one that's equal. If there isn't one, you get a `ValueError`.
- `pop()` takes away the last one and gives it to you. `pop(0)` does that with the first.

## All of them, or all that fit

```python "Keep the others"
items = ["tea", "pie", "cake", "pie"]
print([item for item in items if item != "pie"])
```
```output
['tea', 'cake']
```

Don't remove things from a list while you're looping over it. The loop then skips some.

## From a dictionary

```python "Without an error if it isn't there"
stock = {"tea": 5, "pie": 0}
print(stock.pop("pie", None), stock.pop("jam", None), stock)
```
```output
0 None {'tea': 5}
```
