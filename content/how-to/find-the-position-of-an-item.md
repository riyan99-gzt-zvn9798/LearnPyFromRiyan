---
title: How do I find the position of an item?
summary: `items.index("pie")` for a list, and `text.find("pie")` for a text.
related: 1.6, 3.2, 3.3, 8.2
source: GE093 | Python documentation | Python Software Foundation | library, sequence types | https://docs.python.org/3/library/stdtypes.html#common-sequence-operations
---

## Short answer

```python "In a list and in a text"
items = ["tea", "pie", "cake"]
print(items.index("pie"))
print("apple pie".find("pie"), "apple pie".find("jam"))
```
```output
1
6 -1
```

Counting begins at 0. If it isn't there, `find` gives -1, and `index` gives a `ValueError`.

## If it may not be there

```python "Look first"
items = ["tea", "pie", "cake"]
wanted = "jam"
print(items.index(wanted) if wanted in items else "not there")
```
```output
not there
```

## All the places, or the first that fits

```python "With enumerate"
items = [3, 12, 7, 20, 3]
print([place for place, item in enumerate(items) if item == 3])
print(next((place for place, item in enumerate(items) if item > 10), None))
```
```output
[0, 4]
1
```

If you have to look things up often, make a dictionary: `{item: place for place, item in enumerate(items)}`. That's much faster for a long list.
