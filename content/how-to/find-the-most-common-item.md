---
title: How do I count things and find the most common one?
summary: Use `Counter` from `collections`, and its method `most_common`.
related: 3.5, 7.1
source: GE093 | Python documentation | Python Software Foundation | collections.Counter | https://docs.python.org/3/library/collections.html#collections.Counter
---

## Short answer

```python "Count the votes"
from collections import Counter

votes = ["tea", "soup", "tea", "cake", "soup", "tea"]
counts = Counter(votes)

print(counts["tea"])
print(counts.most_common(1))
print(counts.most_common(2))
```
```output
3
[('tea', 3)]
[('tea', 3), ('soup', 2)]
```

`most_common` gives a list of pairs, from the most to the least. For only the name of the winner: `counts.most_common(1)[0][0]`.

## Count one thing only

```values "Lists and strings can do this themselves"
votes = ["tea", "soup", "tea"]
---
votes.count("tea") :: 2 :: in a list
"banana".count("a") :: 3 :: in a string
```

## Words in a text

```python "The words you use most"
from collections import Counter

text = "To be, or not to be: that is the question."
words = [w.strip(".,:;!?").lower() for w in text.split()]
print(Counter(words).most_common(2))
```
```output
[('to', 2), ('be', 2)]
```
