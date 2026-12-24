---
id: 3.4
title: Tuples and unpacking
summary: Small, fixed groups of values, and how to take them apart into separate names.
before: lists (lesson 3.1)
related: 3.1, 3.3, 3.5, 2.8, 5.7, how-to/swap-two-variables
source: GE142 | Think Python, 3rd edition | Allen B. Downey | chapter 11, Tuples | https://allendowney.github.io/ThinkPython/chap11.html
source: GE093 | Python documentation | Python Software Foundation | tutorial, section 5.3, Tuples and sequences | https://docs.python.org/3/tutorial/datastructures.html#tuples-and-sequences
---

## What it is and when to use it

A **tuple** is a group of values in a fixed order that never changes: a point on a map, a date, a colour in red, green and blue. (Most people say "tupple" or "toople".)

It looks like a list with round brackets. The difference is in how you use it:

- A **list** is a collection of things of the same kind, and its length can change: all the guests.
- A **tuple** is one thing that has several parts, and each place has its own meaning: a guest's name, age and table.

A tuple can't be changed. That sounds like a drawback, but it's a promise. Whoever you give it to can't break it, and Python lets you use it where a list isn't allowed, such as for the keys of a dictionary.

**Unpacking** is the other half of this lesson. It means that you give each part of a group its own name, in one line.

## The syntax

### Make one

```syntax
point = (3, 7)
single = (5,)
---
(3, 7) :: Values with commas between them. It's the comma that makes the tuple, so `3, 7` without brackets works as well.
(5,) :: A tuple with one item needs a comma too. `(5)` is just the number 5.
```

### Take one apart

```syntax
x, y = point
first, *rest = [10, 20, 30]
a, b = b, a
---
x, y = point :: One name for each part. The numbers must match.
*rest :: The star collects everything that's left, as a list.
a, b = b, a :: Swaps two values. The right side is worked out first.
```

```values "Tuples in short"
t = (4, 9, 2)
---
t[0] :: 4 :: positions work as in a list
t[1:] :: (9, 2) :: and slices too
len(t) :: 3 :: how many
9 in t :: True :: is it in there?
t + (1,) :: (4, 9, 2, 1) :: a new tuple
sorted(t) :: [2, 4, 9] :: this always gives a list
tuple([1, 2]) :: (1, 2) :: from a list
(1, 5) < (2, 0) :: True :: compared from left to right
(2, 1) < (2, 3) :: True :: if the first is equal, the second decides
```

## Examples

### One thing with parts

```python "A place on the map"
home = (52.37, 4.90)
latitude, longitude = home

print(home)
print("North:", latitude)
print("East:", longitude)
```
```output
(52.37, 4.9)
North: 52.37
East: 4.9
```

### Two answers from one function

```python "Minutes and seconds"
def split_time(seconds):
    return seconds // 60, seconds % 60

minutes, rest = split_time(200)
print(f"{minutes} min {rest} s")
print(split_time(59))
```
```output
3 min 20 s
(0, 59)
```

You've done this before, in [[2.8|lesson 2.8]]. Now you know what happens: the function returns one tuple, and the assignment takes it apart.

### The star takes the rest

```python "First, last and everything in between"
queue = ["Ana", "Bo", "Cleo", "Dee"]

first, *others = queue
print(first, "|", others)

first, *middle, last = queue
print(first, "|", middle, "|", last)
```
```output
Ana | ['Bo', 'Cleo', 'Dee']
Ana | ['Bo', 'Cleo'] | Dee
```

### A realistic one: a list of tuples

```python "Who sits where?"
guests = [("Bo", 34, 2), ("Ana", 29, 1), ("Cleo", 41, 2)]

for name, age, table in guests:
    print(f"{name} ({age}) sits at table {table}")

print()
seats = []
for name, _, table in guests:
    seats.append((table, name))
print(sorted(seats))
```
```output
Bo (34) sits at table 2
Ana (29) sits at table 1
Cleo (41) sits at table 2

[(1, 'Ana'), (2, 'Bo'), (2, 'Cleo')]
```

A loop can unpack as well. In the second loop, the age isn't needed, so it gets the name `_`. The pairs are sorted by the first part, the table, and then by the second.

> **Try this:** sort the guests by age, from young to old.

## Common mistakes

### Trying to change a tuple

```python wrong "It stays as it is"
colour = (255, 0, 0)
colour[1] = 128
```
```output
Traceback (most recent call last):
  File "main.py", line 2, in <module>
    colour[1] = 128
    ~~~~~~^^^
TypeError: 'tuple' object does not support item assignment
```

Make a new one. The name can move, even if the tuple can't change:

```python fixed "A new tuple"
colour = (255, 0, 0)
red, green, blue = colour
colour = (red, 128, blue)
print(colour)
```
```output
(255, 128, 0)
```

If you want to change values often, a list or a dictionary is the better choice.

### Too few names, or too many

```python wrong "Three parts, two names"
date = (24, 12, 2026)
day, month = date
```
```output
Traceback (most recent call last):
  File "main.py", line 2, in <module>
    day, month = date
    ^^^^^^^^^^
ValueError: too many values to unpack (expected 2, got 3)
```

Give every part a name, or catch the rest with a star:

```python fixed "Three names"
date = (24, 12, 2026)
day, month, year = date
print(day, month, year)
```
```output
24 12 2026
```

### A comma you didn't mean

```python wrong "Why is this a tuple?"
price = 5,
print(price * 2)
```
```output
(5, 5)
```

The comma at the end made a tuple with one item, and `* 2` repeated it. Look for a comma at the end of a line when a value is suddenly in brackets.

