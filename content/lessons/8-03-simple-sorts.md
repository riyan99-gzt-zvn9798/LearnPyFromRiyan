---
id: 8.3
title: Simple sorts
summary: Three ways to put a list in order that you could also do with your hands.
before: loops, lists and Big O (lesson 8.1)
related: 3.2, 3.10, 8.1, 8.4
source: GE083 | Problem Solving with Algorithms and Data Structures using Python | Brad Miller and David Ranum | chapter 2.3, Big O Notation | https://runestone.academy/ns/books/published/pythonds3/AlgorithmAnalysis/BigONotation.html
source: GE013 | Beyond the Basic Stuff with Python | Al Sweigart | chapter 13, Measuring Performance and Big O Algorithm Analysis | https://inventwithpython.com/beyond/chapter13.html
source: GE093 | Python documentation | Python Software Foundation | Sorting techniques | https://docs.python.org/3/howto/sorting.html
---

## What it is and when to use it

In real programs, you write `sorted(items)`. It's faster than anything you'll write yourself. So why learn to sort?

Because it's the best way to learn to think in algorithms. The problem is easy to understand, you can see what happens, and there are many solutions with clear differences. Everyone who talks about algorithms uses these as examples, also in job interviews.

Three simple ones:

- **Selection sort**: find the smallest, put it first. Then the smallest of the rest, and so on.
- **Insertion sort**: how you sort playing cards in your hand. Take the next card, and slide it into place.
- **Bubble sort**: compare neighbours, and swap them if they're the wrong way round. Repeat until nothing changes.

All three are `O(n²)`: fine for a hundred items, and hopeless for a million.

## The syntax

They all use the same move, swapping two items:

```syntax
items[i], items[j] = items[j], items[i]
---
items[j], items[i] :: First, Python takes both values.
items[i], items[j] = :: Then it stores them the other way around. You don't need a third variable.
```

## See it happen

### The smallest goes first

The green bars are in their final place. Each step swaps one more.

```picture "The smallest goes first"
items = [5, 2, 8, 1, 4]
for i in range(4):
    small = i
    for j in range(i + 1, 5):
        if items[j] < items[small]:
            small = j
    items[i], items[small] = items[small], items[i]
---
def draw(line, v, stack):
    items = v["items"]
    if line == 1:
        draw.keys = list(items)
        return bars(items, keys=list(items))
    if line == 7:
        return bars(items, keys=list(items), good=list(range(v["i"] + 1)) + ([4] if v["i"] == 3 else []))
    if line == 4 and v.get("j") == 4 and draw.last != v["i"]:
        draw.last = v["i"]
        return None
    return None
draw.last = None
---
- A list in no order.
- The smallest of all is 1. It changes places with the first one.
- The smallest of the rest is 2, and that one is in the right place already.
- Then 4 changes places with 8.
- And 5 is right too. What's left at the end must be the largest.
```

### Like cards in your hand

The green part is always in order. The next one slides to the left until it fits.

```picture "Like cards in your hand"
items = [5, 2, 8, 1]
for i in range(1, 4):
    j = i
    while j > 0 and items[j - 1] > items[j]:
        items[j - 1], items[j] = items[j], items[j - 1]
        j -= 1
---
def draw(line, v, stack):
    items = v["items"]
    if line == 1:
        return bars(items, keys=list(items), good=[0])
    if line == 3:
        return bars(items, keys=list(items), good=list(range(v["i"])), now=[v["i"]])
    if line == 5:
        return bars(items, keys=list(items), good=[k for k in range(v["i"] + 1) if k != v["j"] - 1], now=[v["j"] - 1])
---
- One card is always in order.
- The next one is 2.
- It's smaller than 5, so it slides past it.
- Then 8. Its neighbour on the left is smaller, so it stays where it is.
- And 1.
- It slides past 8 ...
- ... and past 5 ...
- ... and past 2. Everything is in order.
```

## Examples

### Selection sort

```python "The smallest of the rest"
def selection_sort(items):
    items = list(items)                       # leave the original alone
    for i in range(len(items) - 1):
        small = i
        for j in range(i + 1, len(items)):
            if items[j] < items[small]:
                small = j
        items[i], items[small] = items[small], items[i]
    return items

print(selection_sort([5, 2, 8, 1, 4]))
print(selection_sort(["pie", "tea", "cake"]))
```
```output
[1, 2, 4, 5, 8]
['cake', 'pie', 'tea']
```

