---
title: How do I find the largest few items?
summary: Use `max` for one, `heapq.nlargest(3, items)` for a few, and `sorted` for all of them.
related: 3.10, 8.10, how-to/sort-a-list
source: GE093 | Python documentation | Python Software Foundation | library, heapq.nlargest | https://docs.python.org/3/library/heapq.html#heapq.nlargest
---

## Short answer

```python "One, or a few"
import heapq

scores = {"Ana": 71, "Bo": 88, "Cleo": 64, "Dee": 93}

print(max(scores, key=scores.get))
print(heapq.nlargest(2, scores, key=scores.get))
print(heapq.nsmallest(2, scores.values()))
```
```output
Dee
['Dee', 'Bo']
[64, 71]
```

Looping over a dictionary gives its keys, and `key=scores.get` says that their values are to be compared.

## Where is it in the list?

```values "The position"
numbers = [4, 9, 2, 9]
---
max(numbers) :: 9 :: the value
numbers.index(max(numbers)) :: 1 :: the position of the first one
[i for i, n in enumerate(numbers) if n == max(numbers)] :: [1, 3] :: all positions
max([], default=None) :: None :: without an error for an empty list
```

## Which one is fastest?

For a few items out of many, `nlargest` keeps only those few in memory. If you want more than about a third of them, sort, and take a slice: `sorted(items, reverse=True)[:100]`.
