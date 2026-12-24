---
title: How do I find all the numbers in a text?
summary: Use `re.findall(r"-?\d+(?:\.\d+)?", text)`, and make numbers of the pieces with `float`.
related: 7.1, how-to/turn-text-into-a-number
source: GE093 | Python documentation | Python Software Foundation | Regular expression guide | https://docs.python.org/3/howto/regex.html
---

## Short answer

```python "With decimals and a minus"
import re

text = "From -3.5 to 12 degrees, 40 percent chance of rain."
pieces = re.findall(r"-?\d+(?:\.\d+)?", text)
print(pieces)
print([float(piece) for piece in pieces])
```
```output
['-3.5', '12', '40']
[-3.5, 12.0, 40.0]
```

- `-?` is a minus, or nothing.
- `\d+` is one or more digits.
- `(?:\.\d+)?` is a dot with digits, or nothing.

## Only whole numbers, or only the first

```values "Smaller questions"
import re
text = "Room 12, floor 3"
---
re.findall(r"\d+", text) :: ['12', '3'] :: whole numbers
int(re.search(r"\d+", text).group()) :: 12 :: the first one
re.findall(r"floor (\d+)", text) :: ['3'] :: only after this word
```

`search` gives `None` if there's no number, so check for that first.

## With commas

In `1,234.50`, take the commas out before you call `float`: `float("1,234.50".replace(",", ""))`. In many countries it's the other way around: `1.234,50`. You need to know which of the two you have.
