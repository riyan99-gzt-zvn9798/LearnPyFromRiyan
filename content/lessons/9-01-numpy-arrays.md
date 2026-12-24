---
id: 9.1
title: NumPy arrays
summary: Work with thousands of numbers at once, without writing loops.
before: lists, loops and importing modules
related: 3.1, 6.11, 7.11, 9.2, 9.3
source: NU003 | NumPy user guide | NumPy developers | NumPy: the absolute basics for beginners | https://numpy.org/doc/stable/user/absolute_beginners.html
source: GE099 | Python for Data Analysis, 3rd edition | Wes McKinney | chapter 4, NumPy Basics | https://wesmckinney.com/book/numpy-basics.html
---

## What it is and when to use it

You want to raise 10,000 prices by 5 percent. With a list, you write a loop, and Python looks at each number separately. With **NumPy**, you write `prices * 1.05`, and it's done, often fifty times as fast.

NumPy's main thing is the **array**: a row or a grid of numbers that are all of the same type. Because of that, the numbers can sit right next to each other in memory, and a fast piece of C code can run over them.

Nearly everything for data in Python is built on it: pandas, charts, machine learning, image processing. You'd use it directly for measurements, images, sound, statistics and simulations.

For a shopping list, or for things of different types, an ordinary list is better.

Install it on your own computer with `python -m pip install numpy`. In the code boxes on this page, it's loaded when you press Run. The first time, that takes a few seconds.

## The syntax

```syntax
import numpy as np

prices = np.array([2.5, 18, 12])
table = np.array([[1, 2, 3], [4, 5, 6]])
dearer = prices * 1.05
---
import numpy as np :: Everyone calls it `np`.
np.array([2.5, 18, 12]) :: Makes an array out of a list.
[[1, 2, 3], [4, 5, 6]] :: A list of lists gives a table with rows and columns.
prices * 1.05 :: Calculates with each number. You get a new array.
```

```values "What can you ask an array?"
import numpy as np
table = np.array([[1, 2, 3], [4, 5, 6]])
---
table.shape :: (2, 3) :: 2 rows and 3 columns
table.ndim :: 2 :: the number of dimensions
table.size :: 6 :: how many numbers in all
len(table) :: 2 :: the number of rows
np.array([1.5, 2]).dtype.name :: 'float64' :: the type of all the numbers in it
table.tolist() :: [[1, 2, 3], [4, 5, 6]] :: back to ordinary lists
```

### Other ways to make one

| Code | Gives |
|---|---|
| `np.zeros(3)` | `[0. 0. 0.]` |
| `np.ones((2, 3))` | 2 rows of 3 ones |
| `np.arange(0, 10, 2)` | `[0 2 4 6 8]`, like `range` |
| `np.linspace(0, 1, 5)` | 5 numbers, evenly spread from 0 to 1 |
| `np.full(3, 7)` | `[7 7 7]` |
| `rng.normal(size=100)` | 100 random numbers, after `rng = np.random.default_rng(1)` |

## See it happen

```picture "One row, or a table"
---
def dims(cells, w, h, texts):
    pic = grid(cells, size=34)
    return pic + words(texts[0]) + words(texts[1], "dim")
steps = [
    dims([[5, 2, 8, 1]], 4, 1, ["shape (4,)", "np.array([5, 2, 8, 1])"]),
    dims([[1, 2, 3], [4, 5, 6]], 3, 2, ["shape (2, 3)", "2 rows, 3 columns"]),
    dims([[1, 2], [3, 4], [5, 6]], 2, 3, ["shape (3, 2)", "table.reshape(3, 2)"]),
    dims([[1, 2, 3, 4, 5, 6]], 6, 1, ["shape (6,)", "table.ravel()"]),
]
---
- One dimension: a row of numbers. The shape has one number in it, and a comma.
- Two dimensions: first the rows, and then the columns.
- `reshape` puts the same six numbers in another form. The number of cells has to stay the same.
- `ravel` puts everything in one row again.
```

## Examples

### Calculate with everything at once

```python "No loop in sight"
import numpy as np

prices = np.array([2.5, 18, 12, 3.2])
amounts = np.array([4, 1, 2, 10])

totals = prices * amounts
print(totals)
print("Together:", totals.sum())
print("Average price:", prices.mean())
print("Rounded up:", np.ceil(prices))
```
```output
[10. 18. 24. 32.]
Together: 84.0
Average price: 8.925
Rounded up: [ 3. 18. 12.  4.]
```

