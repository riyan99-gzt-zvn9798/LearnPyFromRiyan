---
title: How do I remove duplicates from a list?
summary: Use `list(dict.fromkeys(items))` to keep the order, or `set(items)` if the order doesn't matter.
related: 3.7, 3.5, 3.2
source: GE093 | Python documentation | Python Software Foundation | the set and dict types | https://docs.python.org/3/library/stdtypes.html#dict.fromkeys
---

## Short answer

```python "The first of each, in the same order"
names = ["Bo", "Ana", "Bo", "Cleo", "Ana"]
print(list(dict.fromkeys(names)))
```
```output
['Bo', 'Ana', 'Cleo']
```

A dictionary can have each key only once, and it remembers the order. `fromkeys` makes one with your items as the keys.

## If the order doesn't matter

```python "A set"
names = ["Bo", "Ana", "Bo", "Cleo", "Ana"]
print(sorted(set(names)))
print(len(set(names)), "different names")
```
```output
['Ana', 'Bo', 'Cleo']
3 different names
```

## If the items are lists or dictionaries

Those can't be keys, so compare them yourself:

```python "Works for everything"
rows = [[1, 2], [3, 4], [1, 2]]

different = []
for row in rows:
    if row not in different:
        different.append(row)
print(different)
```
```output
[[1, 2], [3, 4]]
```

This is slow for very long lists, because every row is compared with all the ones that were kept.
