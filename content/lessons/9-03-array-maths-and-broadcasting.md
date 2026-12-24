---
id: 9.3
title: Array maths and broadcasting
summary: Calculate with whole tables, also when their shapes are different.
before: NumPy arrays and selecting (lessons 9.1 and 9.2)
related: 9.1, 9.2, 9.12, 9.13
source: NU003 | NumPy user guide | NumPy developers | Broadcasting | https://numpy.org/doc/stable/user/basics.broadcasting.html
source: GE097 | Python Data Science Handbook | Jake VanderPlas | Computation on Arrays: Broadcasting | https://jakevdp.github.io/PythonDataScienceHandbook/02.05-computation-on-arrays-broadcasting.html
source: GE099 | Python for Data Analysis, 3rd edition | Wes McKinney | chapter 4, NumPy Basics | https://wesmckinney.com/book/numpy-basics.html
---

## What it is and when to use it

`prices * 1.05` works, though one side is a whole array and the other a single number. NumPy stretches the 1.05, as it were, until it fits. That's called **broadcasting**, and it goes further than single numbers. You can subtract a row of averages from a whole table, in one line.

Once you've got the hang of it, many loops disappear: comparing everything with everything, a multiplication table, distances between points, bringing columns to the same scale.

## The syntax

### Two rules

NumPy puts the two shapes below each other, starting at the **right**. Each pair must

1. be equal, or
2. have a 1 (or nothing) on one side. That side is then stretched.

| Left | Right | Result |
|---|---|---|
| `(3, 4)` | one number | `(3, 4)` |
| `(3, 4)` | `(4,)` | `(3, 4)`: the row is used for each row |
| `(3, 4)` | `(3, 1)` | `(3, 4)`: the column is used for each column |
| `(3, 1)` | `(4,)` | `(3, 4)`: everything with everything |
| `(3, 4)` | `(3,)` | an error: 4 and 3 don't fit |

### Make a column of a row

```syntax
column = row[:, np.newaxis]
table - table.mean(axis=1, keepdims=True)
---
row[:, np.newaxis] :: From shape `(3,)` to `(3, 1)`: the numbers are now below each other.
keepdims=True :: Keeps the shape `(3, 1)` instead of `(3,)`, so that it still fits the table.
```

### Functions for whole arrays

| Code | What it does |
|---|---|
| `np.sqrt(a)`, `np.exp(a)`, `np.log(a)` | for each number |
| `np.maximum(a, b)` | the larger of the two, place by place |
| `a.sum()`, `a.cumsum()` | total, running total |
| `np.diff(a)` | differences between neighbours |
| `a @ b` | matrix multiplication |
| `np.sort(a)`, `a.argsort()` | sorted, and the positions that would sort it |

## See it happen

```picture "Stretch the smaller one"
import numpy as np
table = np.array([[1, 2, 3], [4, 5, 6]])
row = np.array([10, 20, 30])
a = table + row
column = np.array([[100], [200]])
b = table + column
---
def draw(line, v, stack):
    t = v.get("table")
    if line == 2:
        return grid(t.tolist(), "table (2, 3)", size=32)
    if line == 3:
        return grid(t.tolist(), "table (2, 3)", size=32) + grid([v["row"].tolist()], "row (3,)", size=32, now=[(0, c) for c in range(3)])
    if line == 4:
        ghost = [[10, 20, 30], [10, 20, 30]]
        return grid(t.tolist(), "table", size=30) + grid(ghost, "+ row, stretched down", size=30, now=[(0, 0), (0, 1), (0, 2)], wait=[(1, 0), (1, 1), (1, 2)]) + grid(v["a"].tolist(), "= result", size=30, good=[(r, c) for r in (0, 1) for c in range(3)])
    if line == 5:
        return grid(t.tolist(), "table (2, 3)", size=32) + grid(v["column"].tolist(), "column (2, 1)", size=32, now=[(0, 0), (1, 0)])
    if line == 6:
        ghost = [[100] * 3, [200] * 3]
        return grid(t.tolist(), "table", size=30) + grid(ghost, "+ column, stretched to the right", size=30, now=[(0, 0), (1, 0)], wait=[(r, c) for r in (0, 1) for c in (1, 2)]) + grid(v["b"].tolist(), "= result", size=30, good=[(r, c) for r in (0, 1) for c in range(3)])
---
- A table with 2 rows and 3 columns.
- And one row of 3 numbers. The last numbers of the shapes are both 3, so it fits.
- The row is used for every row of the table. The dashed cells don't really exist. NumPy only acts as if.
- A column: 2 rows, and 1 column. The 1 can be stretched.
- Now it goes to the right.
```

## Examples

### Compared with the average

