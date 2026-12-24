---
id: 9.2
title: Selecting from arrays
summary: Pick rows, columns, or everything that fits a condition.
before: NumPy arrays (lesson 9.1) and slices (lesson 3.1)
related: 3.1, 3.6, 9.1, 9.3, 9.5
source: NU003 | NumPy user guide | NumPy developers | Indexing on ndarrays, and Copies and views | https://numpy.org/doc/stable/user/basics.indexing.html
source: GE099 | Python for Data Analysis, 3rd edition | Wes McKinney | chapter 4, NumPy Basics | https://wesmckinney.com/book/numpy-basics.html
---

## What it is and when to use it

You have a table with a thousand measurements. You want the third column. Or only the rows of March. Or everything above 30 degrees. In NumPy you say that between square brackets, in one go.

There are three ways:

- **slices**, as with lists, but for rows and columns at the same time
- **masks**: a condition, such as `heat[heat > 30]`
- **lists of positions**: `heat[[0, 5, 9]]`

There's one thing to know about them: a slice of an array isn't a copy. It's a window on the same numbers. That saves memory, and it surprises everybody once.

## The syntax

```syntax
table[1, 2]
table[1]
table[:, 0]
table[0:2, 1:]
table[table > 5]
table[[0, 2]]
---
table[1, 2] :: Row 1, column 2. One pair of brackets, with a comma.
table[1] :: The whole of row 1.
table[:, 0] :: All rows, and of those column 0. So that's the first column.
table[0:2, 1:] :: Rows 0 and 1, from column 1 on.
table[table > 5] :: All numbers above 5, in one row. The condition is a **mask**.
table[[0, 2]] :: Rows 0 and 2.
```

### Conditions

| You want | You write |
|---|---|
| both | `a[(a > 2) & (a < 8)]` |
| one of them | `a[(a < 2) \| (a > 8)]` |
| the opposite | `a[~(a > 2)]` |
| where it's true | `np.flatnonzero(a > 2)` |
| this or that | `np.where(a > 2, "high", "low")` |
| how many | `(a > 2).sum()` |

With `&` and `|`, the brackets around each condition are required. The words `and` and `or` don't work here.

## See it happen

```picture "Four ways to select"
import numpy as np
t = np.arange(1, 13).reshape(3, 4)
a = t[1]
b = t[:, 2]
c = t[0:2, 1:3]
d = t[t > 8]
---
def draw(line, v, stack):
    if line < 2:
        return None
    t = v["t"]
    where = {2: [], 3: [(1, c) for c in range(4)], 4: [(r, 2) for r in range(3)], 5: [(r, c) for r in (0, 1) for c in (1, 2)], 6: [(r, c) for r in range(3) for c in range(4) if t[r, c] > 8]}[line]
    pic = grid(t.tolist(), size=32, heads=[0, 1, 2, 3], sides=[0, 1, 2], good=where)
    got = v.get({3: "a", 4: "b", 5: "c", 6: "d"}.get(line))
    if got is not None:
        rows = got.tolist() if got.ndim == 2 else [got.tolist()]
        pic = pic + words("you get") + grid(rows, size=30)
    return pic
---
- A table of 3 rows and 4 columns. The numbers at the edges are the positions.
- `t[1]` is row 1.
- `t[:, 2]` is column 2. It comes out as an ordinary row of numbers.
- `t[0:2, 1:3]` is a block: rows 0 and 1, columns 1 and 2.
- `t[t > 8]` takes everything above 8, from anywhere in the table.
```

## Examples

### Rows and columns

```python "Parts of a table"
import numpy as np

sales = np.array([
    [12, 15, 9, 20],
    [7, 8, 14, 11],
    [30, 25, 28, 33],
])
print("last row:", sales[-1])
print("first column:", sales[:, 0])
print("last two weeks:")
print(sales[:, -2:])
print("one number:", sales[1, 2])
```
```output
last row: [30 25 28 33]
first column: [12  7 30]
last two weeks:
[[ 9 20]
 [14 11]
 [28 33]]
one number: 14
```

### Masks