```python fixed "No comma"
price = 5
print(price * 2)
```
```output
10
```

### Forgetting the comma for one item

```python wrong "This isn't a tuple"
print(type((5)), type((5,)))
for letter in ("no"):
    print(letter)
```
```output
<class 'int'> <class 'tuple'>
n
o
```

`("no")` is only a string in brackets, so the loop goes through its letters. `("no",)` would be a tuple with one word.

```python fixed "With a comma"
for word in ("no",):
    print(word)
```
```output
no
```

## Exercises

::: exercise swap-and-split "Take it apart"
Get the three parts out of `person` with **one** line, and print `Ana lives in Lima (30)`.

```starter
person = ("Ana", 30, "Lima")

print(person)
```
hint: Three names on the left: `name, age, city = person`.
hint: Then use an f-string.
```solution
person = ("Ana", 30, "Lima")
name, age, city = person
print(f"{name} lives in {city} ({age})")
```

```tests
# The sentence is right
assert _output.strip() == "Ana lives in Lima (30)", f"I got `{_output.strip()}`."
# It works for someone else
assert _with('("Ana", 30, "Lima")', '("Bo", 8, "Oslo")')["_output"].strip() == "Bo lives in Oslo (8)", "It should work for another person too."
# You unpacked the tuple
assert "person[" not in _source, "Take it apart in one line, without `person[0]`."
```
```wrong
person = ("Ana", 30, "Lima")
print("Ana lives in Lima (30)")
```
:::

::: exercise lowest-highest "Two answers"
Write `lowest_and_highest(numbers)`, which returns the lowest and the highest number together, in that order.

```starter
def lowest_and_highest(numbers):
    return numbers[0]

print(lowest_and_highest([4, 9, 2]))
```
hint: `min` and `max` find them.
hint: `return a, b` gives back two values as one tuple.
```solution
def lowest_and_highest(numbers):
    return min(numbers), max(numbers)

print(lowest_and_highest([4, 9, 2]))
```

```tests
# It returns 2 and 9
assert lowest_and_highest([4, 9, 2]) == (2, 9), f"I got {lowest_and_highest([4, 9, 2])}."
# You can unpack the answer
_l, _h = lowest_and_highest([7])
assert (_l, _h) == (7, 7), "For [7], both are 7."
```
```wrong
def lowest_and_highest(numbers):
    return max(numbers), min(numbers)
```
:::

::: exercise nearest "The nearest shop"
`shops` is a list of tuples: a name, and x and y on the map. Write `nearest(shops, x, y)`. It returns the **name** of the shop that's nearest to (x, y). `math.dist((1, 2), (4, 6))` gives the distance between two points.

```starter
import math

shops = [("Bakery", 1, 1), ("Books", 5, 5), ("Flowers", 9, 2)]

def nearest(shops, x, y):
    return shops[0]

print(nearest(shops, 6, 4))
```
hint: Go through the list and unpack: `for name, shop_x, shop_y in shops:`.
hint: Collect pairs `(distance, name)` in a list. `min` of that list is the pair with the shortest distance.
hint: The name is the second part of that pair.
```solution
import math

shops = [("Bakery", 1, 1), ("Books", 5, 5), ("Flowers", 9, 2)]

def nearest(shops, x, y):
    distances = []
    for name, shop_x, shop_y in shops:
        distances.append((math.dist((x, y), (shop_x, shop_y)), name))
    distance, name = min(distances)
    return name

print(nearest(shops, 6, 4))
```
Tuples are compared by their first part, so `min` finds the shortest distance. Its name comes along in the same tuple.

```tests
# From (6, 4) it's Books
assert nearest(shops, 6, 4) == "Books", f"I got {nearest(shops, 6, 4)!r}."
# From (0, 0) it's Bakery, and from (9, 0) it's Flowers
assert (nearest(shops, 0, 0), nearest(shops, 9, 0)) == ("Bakery", "Flowers"), f"I got {nearest(shops, 0, 0)!r} and {nearest(shops, 9, 0)!r}."
# It works for another list
assert nearest([("A", 0, 0), ("B", 3, 3)], 3, 2) == "B", "Use the list that the function is given."
```
```wrong
import math
shops = [("Bakery", 1, 1), ("Books", 5, 5), ("Flowers", 9, 2)]
def nearest(shops, x, y):
    distances = []
    for name, shop_x, shop_y in shops:
        distances.append((name, math.dist((x, y), (shop_x, shop_y))))
    return min(distances)[0]
```
:::

## Quiz

```quiz
? What does this print?
| a, *b = (1, 2, 3)
| print(b)
- `(2, 3)` :: The star always collects in a list.
+ `[2, 3]` :: Everything that's left, as a list.
- `2` :: Without the star, there would be too many values.

? What does this print?
| t = (1, 2)
| t += (3,)
| print(t)
- An error, because a tuple can't change :: The old tuple doesn't change. A new one is made, and `t` moves to it.
+ `(1, 2, 3)` :: `t` now leads to a new, longer tuple.
- `(1, 2)` :: `t +=` gives `t` a new value.

? When is a tuple the better choice?
- For the messages in a chat :: The number of messages grows, so use a list.
+ For the width and height of a screen :: Two parts, each with its own meaning.
- For a list that you want to sort :: You can't sort a tuple in place.

? What does this print?
| x = 1
| y = 2
| x, y = y, x + y
| print(x, y)
- `2 4` :: `x + y` is worked out before `x` changes.
+ `2 3` :: The right side is 2 and 1 + 2, and only then are the names moved.
- `2 2` :: `x + y` was 3.
```
