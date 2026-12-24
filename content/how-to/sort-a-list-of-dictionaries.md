---
title: How do I sort a list of dictionaries?
summary: Give `sorted` a `key` that picks the value to sort by.
related: 3.8, 3.10, how-to/sort-a-list
source: GE093 | Python documentation | Python Software Foundation | Sorting techniques | https://docs.python.org/3/howto/sorting.html
---

## Short answer

```python "From young to old"
people = [
    {"name": "Ana", "age": 31},
    {"name": "Bo", "age": 8},
    {"name": "Cleo", "age": 24},
]

by_age = sorted(people, key=lambda person: person["age"])
for person in by_age:
    print(person["name"], person["age"])
```
```output
Bo 8
Cleo 24
Ana 31
```

Add `reverse=True` to start with the oldest. `from operator import itemgetter` and `key=itemgetter("age")` does the same.

## By two values

Return a tuple. The second value decides when the first is equal:

```python "The highest score, then the name"
players = [
    {"name": "Cleo", "score": 5},
    {"name": "Bo", "score": 9},
    {"name": "Ana", "score": 5},
]

for p in sorted(players, key=lambda p: (-p["score"], p["name"])):
    print(p["name"], p["score"])
```
```output
Bo 9
Ana 5
Cleo 5
```

The minus sign turns the order around for that number only.

## Some of them don't have the key

`person["age"]` stops with a `KeyError`. Use `person.get("age", 0)`, and they'll come first.
