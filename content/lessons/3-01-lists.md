---
id: 3.1
title: Lists
summary: Keep many values in one place, in order, and read or change any of them.
before: strings, indexing and loops (lessons 1.7 and 2.3)
related: 1.7, 3.2, 3.3, 3.4, 3.6, syntax/collections
source: GE142 | Think Python, 3rd edition | Allen B. Downey | chapter 9, Lists | https://allendowney.github.io/ThinkPython/chap09.html
source: GE093 | Python documentation | Python Software Foundation | tutorial, sections 5.1 and 5.2 | https://docs.python.org/3/tutorial/datastructures.html#more-on-lists
---

## What it is and when to use it

Up to now, one variable led to one number or one piece of text. A **list** holds many values, in a fixed order, under a single name.

Use a list when you have several things of the same kind: the lines of a shopping list, the temperatures of a week, the players in a game. You don't have to know beforehand how many there will be. A list can grow and shrink while the program runs.

You already know half of it. Positions and slices work exactly as they do for strings. The big difference is that you can **change** a list.

## The syntax

### Make a list and read from it

```syntax
meals = ["soup", "rice", "cake"]
first = meals[0]
count = len(meals)
---
["soup", "rice", "cake"] :: Square brackets around the items, with commas in between.
meals[0] :: The item at position 0, which is the first.
len(meals) :: How many items there are.
```

### Change it

```syntax
meals[1] = "pasta"
meals.append("tea")
del meals[0]
---
meals[1] = "pasta" :: Puts another item at position 1. The old one is gone.
meals.append("tea") :: Adds one item at the end.
del meals[0] :: Removes the item at position 0. Everything after it moves up one place.
```

### Look things up

```values "Reading a list"
week = [12, 15, 11, 18, 20]
---
week[0] :: 12 :: the first
week[-1] :: 20 :: the last
week[1:3] :: [15, 11] :: a slice is a new list
week[:2] :: [12, 15] :: the first two
len(week) :: 5 :: how many
18 in week :: True :: is it in there?
99 not in week :: True :: is it missing?
week + [21] :: [12, 15, 11, 18, 20, 21] :: a new, longer list
[0] * 3 :: [0, 0, 0] :: the same item, repeated
list("tea") :: ['t', 'e', 'a'] :: a list of the letters
week[7] :: IndexError :: there's no such position
```

## See it happen

```visual "A list changes"
bag = ["map", "pen"]
bag[1] = "cup"
bag.append("key")
del bag[0]
---
- A list with two items, at positions 0 and 1.
- Position 1 now leads to another string.
- A new item arrives at the end, so the list has three.
- The first item is gone, and the others have moved up: `"cup"` is at position 0 now.
```

## Examples

### Make one, read it, change it

```python "The bus stops here"
stops = ["Station", "Market", "Museum"]
print(stops)
print("First stop:", stops[0])
print("Last stop:", stops[-1])

stops[1] = "Town hall"
stops.append("Beach")
print(stops)
print(len(stops), "stops")
```
```output
['Station', 'Market', 'Museum']
First stop: Station
Last stop: Museum
['Station', 'Town hall', 'Museum', 'Beach']
4 stops
```

### Collect answers in an empty list

```python "Start with nothing"
names = []
while True:
    name = input("Name (Enter to stop): ")
    if name == "":
        break
    names.append(name)

print("You typed", len(names), "names:", names)
```
```output
Name (Enter to stop): Ana
Name (Enter to stop): Bo
Name (Enter to stop): Cleo
Name (Enter to stop): 
You typed 3 names: ['Ana', 'Bo', 'Cleo']
```
```input
Ana
Bo
Cleo

```

This is the most common way to fill a list: make an empty one before the loop, and append in every round.

### Slices are copies

```python "A part of the list"
times = [9, 10, 11, 14, 15, 16]
morning = times[:3]
afternoon = times[3:]
morning[0] = 8

print(morning)
print(afternoon)
print(times)
```
```output
[8, 10, 11]
[14, 15, 16]
[9, 10, 11, 14, 15, 16]
```

A slice is a new list. Changing `morning` left `times` alone. But `b = a` without a slice doesn't make a copy, and that surprises everyone at least once. [[3.6|Lesson 3.6]] explains it.

### A realistic one: a week of temperatures

```python "What was special about this week?"
week = [12.5, 15.0, 11.2, 18.4, 20.1, 19.7, 14.3]
days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

average = sum(week) / len(week)
warmest = max(week)
warm_days = []
for number in range(len(week)):
    if week[number] > average:
        warm_days.append(days[number])

print(f"Average: {average:.1f}")
print(f"Warmest: {warmest} on {days[week.index(warmest)]}")
print("Warmer than average:", warm_days)
```
```output
Average: 15.9
Warmest: 20.1 on Fri
Warmer than average: ['Thu', 'Fri', 'Sat']
```

`sum` and `max` work on a whole list, and `week.index(warmest)` finds its position. Because the two lists have the same order, the same position gives the day.

> **Try this:** find the coldest day too, with `min`.

## Common mistakes

### One position too far

```python wrong "Three items, but no position 3"
colours = ["red", "green", "blue"]
print(colours[3])
```
```output
Traceback (most recent call last):
  File "main.py", line 2, in <module>
    print(colours[3])
          ~~~~~~~^^^
IndexError: list index out of range
```

Counting starts at 0, so the last position is the length minus 1. For the last item, use -1:

```python fixed "-1 always works"
colours = ["red", "green", "blue"]
print(colours[-1])
```
```output
blue
```