```python "Subtract a row, or a column"
import numpy as np

points = np.array([[8, 6, 7], [5, 9, 10], [8, 9, 4]])

per_test = points.mean(axis=0)
print(per_test)
print(points - per_test)

per_student = points.mean(axis=1, keepdims=True)
print((points - per_student).round(1))
```
```output
[7. 8. 7.]
[[ 1. -2.  0.]
 [-2.  1.  3.]
 [ 1.  1. -3.]]
[[ 1. -1.  0.]
 [-3.  1.  2.]
 [ 1.  2. -3.]]
```

Positive means: better than average. In the first, compared with the others on that test. In the second, compared with the student's own average.

### Everything with everything

```python "A table out of two rows"
import numpy as np

lengths = np.array([1, 2, 5])
widths = np.array([1, 2, 3, 4])

areas = lengths[:, np.newaxis] * widths
print(areas)
print("shape:", areas.shape)
```
```output
[[ 1  2  3  4]
 [ 2  4  6  8]
 [ 5 10 15 20]]
shape: (3, 4)
```

### Running totals and differences

```python "A bank account"
import numpy as np

changes = np.array([500, -120, -80, 300, -650])
balance = changes.cumsum()
print("balance:", balance)
print("lowest:", balance.min(), "after change", balance.argmin() + 1)

stock = np.array([100, 103, 101, 108])
print("per day:", np.diff(stock))
print("in percent:", (np.diff(stock) / stock[:-1] * 100).round(1))
```
```output
balance: [500 380 300 600 -50]
lowest: -50 after change 5
per day: [ 3 -2  7]
in percent: [ 3.  -1.9  6.9]
```

`stock[:-1]` is every day except the last, so each change is divided by the day before it.

### A realistic one: who lives closest?

```python "Distances without a loop"
import numpy as np

names = np.array(["Ana", "Bo", "Cleo", "Dee"])
homes = np.array([[0, 0], [3, 4], [6, 8], [1, 1]], dtype=float)

difference = homes[:, np.newaxis] - homes        # (4, 1, 2) - (4, 2) = (4, 4, 2)
distance = np.sqrt((difference ** 2).sum(axis=2))
print(distance.round(1))

np.fill_diagonal(distance, np.inf)               # nobody is their own neighbour
nearest = distance.argmin(axis=1)
for name, other in zip(names, names[nearest]):
    print(f"{name} lives closest to {other}")
```
```output
[[ 0.   5.  10.   1.4]
 [ 5.   0.   5.   3.6]
 [10.   5.   0.   8.6]
 [ 1.4  3.6  8.6  0. ]]
Ana lives closest to Dee
Bo lives closest to Dee
Cleo lives closest to Bo
Dee lives closest to Ana
```

For 1000 people, that's a million distances, in a few hundredths of a second. The shape in the comment is worth writing down: when broadcasting goes wrong, it's nearly always about a shape.

> **Try this:** find the two people who live farthest apart, with `np.unravel_index(distance.argmax(), distance.shape)`. (Do it before you fill the diagonal.)

## Common mistakes

### Shapes that don't fit

```python wrong "3 and 2"
import numpy as np

table = np.ones((2, 3))
per_row = np.array([10, 20])
print(table + per_row)
```
```output
Traceback (most recent call last):
  File "main.py", line 5, in <module>
    print(table + per_row)
          ~~~~~~^~~~~~~~~
ValueError: operands could not be broadcast together with shapes (2,3) (2,) 
```

NumPy compares from the right: 3 with 2. You wanted a number for each *row*, so it has to be a column:

```python fixed "Make a column of it"
import numpy as np

table = np.ones((2, 3))
per_row = np.array([10, 20])
print(table + per_row[:, np.newaxis])
```
```output
[[11. 11. 11.]
 [21. 21. 21.]]
```

### It fits, but it's not what you meant

```python wrong "Nine answers instead of three"
import numpy as np

predicted = np.array([1.0, 2.0, 3.0])
real = np.array([[1.0], [2.0], [4.0]])
print((predicted - real).shape)
```
```output
(3, 3)
```

A row and a column fit together, and give a whole table. There's no error, and the result is nonsense. When something looks odd, print the shapes.

### `*` isn't matrix multiplication

`a * b` multiplies place by place. For the multiplication from mathematics lessons, use `a @ b`.

## Exercises

::: exercise zero-to-one "From 0 to 1"
Write `scale(table)`. It brings each **column** to a scale from 0 to 1: subtract the lowest of the column, and divide by the difference between the highest and the lowest. No loops.

