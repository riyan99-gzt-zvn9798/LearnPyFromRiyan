---
title: How do I keep only some items of a list?
summary: Use a comprehension with `if`, such as `[n for n in numbers if n > 10]`.
related: 3.9, 3.3
source: GE093 | Python documentation | Python Software Foundation | tutorial, section 5.1.3, List comprehensions | https://docs.python.org/3/tutorial/datastructures.html#list-comprehensions
---

## Short answer

```python "Only the big ones"
numbers = [4, 25, 11, 8]
big = [n for n in numbers if n > 10]
print(big)
```
```output
[25, 11]
```

This makes a new list. To change the list itself, so that other names for it see it too, write `numbers[:] = [...]`.

## Other questions

```values "The condition can be anything"
words = ["tea", "", "cake", "pie"]
skip = {"pie"}
---
[w for w in words if w] :: ['tea', 'cake', 'pie'] :: without the empty ones
[w for w in words if "a" in w] :: ['tea', 'cake'] :: with an a in it
[w for w in words if w not in skip] :: ['tea', '', 'cake'] :: except these
next((w for w in words if len(w) > 3), None) :: 'cake' :: only the first one that fits, or `None`
```

## Don't remove while you loop

`for n in numbers: if n < 10: numbers.remove(n)` skips items, because the rest moves up. Lesson [[3.3|3.3]] shows it step by step.
