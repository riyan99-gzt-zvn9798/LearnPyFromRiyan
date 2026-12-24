---
title: How do I sort a dictionary by its values?
summary: `dict(sorted(d.items(), key=lambda pair: pair[1], reverse=True))`
related: 3.5, 3.10, how-to/sort-a-list-of-dictionaries, how-to/find-the-largest-items
source: GE093 | Python documentation | Python Software Foundation | howto, Sorting Techniques | https://docs.python.org/3/howto/sorting.html
---

## Short answer

```python "Highest first"
points = {"Ana": 12, "Bo": 30, "Cleo": 21}

ranking = dict(sorted(points.items(), key=lambda pair: pair[1], reverse=True))
print(ranking)
for place, (name, score) in enumerate(ranking.items(), start=1):
    print(place, name, score)
```
```output
{'Bo': 30, 'Cleo': 21, 'Ana': 12}
1 Bo 30
2 Cleo 21
3 Ana 12
```

`items()` gives pairs of a key and a value. `pair[1]` is the value. A dictionary keeps the order in which you put things in, so the result stays sorted.

## Only the best one, or the names

```python "Without sorting everything"
points = {"Ana": 12, "Bo": 30, "Cleo": 21}
print(max(points, key=points.get))
print(sorted(points, key=points.get))
```
```output
Bo
['Ana', 'Cleo', 'Bo']
```

## With equal values

Sort by the value first, and then by the name:

```python "Two keys"
points = {"Zoë": 30, "Ana": 12, "Bo": 30}
print(sorted(points.items(), key=lambda pair: (-pair[1], pair[0])))
```
```output
[('Bo', 30), ('Zoë', 30), ('Ana', 12)]
```

The minus turns the order of the numbers round, and leaves that of the names as it is.
