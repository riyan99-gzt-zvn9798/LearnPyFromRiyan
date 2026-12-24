---
id: 8.4
title: Fast sorts
summary: Split, sort the parts, and put them together. That's how you sort a million items.
before: simple sorts (lesson 8.3) and recursion (lesson 2.12)
related: 2.12, 3.10, 8.1, 8.3, how-to/sort-a-list
source: GE028 | Data Structures and Information Retrieval in Python | Allen B. Downey | Merge Sort | https://allendowney.github.io/DSIRP/mergesort.html
source: GE138 | The Recursive Book of Recursion | Al Sweigart | chapter 5, Divide-and-Conquer Algorithms (Quicksort and Merge Sort) | https://inventwithpython.com/recursion/chapter5.html
source: GE093 | Python documentation | Python Software Foundation | Sorting techniques | https://docs.python.org/3/howto/sorting.html
---

## What it is and when to use it

Imagine that you have to sort 200 exam papers. You give half of them to a friend. Each of you sorts a pile. Then you put the two sorted piles together, and that's easy: you only have to look at the top paper of each.

That's **divide and conquer**: cut a problem into smaller ones of the same kind, solve those, and combine the answers. Your friend can do the same trick again, with two more friends. In the end, everyone has one paper, and one paper is always sorted.

- **Merge sort** splits in the middle, and does the work when putting things together.
- **Quicksort** does the work when splitting: the small ones to the left, the large ones to the right.

Both are `O(n log n)`. For a million items, that's about 20 million steps instead of a million million.

Python's own `sorted` is a clever kind of merge sort. You'll rarely write one yourself. But splitting and merging is useful for much more than sorting.

## The syntax

Merge two sorted lists:

```syntax
while i < len(left) and j < len(right):
    if left[i] <= right[j]:
        merged.append(left[i])
        i += 1
    else:
        merged.append(right[j])
        j += 1
merged += left[i:] + right[j:]
---
if left[i] <= right[j]: :: Which of the two is on top? The smallest goes to the result.
i += 1 :: Move one place along in the list that it came from.
merged += left[i:] + right[j:] :: When one list is empty, the rest of the other one goes behind it.
```

## See it happen

### Merging

```picture "Two sorted lists become one"
left, right = [2, 5, 9], [1, 6]
merged = []
i = j = 0
while i < len(left) and j < len(right):
    if left[i] <= right[j]:
        merged.append(left[i])
        i += 1
    else:
        merged.append(right[j])
        j += 1
merged += left[i:] + right[j:]
---
def draw(line, v, stack):
    if line not in (3, 7, 10, 11):
        return None
    l, r, i, j = v["left"], v["right"], v["i"], v["j"]
    done = line == 11
    a = row(l, "left", dim=list(range(i if not done else 3)), now=[i] if i < 3 and not done else [], spots=False)
    b = row(r, "right", dim=list(range(j)), now=[j] if j < 2 and not done else [], spots=False)
    return a + b + row(v["merged"], "merged", good=list(range(len(v["merged"]))), spots=False)
---
- Two lists, each in order. We only ever look at the first one that's left in each.
- 1 is smaller than 2, so 1 goes first.
- Then 2 or 6? That's 2.
- 5 or 6? 5.
- 9 or 6? 6. Now the right one is empty.
- The rest of the left one goes behind it. Every item was looked at once.
```

### Splitting

```picture "Down to one, and back up"
---
levels = [[[5, 2, 8, 1]], [[5, 2], [8, 1]], [[5], [2], [8], [1]], [[2, 5], [1, 8]], [[1, 2, 5, 8]]]
def level(groups, y, look):
    pic = Picture()
    x = {1: [54], 2: [18, 154], 4: [0, 68, 136, 204]}[len(groups)]
    for start, group in zip(x, groups):
        for k, n in enumerate(group):
            pic.cell(start + k * 30, y, 30, 30, n, look)
    return pic.shapes
steps = []
for count in range(1, 6):
    pic = Picture()
    for n in range(count):
        pic.shapes += level(levels[n], n * 48, "good" if n > 2 else "now" if n == 2 else "")
    pic.width, pic.height = 240, 230
    steps.append(pic)
---
- Four numbers to sort.
- Split in the middle.
- And again. A list of one number is always in order.
- Now back up. Merge them two by two.
- And once more. There are as many levels as you can halve the list, and each level costs `n` steps. So it's `n log n`.
```

## Examples

### Merge sort

```python "Split, sort, merge"
def merge(left, right):
    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    return merged + left[i:] + right[j:]

def merge_sort(items):
    if len(items) <= 1:
        return list(items)
    middle = len(items) // 2
    return merge(merge_sort(items[:middle]), merge_sort(items[middle:]))

print(merge_sort([5, 2, 8, 1, 9, 3]))
print(merge_sort([]), merge_sort(["pie"]))
```
```output
[1, 2, 3, 5, 8, 9]
[] ['pie']
```

