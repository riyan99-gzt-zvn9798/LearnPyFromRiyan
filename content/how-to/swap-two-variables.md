---
title: How do I swap two variables?
summary: Write `a, b = b, a` on one line.
related: 1.4, 3.1
source: GE093 | Python documentation | Python Software Foundation | Expressions, the section on evaluation order | https://docs.python.org/3/reference/expressions.html#evaluation-order
---

## Short answer

```python "Swap in one line"
left = "tea"
right = "coffee"

left, right = right, left

print("left: ", left)
print("right:", right)
```
```output
left:  coffee
right: tea
```

Python looks up everything on the right of the `=` before it moves a name, so no value gets lost.

## Why two separate lines don't work

```python wrong "Both names end up at coffee"
left = "tea"
right = "coffee"

left = right
right = left

print(left, right)
```
```output
coffee coffee
```

After `left = right`, no name leads to `"tea"` any more. The second line can't bring it back.

## Swap two items in a list

The same line works for places in a list:

```python "Swap the first and the last"
queue = ["Ana", "Ben", "Cy"]
queue[0], queue[2] = queue[2], queue[0]
print(queue)
```
```output
['Cy', 'Ben', 'Ana']
```

## More than two

You can move any number of names at once, as long as both sides have the same number of values:

```python "Everyone moves up one place"
first, second, third = "Ana", "Ben", "Cy"
first, second, third = second, third, first
print(first, second, third)
```
```output
Ben Cy Ana
```