```python "Only what fits"
import numpy as np

temperatures = np.array([12, 31, 28, 35, 19, 33])
hot = temperatures > 30
print(hot)
print(temperatures[hot])
print("hot days:", hot.sum(), "- which ones:", np.flatnonzero(hot))
print(temperatures[(temperatures > 15) & (temperatures < 32)])
print(np.where(temperatures > 30, "stay in", "go out"))
```
```output
[False  True False  True False  True]
[31 35 33]
hot days: 3 - which ones: [1 3 5]
[31 28 19]
['go out' 'stay in' 'go out' 'stay in' 'go out' 'stay in']
```

A mask is an array too, with `True` and `False`. If you add it up, each `True` counts as 1.

### Change what you select

```python "All the wrong values at once"
import numpy as np

readings = np.array([20.1, -999, 21.4, 19.8, -999])
readings[readings == -999] = np.nan
print(readings)
print("average:", np.nanmean(readings).round(2))

pixels = np.array([[250, 120], [90, 300]])
pixels[pixels > 255] = 255
print(pixels)
```
```output
[20.1  nan 21.4 19.8  nan]
average: 20.43
[[250 120]
 [ 90 255]]
```

`np.nan` means "not a number", and it's used for a missing value. An ordinary `mean` with a `nan` in it gives `nan`. `nanmean` skips them.

### A realistic one: a picture is a table

```python "Draw, crop and turn"
import numpy as np

picture = np.zeros((6, 8), dtype=int)
picture[1:5, 1:3] = 1
picture[4, 1:7] = 1
picture[1:3, 5:7] = 2

def show(array):
    for row in array:
        print("".join(".#o"[value] for value in row))
    print()

show(picture)
show(picture[1:5, 1:7][:, ::-1])
print("colours:", np.unique(picture), "- painted:", (picture > 0).mean().round(2))
```
```output
........
.##..oo.
.##..oo.
.##.....
.######.
........

oo..##
oo..##
....##
######

colours: [0 1 2] - painted: 0.33
```

A real photo is the same, with a million cells and three layers: red, green and blue. Cropping is a slice, `[:, ::-1]` is a mirror, and `picture.T` turns rows into columns.

> **Try this:** make a frame of 2's around the whole picture, with four assignments.

## Common mistakes

### A slice isn't a copy

```python wrong "The original changes too"
import numpy as np

scores = np.array([5, 6, 7, 8])
first = scores[:2]
first[0] = 100
print(scores)
```
```output
[100   6   7   8]
```

`first` is a **view** on the same numbers. (With a list, a slice is a copy.) If you want to change something without touching the original, ask for a copy:

```python fixed "A real copy"
import numpy as np

scores = np.array([5, 6, 7, 8])
first = scores[:2].copy()
first[0] = 100
print(scores)
```
```output
[5 6 7 8]
```

With a mask or a list of positions, you do get a copy.

### `and` between conditions

```python wrong "It wants one answer"
import numpy as np

a = np.array([1, 5, 9])
print(a[a > 2 and a < 8])
```
```output
Traceback (most recent call last):
  File "main.py", line 4, in <module>
    print(a[a > 2 and a < 8])
            ^^^^^^^^^^^^^^^
ValueError: The truth value of an array with more than one element is ambiguous. Use a.any() or a.all()
```

`and` wants to know if the whole array is true, and there's no answer to that. Use `&`, with brackets: `a[(a > 2) & (a < 8)]`.

### Row and column mixed up

`table[2, 0]` is row 2, column 0. First down, then across. For points in a picture, that's the other way around than the `(x, y)` you may be used to.

## Exercises

::: exercise select-parts "Four selections"
Write `parts(table)`. It returns a tuple with: the last column, the first two rows, the number at the bottom right, and every other row (0, 2, 4 ...).

```starter
import numpy as np

def parts(table):
    return table, table, table, table

for part in parts(np.arange(12).reshape(4, 3)):
    print(part)
```
hint: `table[:, -1]`, `table[:2]`, `table[-1, -1]`
hint: Every other row is a slice with a step: `table[::2]`.
```solution
import numpy as np

def parts(table):
    return table[:, -1], table[:2], table[-1, -1], table[::2]

for part in parts(np.arange(12).reshape(4, 3)):
    print(part)
```