```starter
import numpy as np

def scale(table):
    return table / table.max()

print(scale(np.array([[10, 1], [20, 3], [30, 2]])))
```
hint: `table.min(axis=0)` gives the lowest of each column. It fits the table by itself.
```solution
import numpy as np

def scale(table):
    low, high = table.min(axis=0), table.max(axis=0)
    return (table - low) / (high - low)

print(scale(np.array([[10, 1], [20, 3], [30, 2]])))
```

```tests
# Two columns with different sizes
_got = scale(np.array([[10, 1], [20, 3], [30, 2]]))
assert np.allclose(_got, [[0, 0], [0.5, 1], [1, 0.5]]), f"I got {_got.tolist()}."
# Below zero too
assert np.allclose(scale(np.array([[-4.0], [4.0], [0.0]])), [[0], [1], [0.5]])
# No loops
assert "for " not in _source, "It can be done without a loop."
```
```wrong
import numpy as np

def scale(table):
    return (table - table.min()) / (table.max() - table.min())
```
:::

::: exercise times-table "Tables"
Write `times_table(n)`, which returns the multiplication table from 1 to `n` as an array with `n` rows and columns. No loops.

```starter
import numpy as np

def times_table(n):
    return np.ones((n, n))

print(times_table(3))
```
hint: `np.arange(1, n + 1)` as a row, times the same thing as a column.
```solution
import numpy as np

def times_table(n):
    numbers = np.arange(1, n + 1)
    return numbers[:, np.newaxis] * numbers

print(times_table(3))
```

```tests
# Up to 3
assert np.array_equal(times_table(3), [[1, 2, 3], [2, 4, 6], [3, 6, 9]]), f"I got {times_table(3).tolist()}."
# Up to 10
_t = times_table(10)
assert _t.shape == (10, 10) and _t[6, 7] == 56, "7 times 8 should be 56."
# No loops
assert "for " not in _source, "It can be done without a loop."
```
```wrong
import numpy as np

def times_table(n):
    return np.arange(1, n * n + 1).reshape(n, n)
```
:::

::: exercise nearest-shop "The nearest shop"
`people` has the shape `(n, 2)` and `shops` the shape `(m, 2)`: x and y. Write `nearest(people, shops)`. For each person, it returns the position of the nearest shop. No loops.

```starter
import numpy as np

def nearest(people, shops):
    return np.zeros(len(people), dtype=int)

people = np.array([[0, 0], [9, 9]])
shops = np.array([[10, 10], [1, 0], [5, 5]])
print(nearest(people, shops))
```
hint: `people[:, np.newaxis] - shops` has the shape `(n, m, 2)`: for each person and each shop, the difference in x and y.
hint: Square, and add up over `axis=2`. You don't need the square root to find the smallest one. Then `argmin(axis=1)`.
```solution
import numpy as np

def nearest(people, shops):
    difference = people[:, np.newaxis] - shops
    return (difference ** 2).sum(axis=2).argmin(axis=1)

people = np.array([[0, 0], [9, 9]])
shops = np.array([[10, 10], [1, 0], [5, 5]])
print(nearest(people, shops))
```

```tests
_s = np.array([[10, 10], [1, 0], [5, 5]])
# Two people
assert np.array_equal(nearest(np.array([[0, 0], [9, 9]]), _s), [1, 0]), f"I got {nearest(np.array([[0, 0], [9, 9]]), _s)}."
# More people than shops
assert np.array_equal(nearest(np.array([[4, 4], [0, 1], [6, 6], [20, 20]]), _s), [2, 1, 2, 0])
# The real distance, not only x
assert np.array_equal(nearest(np.array([[5, 5]]), np.array([[10, 0], [6, 6]])), [1]), "Look at x and y together."
# No loops
assert "for " not in _source, "It can be done without a loop."
```
```wrong
import numpy as np

def nearest(people, shops):
    difference = people[:, np.newaxis] - shops
    return np.abs(difference.sum(axis=2)).argmin(axis=1)
```
:::

## Quiz

```quiz
? A table has the shape `(5, 3)`. What can you add to it?
+ An array with the shape `(3,)` :: 3 and 3 fit. It's used for each of the 5 rows.
- An array with the shape `(5,)` :: From the right, that's 3 against 5.
- Only another table of `(5, 3)` :: That works too, but it isn't the only thing.

? What does this print?
| import numpy as np
| a = np.array([1, 2, 3])
| b = np.array([[10], [20]])
| print((a + b).shape)
- `(3,)` :: `b` has two rows, so the result has too.
+ `(2, 3)` :: The row is stretched down, and the column to the right.
- `(2, 1)` :: Both are stretched.

? What is `keepdims=True` for?
- It makes the calculation more exact :: The numbers are the same.
+ The result keeps its shape, so it still fits the table for the next step :: `(3, 1)` instead of `(3,)`.
- It keeps the original from changing :: `mean` never changes the original.
```