### Quicksort

```python "Small ones left, large ones right"
import random

def quicksort(items):
    if len(items) <= 1:
        return list(items)
    pivot = random.choice(items)
    smaller = [item for item in items if item < pivot]
    equal = [item for item in items if item == pivot]
    larger = [item for item in items if item > pivot]
    return quicksort(smaller) + equal + quicksort(larger)

print(quicksort([5, 2, 8, 1, 9, 3, 5]))
```
```output
[1, 2, 3, 5, 5, 8, 9]
```

The **pivot** is the one that everything is compared with. If it's somewhere in the middle, both parts are about half as large. If you're unlucky each time, you always get the smallest one, and it becomes `O(n²)`. With a random choice, that practically never happens.

### Stable: equal ones keep their order

```python "Sort twice"
people = [("Ana", 31), ("Bo", 28), ("Cleo", 31), ("Dee", 28)]

by_age = sorted(people, key=lambda person: person[1])
print(by_age)

by_name_down = sorted(people, reverse=True)
print(sorted(by_name_down, key=lambda person: person[1]))
```
```output
[('Bo', 28), ('Dee', 28), ('Ana', 31), ('Cleo', 31)]
[('Dee', 28), ('Bo', 28), ('Cleo', 31), ('Ana', 31)]
```

Among people of the same age, the old order is kept. That's called a **stable** sort. Python's `sorted` is stable, so you can sort by the least important thing first, and then by the most important one.

### A realistic one: files that don't fit in memory

```python "Merge without loading everything"
import heapq
from pathlib import Path

def sort_large(lines, folder, chunk_size=3):
    """Sort in pieces, and merge the pieces line by line."""
    folder = Path(folder)
    folder.mkdir(exist_ok=True)
    chunk, paths = [], []

    def save():
        path = folder / f"part{len(paths)}.txt"
        path.write_text("".join(sorted(chunk)), encoding="utf-8")
        paths.append(path)
        chunk.clear()

    for line in lines:
        chunk.append(line)
        if len(chunk) == chunk_size:
            save()
    if chunk:
        save()

    files = [open(path, encoding="utf-8") for path in paths]
    try:
        yield from heapq.merge(*files)
    finally:
        for file in files:
            file.close()

words = ["pear\n", "fig\n", "kiwi\n", "apple\n", "lime\n", "date\n", "plum\n"]
print([line.strip() for line in sort_large(words, "parts")])
```
```output
['apple', 'date', 'fig', 'kiwi', 'lime', 'pear', 'plum']
```

There are never more than three lines in memory at a time here. With a million per piece, you can sort a file that's larger than your computer's memory. `heapq.merge` is the ready-made version of `merge`, for any number of lists.

> **Try this:** how many files does it make for these seven words? And with `chunk_size=2`?

## What does `sorted` do?

It's called **Timsort**, after Tim Peters, who wrote it for Python. It looks for pieces that are already in order, which real data is full of. Short pieces are made longer with insertion sort, and then everything is merged. A list that's sorted already takes just one walk. Several other languages have copied it.

## Common mistakes

### Forgetting the base case

```still wrong "It never stops"
def merge_sort(items):
    middle = len(items) // 2
    return merge(merge_sort(items[:middle]), merge_sort(items[middle:]))
```

Half of an empty list is an empty list. Without `if len(items) <= 1`, it goes on until the `RecursionError`.

### Losing the equal ones

```python wrong "Where's the second 5?"
def quicksort(items):
    if len(items) <= 1:
        return items
    pivot = items[0]
    smaller = [item for item in items if item < pivot]
    larger = [item for item in items if item > pivot]
    return quicksort(smaller) + [pivot] + quicksort(larger)

print(quicksort([5, 2, 8, 5]))
```
```output
[2, 5, 8]
```

What's equal to the pivot is neither smaller nor larger. Keep a third group.

### `<` instead of `<=` when merging

With `left[i] < right[j]`, equal items come from the right first. The result is still sorted, but no longer stable.

## Exercises

::: exercise merge-lists "Merge two lists"
Write `merge(left, right)` for two sorted lists, without looking at the lesson. Return a new sorted list. Don't use `sorted` or `sort`.

```starter
def merge(left, right):
    return left + right

print(merge([1, 4, 9], [2, 3, 10, 11]))
```
hint: Keep a position in each list, and compare the two items there.
hint: When one of the lists is used up, add what's left of the other one.
```solution
def merge(left, right):
    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    return merged + left[i:] + right[j:]

print(merge([1, 4, 9], [2, 3, 10, 11]))
```

