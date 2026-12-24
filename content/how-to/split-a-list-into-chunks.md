---
title: How do I split a list into chunks?
summary: Use `itertools.batched(items, 3)`. It gives tuples of three, and the last one may be shorter.
related: 3.2, 6.3
source: GE093 | Python documentation | Python Software Foundation | library, itertools.batched | https://docs.python.org/3/library/itertools.html#itertools.batched
---

## Short answer

```python "Packets of three"
from itertools import batched

items = [1, 2, 3, 4, 5, 6, 7]
print(list(batched(items, 3)))
for packet in batched(items, 3):
    print(sum(packet))
```
```output
[(1, 2, 3), (4, 5, 6), (7,)]
6
15
7
```

`batched` works for anything you can loop over, also for a file or a generator. It's in Python 3.12 and later.

## As lists, or in an older Python

```python "With slices"
items = [1, 2, 3, 4, 5, 6, 7]
print([items[i:i + 3] for i in range(0, len(items), 3)])
```
```output
[[1, 2, 3], [4, 5, 6], [7]]
```

## Into a fixed number of parts

```python "Three parts, as equal as possible"
def split(items, parts):
    size, extra = divmod(len(items), parts)
    result = []
    start = 0
    for i in range(parts):
        end = start + size + (i < extra)
        result.append(items[start:end])
        start = end
    return result

print(split([1, 2, 3, 4, 5, 6, 7], 3))
```
```output
[[1, 2, 3], [4, 5], [6, 7]]
```

`i < extra` counts as 1 or 0, so the first parts get one more.