```tests
_t = np.arange(12).reshape(4, 3)
_a, _b, _c, _d = parts(_t)
# The last column
assert np.array_equal(_a, [2, 5, 8, 11]), f"The first one is {_a}."
# The first two rows
assert np.array_equal(_b, [[0, 1, 2], [3, 4, 5]]), f"The second one is {_b.tolist()}."
# The number at the bottom right
assert np.array_equal(_c, 11), f"The third one is {_c}."
# Every other row
assert np.array_equal(_d, [[0, 1, 2], [6, 7, 8]]), f"The fourth one is {_d.tolist()}."
```
```wrong
import numpy as np

def parts(table):
    return table[-1], table[:, :2], table[-1, -1], table[:, ::2]
```
:::

::: exercise clip-outliers "Out of range"
Write `clean(values, low, high)`. It returns a **new** array in which everything below `low` or above `high` has become `nan`. The original doesn't change.

```starter
import numpy as np

def clean(values, low, high):
    values[values < low] = np.nan
    return values

print(clean(np.array([5.0, -3.0, 99.0, 20.0]), 0, 50))
```
hint: Begin with a copy: `values.astype(float)` makes one, and it also makes room for `nan` if they were whole numbers.
hint: `(result < low) | (result > high)`
```solution
import numpy as np

def clean(values, low, high):
    result = values.astype(float)
    result[(result < low) | (result > high)] = np.nan
    return result

print(clean(np.array([5.0, -3.0, 99.0, 20.0]), 0, 50))
```

```tests
_v = np.array([5.0, -3.0, 99.0, 20.0])
_got = clean(_v, 0, 50)
# Too low and too high
assert np.array_equal(_got, [5, np.nan, np.nan, 20], equal_nan=True), f"I got {_got}."
# The original stays the same
assert np.array_equal(_v, [5, -3, 99, 20]), "The original array changed."
# Whole numbers too
assert np.array_equal(clean(np.array([1, 100]), 0, 50), [1, np.nan], equal_nan=True)
```
```wrong
import numpy as np

def clean(values, low, high):
    values[(values < low) | (values > high)] = np.nan
    return values
```
:::

::: exercise best-rows "Who passed?"
`scores` is a table with a row for each student and a column for each test. Write `passed(names, scores, minimum)`. It returns a list with the names of the students who have at least `minimum` for **every** test.

```starter
import numpy as np

def passed(names, scores, minimum):
    return names

names = ["Ana", "Bo", "Cleo"]
print(passed(names, np.array([[6, 8], [5, 9], [7, 7]]), 6))
```
hint: `scores >= minimum` is a table with True and False.
hint: `.all(axis=1)` tells, for each row, if everything in it is true. Make an array of the names, and use that as a mask.
```solution
import numpy as np

def passed(names, scores, minimum):
    good = (scores >= minimum).all(axis=1)
    return np.array(names)[good].tolist()

names = ["Ana", "Bo", "Cleo"]
print(passed(names, np.array([[6, 8], [5, 9], [7, 7]]), 6))
```

```tests
_s = np.array([[6, 8], [5, 9], [7, 7]])
# Two of the three
assert passed(["Ana", "Bo", "Cleo"], _s, 6) == ["Ana", "Cleo"], f"I got {passed(['Ana', 'Bo', 'Cleo'], _s, 6)}."
# Nobody, and everybody
assert passed(["Ana", "Bo", "Cleo"], _s, 9) == [] and len(passed(["Ana", "Bo", "Cleo"], _s, 1)) == 3
```
```wrong
import numpy as np

def passed(names, scores, minimum):
    good = scores.mean(axis=1) >= minimum
    return np.array(names)[good].tolist()
```
:::

## Quiz

```quiz
? What does `table[:, 1]` give?
- Row 1 :: That's `table[1]`.
+ Column 1 :: All rows (`:`), and of each the number in column 1.
- The first two columns :: That's `table[:, :2]`.

? What does this print?
| import numpy as np
| a = np.array([3, 8, 5])
| b = a[1:]
| b[0] = 0
| print(a)
- `[3 8 5]` :: That's how it would be with a list.
+ `[3 0 5]` :: `b` is a window on the same numbers.
- `[0 8 5]` :: `b[0]` is the 8, not the 3.

? How do you select the numbers between 10 and 20?
- `a[10 < a < 20]` :: That gives an error, just like `and`.
+ `a[(a > 10) & (a < 20)]` :: Two masks, joined with `&`.
- `a[10:20]` :: Those are positions, not values.
```
