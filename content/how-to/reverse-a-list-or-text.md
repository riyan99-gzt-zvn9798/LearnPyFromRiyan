---
title: How do I reverse a list or a text?
summary: `items[::-1]` gives a new one the other way round. For a loop, use `reversed(items)`.
related: 1.7, 3.2, 3.3
source: GE093 | Python documentation | Python Software Foundation | library, reversed | https://docs.python.org/3/library/functions.html#reversed
---

## Short answer

```python "The other way round"
items = ["tea", "pie", "cake"]
print(items[::-1])
print("stressed"[::-1])

for item in reversed(items):
    print(item)
```
```output
['cake', 'pie', 'tea']
desserts
cake
pie
tea
```

`[::-1]` is a slice with steps of -1. It makes a copy, and the list itself stays as it was. `reversed` doesn't copy anything, so it's better for a long list that you only want to go through.

## The list itself

```python "Without a copy"
items = ["tea", "pie", "cake"]
items.reverse()
print(items)
```
```output
['cake', 'pie', 'tea']
```

`reverse` changes the list and returns `None`. So don't write `items = items.reverse()`.

## Sorted, from high to low

That isn't reversing, but sorting: `sorted(items, reverse=True)`. See [[how-to/sort-a-list|how to sort a list]].
