---
title: How do I split a text at several different signs?
summary: `re.split(r"[,;]\s*", text)`
related: 1.6, 7.1, 4.6
source: GE093 | Python documentation | Python Software Foundation | library, re.split | https://docs.python.org/3/library/re.html#re.split
---

## Short answer

```python "Commas, semicolons and spaces"
import re

text = "tea, pie;cake ;  jam"
print(re.split(r"\s*[,;]\s*", text))
```
```output
['tea', 'pie', 'cake', 'jam']
```

Between `[` and `]` are the signs at which it's cut. `\s*` takes the spaces around them along.

## With only one kind of sign

You don't need a pattern for that:

```python "Plain split"
print("tea,pie,,cake".split(","))
print("name: Ana: Silva".split(": ", 1))
print("key=value=more".partition("="))
print("  many   spaces here ".split())
```
```output
['tea', 'pie', '', 'cake']
['name', 'Ana: Silva']
('key', '=', 'value=more')
['many', 'spaces', 'here']
```

- Two commas in a row give an empty text between them.
- With a number behind it, it only cuts that many times.
- `partition` always gives three parts: what's before the sign, the sign itself, and the rest.

If it's a line from a CSV file, use the module `csv` ([[4.6|lesson 4.6]]): there may be a comma in quotes in it.