### Insertion sort

```python "Slide it into place"
def insertion_sort(items):
    items = list(items)
    for i in range(1, len(items)):
        j = i
        while j > 0 and items[j - 1] > items[j]:
            items[j - 1], items[j] = items[j], items[j - 1]
            j -= 1
    return items

print(insertion_sort([5, 2, 8, 1, 4]))
```
```output
[1, 2, 4, 5, 8]
```

### Bubble sort

```python "Neighbours change places"
def bubble_sort(items):
    items = list(items)
    end = len(items) - 1
    while True:
        swapped = False
        for i in range(end):
            if items[i] > items[i + 1]:
                items[i], items[i + 1] = items[i + 1], items[i]
                swapped = True
        print(items)
        if not swapped:
            return items
        end -= 1

bubble_sort([5, 2, 8, 1, 4])
```
```output
[2, 5, 1, 4, 8]
[2, 1, 4, 5, 8]
[1, 2, 4, 5, 8]
[1, 2, 4, 5, 8]
```

In each round, the largest of the rest "bubbles" to the end. So the next round can stop one earlier. If nothing was swapped, you're done.

### A realistic one: which one is best?

```python "Count the comparisons"
import random

class Counted:
    """A number that counts how often it's compared."""
    comparisons = 0

    def __init__(self, value):
        self.value = value

    def __lt__(self, other):
        Counted.comparisons += 1
        return self.value < other.value

def selection(items):
    for i in range(len(items) - 1):
        small = min(range(i, len(items)), key=lambda k: items[k])
        items[i], items[small] = items[small], items[i]

def insertion(items):
    for i in range(1, len(items)):
        j = i
        while j > 0 and items[j] < items[j - 1]:
            items[j - 1], items[j] = items[j], items[j - 1]
            j -= 1

source = random.Random(3)
cases = {"mixed": source.sample(range(1000), 200), "nearly sorted": [*range(198), 199, 198]}

for name, numbers in cases.items():
    print(name)
    for sort in [selection, insertion, list.sort]:
        items = [Counted(n) for n in numbers]
        Counted.comparisons = 0
        sort(items)
        assert [item.value for item in items] == sorted(numbers)
        print(f"  {sort.__name__:10} {Counted.comparisons:>6}")
```
```output
mixed
  selection   19900
  insertion    9834
  sort         1277
nearly sorted
  selection   19900
  insertion     200
  sort          215
```

For mixed data, Python's own `sort` is in another league. But look at the list that's nearly sorted: there, insertion sort hardly has to do anything. That's why Python's `sort` uses insertion sort inside, for small pieces.

> **Try this:** add a third case, a list in reverse order. Who suffers most?

## Common mistakes

### Writing your own sort in a real program

It'll be slower, and probably wrong somewhere at the edges. Use `sorted` with a `key` ([[3.10|lesson 3.10]]).

### Swapping without thinking

```python wrong "One value is lost"
items = [1, 2]
items[0] = items[1]
items[1] = items[0]
print(items)
```
```output
[2, 2]
```

After the first line, the 1 is gone. Do both in one line: `items[0], items[1] = items[1], items[0]`.

### Changing the caller's list

If your function gets a list and sorts it in place, the list of the caller changes as well. Copy it first, or say clearly that that's what it does, and return `None`, as `list.sort` does.

## Exercises

::: exercise is-sorted "Is it in order?"
Write `is_sorted(items)`. It returns `True` if each item is at least as large as the one before it. Stop as soon as you know that it isn't.

```starter
def is_sorted(items):
    return items == sorted(items)

print(is_sorted([1, 2, 2, 5]), is_sorted([1, 3, 2]))
```
hint: Compare neighbours: `items[i] > items[i + 1]` means it's wrong.
```solution
def is_sorted(items):
    for i in range(len(items) - 1):
        if items[i] > items[i + 1]:
            return False
    return True

print(is_sorted([1, 2, 2, 5]), is_sorted([1, 3, 2]))
```