An empty list has no last item either: `[][-1]` gives the same error. Check first with `if colours:`.

### Adding with an index

```python wrong "You can't assign to a place that isn't there"
tasks = ["wash", "cook"]
tasks[2] = "read"
```
```output
Traceback (most recent call last):
  File "main.py", line 2, in <module>
    tasks[2] = "read"
    ~~~~~^^^
IndexError: list assignment index out of range
```

`tasks[2] = ...` replaces an item. To add one, use `append`:

```python fixed "Add at the end"
tasks = ["wash", "cook"]
tasks.append("read")
print(tasks)
```
```output
['wash', 'cook', 'read']
```

### Naming a list `list`

```python wrong "Python's own list is hidden now"
list = [1, 2]
letters = list("tea")
```
```output
Traceback (most recent call last):
  File "main.py", line 2, in <module>
    letters = list("tea")
TypeError: 'list' object is not callable
```

`list` is the name of a built-in function. Call your variable after what's in it:

```python fixed "Say what's in it"
numbers = [1, 2]
letters = list("tea")
print(letters)
```
```output
['t', 'e', 'a']
```

## Exercises

::: exercise fix-the-queue "People in a queue"
`queue` holds three names. Bo leaves, Dee joins at the end, and Ana turns out to be called Anna. Change the list step by step, and print it.

```starter
queue = ["Ana", "Bo", "Cleo"]

print(queue)
```
hint: Remove Bo with `del`, and add Dee with `append`.
hint: Change the first item with `queue[0] = ...`.
```solution
queue = ["Ana", "Bo", "Cleo"]
del queue[1]
queue.append("Dee")
queue[0] = "Anna"
print(queue)
```

```tests
# Three people are in the right order
assert queue == ["Anna", "Cleo", "Dee"], f"I got {queue}."
# The list is changed, not typed again
assert "append" in _source and ("del " in _source or "remove" in _source or "pop" in _source), "Change the list with `append` and `del`."
```
```wrong
queue = ["Ana", "Bo", "Cleo"]
queue[1] = "Dee"
queue[0] = "Anna"
print(queue)
```
:::

::: exercise big-orders "Only the big ones"
Write a function `big_orders(amounts, limit)` that returns a new list with the amounts that are at least `limit`, in the same order.

```starter
def big_orders(amounts, limit):
    return amounts

print(big_orders([20, 5, 100, 50], 50))
```
hint: Start with an empty list called `result`.
hint: Go through the amounts with `for`, and append the ones that are big enough.
```solution
def big_orders(amounts, limit):
    result = []
    for amount in amounts:
        if amount >= limit:
            result.append(amount)
    return result

print(big_orders([20, 5, 100, 50], 50))
```

```tests
# It keeps 100 and 50
assert big_orders([20, 5, 100, 50], 50) == [100, 50], f"I got {big_orders([20, 5, 100, 50], 50)}."
# It can also find nothing, or start with nothing
assert big_orders([1, 2], 10) == [] and big_orders([], 10) == [], "If no amount is big enough, the answer is an empty list."
# The original list stays as it was
_a = [1, 60]
big_orders(_a, 50)
assert _a == [1, 60], "Your function changed the list it was given."
```
```wrong
def big_orders(amounts, limit):
    result = []
    for amount in amounts:
        if amount > limit:
            result.append(amount)
    return result
```
:::

::: exercise middle "Without the ends"
A jury gives points in order from low to high. Write `middle_average(points)`: it leaves out the first and the last one, and returns the average of the rest. There are always at least three.

```starter
def middle_average(points):
    return 0

print(middle_average([2, 7, 8, 9, 10]))
```
hint: `points[1:-1]` is everything except the ends.
hint: The average is `sum(...)` divided by `len(...)`, both of the slice.
```solution
def middle_average(points):
    middle = points[1:-1]
    return sum(middle) / len(middle)

print(middle_average([2, 7, 8, 9, 10]))
```

```tests
# 7, 8 and 9 make 8
assert middle_average([2, 7, 8, 9, 10]) == 8, f"I got {middle_average([2, 7, 8, 9, 10])}."
# With three scores, only the middle one counts
assert middle_average([1, 4, 10]) == 4, f"For [1, 4, 10] I got {middle_average([1, 4, 10])}."
```
```wrong
def middle_average(points):
    middle = points[1:-1]
    return sum(middle) / len(points)
```
:::

## Quiz

```quiz
? What does this print?
| a = [5, 6, 7, 8]
| print(a[1:3])
- `[5, 6]` :: Position 1 is the second item.
+ `[6, 7]` :: Positions 1 and 2. The stop position isn't included.
- `[6, 7, 8]` :: That would be `a[1:]`.

? What does this print?
| a = ["x", "y", "z"]
| del a[0]
| print(a[0])
- `x` :: That's the one that was removed.
+ `y` :: The items move up, so `y` is at position 0 now.
- `z` :: Only one item was removed.

? How do you add one item at the end of the list `a`?
- `a[len(a)] = 5` :: That place doesn't exist yet, so it's an `IndexError`.
+ `a.append(5)` :: This makes the list one item longer.
- `a + 5` :: You can only add a list to a list.

? What does this print?
| a = [1, 2]
| print(a * 2)
- `[2, 4]` :: `*` repeats the list. It doesn't multiply the items.
+ `[1, 2, 1, 2]` :: The items, twice.
- `6` :: That would be `sum(a) * 2`.
```
