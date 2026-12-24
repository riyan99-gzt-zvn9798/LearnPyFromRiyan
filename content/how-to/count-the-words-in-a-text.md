---
title: How do I count the words in a text?
summary: `len(text.split())` is how many. `Counter(words)` is how often each one occurs.
related: 3.5, 7.1, 7.3, how-to/find-the-most-common-item
source: GE093 | Python documentation | Python Software Foundation | library, collections.Counter | https://docs.python.org/3/library/collections.html#collections.Counter
---

## Short answer

```python "How many"
text = """The tea is hot.
The cake is gone."""
print(len(text.split()), "words,", len(text.splitlines()), "lines,", len(text), "signs")
```
```output
8 words, 2 lines, 33 signs
```

`split()` without anything between the brackets cuts at every space and new line, however many there are in a row.

## How often each word occurs

```python "Without signs, and without capitals"
import re
from collections import Counter

text = "The tea is hot. The cake is gone! Is the tea still hot?"
words = re.findall(r"[a-z']+", text.lower())
for word, count in Counter(words).most_common(3):
    print(count, word)
```
```output
3 the
3 is
2 tea
```

For other languages than English, use `r"[^\W\d_]+"` as the pattern. That's: all letters, also é and ø.