```tests
# Two lists
assert merge([1, 4, 9], [2, 3, 10, 11]) == [1, 2, 3, 4, 9, 10, 11], f"I got {merge([1, 4, 9], [2, 3, 10, 11])}."
# One of them is empty
assert merge([], [1, 2]) == [1, 2] and merge([1], []) == [1] and merge([], []) == []
# Equal items: all of them stay, and those of the left list go first
assert merge([1, 1], [1]) == [1, 1, 1]
_got = merge([True], [1])
assert _got[0] is True, "With equal items, take the one from the left list first."
# Without sorting again
assert "sort" not in _source, "Don't use sorted or sort."
```
```wrong
def merge(left, right):
    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] < right[j]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    return merged
```
:::

::: exercise partition "Split around a pivot"
Write `partition(items, pivot)`. It returns three lists: the items that are smaller, equal, and larger, each in their original order. Go through the list **once**.

```starter
def partition(items, pivot):
    return [], [], []

print(partition([5, 2, 8, 5, 1], 5))
```
hint: Start with three empty lists, and use `if`, `elif` and `else` in one loop.
```solution
def partition(items, pivot):
    smaller, equal, larger = [], [], []
    for item in items:
        if item < pivot:
            smaller.append(item)
        elif item > pivot:
            larger.append(item)
        else:
            equal.append(item)
    return smaller, equal, larger

print(partition([5, 2, 8, 5, 1], 5))
```

```tests
# Three groups
assert tuple(map(list, partition([5, 2, 8, 5, 1], 5))) == ([2, 1], [5, 5], [8]), f"I got {partition([5, 2, 8, 5, 1], 5)}."
# A pivot that isn't in there
assert tuple(map(list, partition([3, 9], 5))) == ([3], [], [9])
# Once through the list
def _once():
    yield from [3, 5, 7]
assert tuple(map(list, partition(_once(), 5))) == ([3], [5], [7]), "It should also work for a generator, which you can read only once."
```
```wrong
def partition(items, pivot):
    return ([i for i in items if i < pivot], [i for i in items if i == pivot], [i for i in items if i > pivot])
```
:::

::: exercise kth-smallest "The k-th smallest, without sorting everything"
Write `kth_smallest(items, k)`, where `k=1` is the smallest. Use the idea of quicksort: split around a pivot, and then go on in **only the part** that it must be in.

```starter
def kth_smallest(items, k):
    return sorted(items)[k - 1]

print(kth_smallest([7, 2, 9, 4], 2))
```
hint: If there are at least `k` smaller ones, it's among those.
hint: If not, and `k` is at most `len(smaller) + len(equal)`, it's the pivot. Otherwise look in `larger`, for number `k - len(smaller) - len(equal)`.
```solution
import random

def kth_smallest(items, k):
    pivot = random.choice(items)
    smaller = [item for item in items if item < pivot]
    equal = [item for item in items if item == pivot]
    if k <= len(smaller):
        return kth_smallest(smaller, k)
    if k <= len(smaller) + len(equal):
        return pivot
    larger = [item for item in items if item > pivot]
    return kth_smallest(larger, k - len(smaller) - len(equal))

print(kth_smallest([7, 2, 9, 4], 2))
```
This is called quickselect. On average it takes `O(n)` steps, because the part that's left gets smaller and smaller.

```tests
import random as _r
# All positions
_l = [7, 2, 9, 4]
assert [kth_smallest(_l, k) for k in (1, 2, 3, 4)] == [2, 4, 7, 9], f"For k = 1 to 4 I got {[kth_smallest(_l, k) for k in (1, 2, 3, 4)]}."
# With doubles
_d = [3, 1, 3, 3, 2]
assert [kth_smallest(_d, k) for k in range(1, 6)] == [1, 2, 3, 3, 3]
# A longer list
_s = _r.Random(4).choices(range(50), k=200)
assert all(kth_smallest(_s, k) == sorted(_s)[k - 1] for k in (1, 77, 150, 200))
# Without sorting
assert "sort" not in _source, "Don't sort. Split around a pivot."
```
```wrong
import random

def kth_smallest(items, k):
    pivot = random.choice(items)
    smaller = [item for item in items if item < pivot]
    larger = [item for item in items if item > pivot]
    if k <= len(smaller):
        return kth_smallest(smaller, k)
    if k == len(smaller) + 1:
        return pivot
    return kth_smallest(larger, k - len(smaller) - 1) if larger else pivot
```
:::

## Quiz

```quiz
? Why is merge sort `O(n log n)`?
- Because it sorts `n` lists :: The number of lists isn't the point.
+ Because there are about `log n` levels, and each level costs `n` steps :: Halving gives the levels, and merging costs the steps.
- Because it uses recursion :: Recursion can also be `O(n)`, or `O(2ⁿ)`.

? What does "stable" mean?
- It never crashes :: That would be nice too.
+ Equal items keep their original order :: So you can sort by one thing after the other.
- It takes the same time for every list :: That has nothing to do with it.

? What's a bad pivot for quicksort?
- One in the middle of the values :: That's the best one.
+ The smallest or largest value, each time again :: Then only one item goes off at each step.
- A random one :: That's a good choice.
```
