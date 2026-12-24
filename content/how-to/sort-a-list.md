---
title: How do I sort a list?
summary: Use `sorted(items)` for a new list, or `items.sort()` to change the list itself.
related: 3.2, 3.10, how-to/sort-a-list-of-dictionaries, 8.4
source: GE093 | Python documentation | Python Software Foundation | Sorting techniques | https://docs.python.org/3/howto/sorting.html
---

## Short answer

```python "A new list, or the same one"
scores = [30, 10, 20]

print(sorted(scores))
print(scores)

scores.sort()
print(scores)
```
```output
[10, 20, 30]
[30, 10, 20]
[10, 20, 30]
```

`sorted` leaves the original alone. `sort` changes it and returns nothing, so don't write `scores = scores.sort()`.

## Other orders

```values "One extra argument"
words = ["pear", "Fig", "banana"]
---
sorted(words) :: ['Fig', 'banana', 'pear'] :: capitals come first
sorted(words, key=str.lower) :: ['banana', 'Fig', 'pear'] :: capitals don't matter
sorted(words, key=len) :: ['Fig', 'pear', 'banana'] :: by length
sorted([3, 1, 2], reverse=True) :: [3, 2, 1] :: from high to low
sorted(["10", "9"], key=int) :: ['9', '10'] :: text, compared as numbers
```

## If it doesn't work

`TypeError: '<' not supported between instances of 'str' and 'int'` means that there are strings and numbers in the same list. Python doesn't know which comes first. Turn them all into the same type, or add `key=str`.
