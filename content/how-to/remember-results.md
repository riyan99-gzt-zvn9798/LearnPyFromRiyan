---
title: How do I keep a function from doing the same work twice?
summary: Put `@functools.cache` above it. It remembers the answer for each argument.
related: 6.6, 8.13
source: GE093 | Python documentation | Python Software Foundation | library, functools.cache | https://docs.python.org/3/library/functools.html#functools.cache
---

## Short answer

```python "Only the first time"
from functools import cache

@cache
def price(product):
    print(f"(looking up {product})")
    return len(product) * 1.5

print(price("tea"), price("tea"), price("cake"))
```
```output
(looking up tea)
(looking up cake)
4.5 4.5 6.0
```

## When does it work?

- The same argument must always give the same answer. Don't use it for the weather or the time.
- The arguments must be usable as a key: texts, numbers and tuples, but no lists.

If there can be a great many different arguments, use `@lru_cache(maxsize=1000)`. That one forgets what was used longest ago. `price.cache_clear()` forgets everything.

## For an attribute of an object

```python "cached_property"
from functools import cached_property

class Album:
    def __init__(self, songs):
        self.songs = songs

    @cached_property
    def length(self):
        print("(adding up)")
        return sum(self.songs)

album = Album([210, 185])
print(album.length, album.length)
```
```output
(adding up)
395 395
```
