---
title: How do I turn a list into text?
summary: Use `", ".join(items)`. The items must be strings.
related: 1.8, 3.1, how-to/print-without-a-new-line
source: GE093 | Python documentation | Python Software Foundation | the str.join method | https://docs.python.org/3/library/stdtypes.html#str.join
---

## Short answer

```python "With a comma in between"
names = ["Ana", "Bo", "Cleo"]
print(", ".join(names))
print("".join(["a", "b", "c"]))
```
```output
Ana, Bo, Cleo
abc
```

You call `join` on the text that goes **between** the items.

## A list of numbers

`join` only takes strings. Turn the numbers into strings first:

```python "Numbers"
numbers = [3, 14, 15]
print(" - ".join(str(n) for n in numbers))
```
```output
3 - 14 - 15
```

## With "and" before the last one

```python "As you'd write it"
names = ["Ana", "Bo", "Cleo"]
print(", ".join(names[:-1]) + " and " + names[-1])
```
```output
Ana, Bo and Cleo
```

## Only to print it

`print(*names, sep=", ")` does it without `join`, and also takes numbers.

The other direction is `split`: `"Ana, Bo".split(", ")` gives a list.