```tests
# Sorted, and not
assert is_sorted([1, 2, 2, 5]) is True and is_sorted([1, 3, 2]) is False
# Short lists
assert is_sorted([]) is True and is_sorted([7]) is True
# It stops early
class _Count:
    n = 0
    def __init__(self, v): self.v = v
    def __gt__(self, o): _Count.n += 1; return self.v > o.v
    def __lt__(self, o): _Count.n += 1; return self.v < o.v
    def __le__(self, o): _Count.n += 1; return self.v <= o.v
    def __ge__(self, o): _Count.n += 1; return self.v >= o.v
assert is_sorted([_Count(v) for v in [5, 1, *range(100)]]) is False
assert _Count.n <= 2, f"The first two were in the wrong order, but it made {_Count.n} comparisons."
```
```wrong
def is_sorted(items):
    return all(items[i] < items[i + 1] for i in range(len(items) - 1))
```
:::

::: exercise insert-one "Slide one into place"
Write `insert(ordered, item)`. The list `ordered` is sorted. Return a **new** list with the item in the right place. Don't use `sorted`, `sort` or `bisect`.

```starter
def insert(ordered, item):
    return ordered + [item]

print(insert([1, 4, 9], 5))
```
hint: Find the first position whose item is larger than `item`.
hint: The new list is `ordered[:place] + [item] + ordered[place:]`.
```solution
def insert(ordered, item):
    place = 0
    while place < len(ordered) and ordered[place] <= item:
        place += 1
    return ordered[:place] + [item] + ordered[place:]

print(insert([1, 4, 9], 5))
```
If you do this for each item, starting with an empty list, you've got insertion sort.

```tests
# In the middle, at the beginning and at the end
assert insert([1, 4, 9], 5) == [1, 4, 5, 9], f"I got {insert([1, 4, 9], 5)}."
assert insert([1, 4, 9], 0) == [0, 1, 4, 9] and insert([1, 4, 9], 10) == [1, 4, 9, 10], f"For 0 and 10 I got {insert([1, 4, 9], 0)} and {insert([1, 4, 9], 10)}."
# An empty list
assert insert([], 3) == [3]
# The old list stays the same
_l = [1, 2]
insert(_l, 1)
assert _l == [1, 2], "The list of the caller changed."
```
```wrong
def insert(ordered, item):
    for place, other in enumerate(ordered):
        if other > item:
            ordered.insert(place, item)
            return ordered
    return ordered
```
:::

::: exercise top-two "The top two in one walk"
Write `top_two(numbers)`. It returns the two highest numbers, the highest first, without sorting: go through the list once. There are at least two numbers, and they can be equal.

```starter
def top_two(numbers):
    return sorted(numbers, reverse=True)[:2]

print(top_two([4, 9, 1, 7]))
```
hint: Keep `first` and `second`. If a number is higher than `first`, the old `first` becomes `second`.
hint: And if it's only higher than `second`, it replaces that one.
```solution
def top_two(numbers):
    first = second = float("-inf")
    for number in numbers:
        if number > first:
            first, second = number, first
        elif number > second:
            second = number
    return [first, second]

print(top_two([4, 9, 1, 7]))
```

```tests
# The highest at different places
assert list(top_two([4, 9, 1, 7])) == [9, 7] and list(top_two([9, 7, 1])) == [9, 7] and list(top_two([1, 7, 9])) == [9, 7], "The order of the numbers shouldn't matter."
# Equal numbers
assert list(top_two([5, 5, 1])) == [5, 5], f"For [5, 5, 1] I got {top_two([5, 5, 1])}."
# Below zero
assert list(top_two([-3, -8])) == [-3, -8], f"For [-3, -8] I got {top_two([-3, -8])}."
# Without sorting
assert "sort" not in _source, "Go through the list once, without sorting."
```
```wrong
def top_two(numbers):
    first = second = 0
    for number in numbers:
        if number > first:
            second = first
            first = number
        elif number > second:
            second = number
    return [first, second]
```
:::

## Quiz

```quiz
? A list of 100 items takes 1 millisecond with insertion sort. About how long do 1000 items take?
- 10 milliseconds :: It's `O(n²)`, not `O(n)`.
+ 100 milliseconds :: Ten times the items, a hundred times the work.
- 1 millisecond :: The list did grow.

? When is insertion sort surprisingly fast?
- For a list in reverse order :: That's its worst case.
+ For a list that's nearly sorted :: Then each item only has to slide a little.
- For texts :: The type doesn't matter.

? What do you use in a real program?
- Bubble sort, it's the shortest :: It's also the slowest.
+ `sorted(items)` :: Written by experts, in C, and tested for years.
- It depends on the length :: `sorted` does well for all of them.
```