Two arrays of the same length are multiplied pair by pair: the first with the first, and so on.

### How much faster?

```python "Against a loop"
import timeit
import numpy as np

numbers = list(range(100_000))
array = np.arange(100_000, dtype=float)

loop = min(timeit.repeat(lambda: [n * 1.05 for n in numbers], number=5, repeat=3))
fast = min(timeit.repeat(lambda: array * 1.05, number=5, repeat=3))
print("At least 5 times as fast:", loop > 5 * fast)
```
```output
At least 5 times as fast: True
```

On a normal computer it's more like 50 times. This is called **vectorising**: you say what should happen to the whole array, and NumPy does the loop.

### One type for everything

```python "Watch the type"
import numpy as np

print(np.array([1, 2, 3.5]))
print(np.array([1, "two", 3]))

whole = np.array([1, 2, 3])
whole[0] = 9.99
print(whole)

print(whole.astype(float) / 2)
```
```output
[1.  2.  3.5]
['1' 'two' '3']
[9 2 3]
[4.5 1.  1.5]
```

One `3.5` makes everything a float. One text makes everything text. And if an array holds whole numbers, 9.99 is cut off without a warning. `astype` makes a new array with another type.

### A realistic one: a week of temperatures

```python "A table with rows and columns"
import numpy as np

# rows: morning, afternoon, evening. columns: Monday to Sunday
celsius = np.array([
    [12, 13, 11, 9, 10, 14, 15],
    [19, 21, 18, 14, 16, 22, 24],
    [15, 16, 14, 11, 12, 17, 19],
])

print("shape:", celsius.shape)
print("average per day:", celsius.mean(axis=0).round(1))
print("average per part of the day:", celsius.mean(axis=1).round(1))
print("warmest:", celsius.max(), "- largest difference on one day:", (celsius.max(axis=0) - celsius.min(axis=0)).max())
print("in Fahrenheit, on Monday:", (celsius * 9 / 5 + 32)[:, 0])
```
```output
shape: (3, 7)
average per day: [15.3 16.7 14.3 11.3 12.7 17.7 19.3]
average per part of the day: [12.  19.1 14.9]
warmest: 24 - largest difference on one day: 9
in Fahrenheit, on Monday: [53.6 66.2 59. ]
```

`axis=0` goes down through the rows, so you get one number for each column. `axis=1` goes across the columns, so you get one for each row. A way to remember it: the axis you name is the one that disappears.

> **Try this:** on which day was the afternoon warmest? `celsius[1].argmax()` gives the position.

## Common mistakes

### A list isn't an array

```python wrong "Twice as long, not twice as much"
prices = [2.5, 18, 12]
print(prices * 2)
```
```output
[2.5, 18, 12, 2.5, 18, 12]
```

For a list, `* 2` repeats it. Make an array of it first: `np.array(prices) * 2`.

### Rows of different lengths

```python wrong "Not a rectangle"
import numpy as np

print(np.array([[1, 2, 3], [4, 5]]))
```
```output
Traceback (most recent call last):
  File "main.py", line 3, in <module>
    print(np.array([[1, 2, 3], [4, 5]]))
          ~~~~~~~~^^^^^^^^^^^^^^^^^^^^^
ValueError: setting an array element with a sequence. The requested array has an inhomogeneous shape after 1 dimensions. The detected shape was (2,) + inhomogeneous part.
```

An array is always a full rectangle.

### A loop over an array

```python wrong "Slow and long"
import numpy as np

numbers = np.array([1.0, 2.0, 3.0])
result = np.zeros(3)
for i in range(len(numbers)):
    result[i] = numbers[i] ** 2 + 1
print(result)
```
```output
[ 2.  5. 10.]
```

It works, but you lose everything that makes NumPy fast. Write `numbers ** 2 + 1`.

### Numbers that don't fit

Whole numbers in an array have a limit. Usually that's 64 bits, up to about 9 × 10¹⁸. But with `dtype="int8"`, it's 127, and `127 + 1` becomes `-128`. (In the browser, whole numbers have 32 bits, so there the limit is about 2 thousand million.) When in doubt, use floats.

## Exercises

::: exercise fahrenheit-array "All at once"
Write `to_celsius(fahrenheit)`. It gets a list or an array of temperatures, and returns an array in Celsius: subtract 32, and multiply by 5/9. Round to 1 decimal. Don't use a loop.

