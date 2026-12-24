---
title: How do I flatten a list of lists?
summary: `[item for row in rows for item in row]`, or `list(chain.from_iterable(rows))`.
related: 3.8, 3.9, 6.3, 8.8
source: GE093 | Python documentation | Python Software Foundation | library, itertools.chain | https://docs.python.org/3/library/itertools.html#itertools.chain.from_iterable
---

## Short answer

```python "One level"
from itertools import chain

rows = [[1, 2], [3], [], [4, 5]]
print([item for row in rows for item in row])
print(list(chain.from_iterable(rows)))
```
```output
[1, 2, 3, 4, 5]
[1, 2, 3, 4, 5]
```

Read the comprehension from left to right, as you'd write the two loops below each other: for each row, for each item in it.

Don't use `sum(rows, [])`. It works, but it makes a new list each time, and gets very slow with many rows.

## Lists in lists in lists

```python "However deep"
def flatten(items):
    for item in items:
        if isinstance(item, list):
            yield from flatten(item)
        else:
            yield item

print(list(flatten([1, [2, [3, [4]], 5], []])))
```
```output
[1, 2, 3, 4, 5]
```

The function calls itself for each list that it finds ([[8.8|lesson 8.8]]).
