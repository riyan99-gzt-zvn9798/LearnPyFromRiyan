---
title: How do I find words that are nearly the same?
summary: Use `difflib.get_close_matches(typed, words)`.
related: 8.13, 9.16
source: GE093 | Python documentation | Python Software Foundation | library, difflib | https://docs.python.org/3/library/difflib.html#difflib.get_close_matches
---

## Short answer

```python "Did you mean ...?"
from difflib import get_close_matches

commands = ["install", "uninstall", "update", "list", "search"]

for typed in ["instal", "serch", "dance"]:
    close = get_close_matches(typed, commands, n=1)
    print(typed, "->", close[0] if close else "no idea")
```
```output
instal -> install
serch -> search
dance -> no idea
```

`n` is how many you want at most. With `cutoff=0.8` it gets stricter. Normally that's 0.6, and 1 means exactly the same.

## How much alike are two texts?

```values "From 0 to 1"
from difflib import SequenceMatcher
alike = lambda a, b: round(SequenceMatcher(None, a, b).ratio(), 2)
---
alike("cake", "lake") :: 0.75 :: three of the four letters
alike("tea", "tea") :: 1.0 :: the same
alike("tea", "Tea") :: 0.67 :: capitals count, so use `.lower()` first
```

Lesson [[8.13|8.13]] shows how to count the number of changes between two words yourself.