```starter
import numpy as np

def to_celsius(fahrenheit):
    return fahrenheit

print(to_celsius([32, 212, 70]))
```
hint: First make an array of it, because it may be a list: `np.array(fahrenheit)`.
hint: `.round(1)` works for the whole array.
```solution
import numpy as np

def to_celsius(fahrenheit):
    return ((np.array(fahrenheit) - 32) * 5 / 9).round(1)

print(to_celsius([32, 212, 70]))
```

```tests
# A list of three
_got = to_celsius([32, 212, 70])
assert isinstance(_got, np.ndarray), "Return an array."
assert _got.tolist() == [0, 100, 21.1], f"I got {_got}."
# A table works too
assert to_celsius(np.array([[32, 50], [212, 14]])).tolist() == [[0, 10], [100, -10]], "With a table as input, a table should come out."
# No loop
assert "for " not in _source, "Calculate with the whole array at once."
```
```wrong
import numpy as np

def to_celsius(fahrenheit):
    return np.array([round((f - 32) * 5 / 9, 1) for f in fahrenheit])
```
:::

::: exercise grade-table "Points per student"
In `points`, each row is a student, and each column a test. Write `report(points)`. It returns two arrays: the total for each student, and the average for each test.

```starter
import numpy as np

def report(points):
    return points.sum(), points.mean()

points = np.array([[8, 6, 7], [5, 9, 10]])
print(report(points))
```
hint: One total per row: add up across the columns, so `axis=1`.
hint: One average per column: `axis=0`.
```solution
import numpy as np

def report(points):
    return points.sum(axis=1), points.mean(axis=0)

points = np.array([[8, 6, 7], [5, 9, 10]])
print(report(points))
```

```tests
_totals, _averages = report(np.array([[8, 6, 7], [5, 9, 10]]))
# Two students
assert np.array_equal(_totals, [21, 24]), f"The totals are {_totals}."
# Three tests
assert np.allclose(_averages, [6.5, 7.5, 8.5]), f"The averages are {_averages}."
# Another size
_t, _a = report(np.ones((4, 2)))
assert _t.shape == (4,) and _a.shape == (2,), f"For 4 students and 2 tests I got the shapes {_t.shape} and {_a.shape}."
```
```wrong
import numpy as np

def report(points):
    return points.sum(axis=0), points.mean(axis=1)
```
:::

::: exercise compound "Money that grows"
You put 100 in the bank, with 3 percent interest a year. Write `growth(start, rate, years)`, which returns an array with the amount after 0, 1, 2 ... up to and including `years` years, rounded to 2 decimals. Use `np.arange` and no loop.

```starter
import numpy as np

def growth(start, rate, years):
    return np.zeros(years)

print(growth(100, 0.03, 3))
```
hint: After `n` years, you have `start * (1 + rate) ** n`.
hint: `n` can be a whole array: `np.arange(years + 1)`.
```solution
import numpy as np

def growth(start, rate, years):
    return (start * (1 + rate) ** np.arange(years + 1)).round(2)

print(growth(100, 0.03, 3))
```

```tests
# Three years
assert np.allclose(growth(100, 0.03, 3), [100, 103, 106.09, 109.27]), f"I got {growth(100, 0.03, 3)}."
# Year 0 is in it
assert len(growth(50, 0.1, 10)) == 11 and growth(50, 0.1, 10)[0] == 50, "It should begin with the amount at the start."
# No loop
assert "for " not in _source and "while " not in _source, "Calculate all the years at once."
```
```wrong
import numpy as np

def growth(start, rate, years):
    return (start * (1 + rate * np.arange(years + 1))).round(2)
```
:::

## Quiz

```quiz
? What does this print?
| import numpy as np
| print(np.array([1, 2, 3]) * 2)
- `[1, 2, 3, 1, 2, 3]` :: That's what a list does.
+ `[2 4 6]` :: Each number is multiplied. An array is printed without commas.
- `6` :: You'd get one number with `sum`.

? An array has the shape `(4, 3)`. What do you get from `.sum(axis=0)`?
- 4 numbers, one for each row :: That's `axis=1`.
+ 3 numbers, one for each column :: Axis 0, the rows, disappears.
- 1 number :: That's `sum()` without an axis.

? Why is an array faster than a list?
- It has fewer numbers in it :: It has just as many.
+ All numbers have the same type and sit next to each other, so C code can run over them :: Python doesn't have to look at each one.
- It uses several computers :: It doesn't.
```
