---
id: 8.1
title: Big O
summary: Predict how much slower a program gets when there's more data.
before: loops, lists, sets and dictionaries (modules 2 and 3)
related: 3.7, 7.11, 8.2, 8.4, 8.7
source: GE083 | Problem Solving with Algorithms and Data Structures using Python | Brad Miller and David Ranum | chapter 2, Algorithm Analysis | https://runestone.academy/ns/books/published/pythonds3/AlgorithmAnalysis/BigONotation.html
source: GE013 | Beyond the Basic Stuff with Python | Al Sweigart | chapter 13, Measuring Performance and Big O Algorithm Analysis | https://inventwithpython.com/beyond/chapter13.html
source: GE028 | Data Structures and Information Retrieval in Python | Allen B. Downey | Implementing Mapping Types | https://allendowney.github.io/DSIRP/hashmap.html
---

## What it is and when to use it

An **algorithm** is a recipe: a series of steps that solves a problem. For most problems there's more than one, and with little data they're all fast. The difference shows when the data grows. With ten names, it doesn't matter how you look for doubles. With a million, one way takes a second, and another takes a week.

**Big O** describes that growth. It doesn't say how many seconds something takes. It says what happens if there's twice as much data. Does it take equally long? Twice as long? Four times?

You'd use it before you write something that has to work with a lot of data, and when a program that was always fast has become slow.

## The syntax

You write it as `O(...)`, with `n` for the amount of data.

| Big O | With twice the data | Example |
|---|---|---|
| `O(1)` | the same | look something up in a dictionary |
| `O(log n)` | one step more | halve a sorted list, again and again |
| `O(n)` | 2 times | walk through a list |
| `O(n log n)` | a bit more than 2 times | `sorted` |
| `O(n²)` | 4 times | a loop in a loop |
| `O(2ⁿ)` | hopeless | try every combination |

Two rules make it easy:

- **Only the fastest-growing part counts.** `n² + 5n + 100` is simply `O(n²)`. For large `n`, you don't notice the rest.
- **Fixed factors don't count.** Three loops after each other are still `O(n)`. Twice as fast is nice, but it doesn't change the growth.

### How do you see it in code?

- One loop over the data: `O(n)`.
- A loop inside a loop, both over the data: `O(n²)`.
- Each step halves what's left: `O(log n)`.
- Watch for hidden loops: `x in a_list`, `a_list.index(x)`, `sum(...)`, `max(...)` and slices all walk through the data.

### What do the containers cost?

| Action | list | dict or set |
|---|---|---|
| `x in items` | `O(n)` | `O(1)` |
| `items[i]`, `d[key]` | `O(1)` | `O(1)` |
| add at the end, or a key | `O(1)` | `O(1)` |
| add or remove at the front | `O(n)` | |
| `sorted(items)` | `O(n log n)` | `O(n log n)` |

## See it happen

How many steps for 8, 16, 32 and 64 items?

```picture "The same data, three recipes"
---
import math
def show(name, f, look):
    sizes = [8, 16, 32, 64]
    values = [round(f(n)) for n in sizes]
    pic = Picture()
    pic.text(0, 14, name, "dim")
    for i, (n, v) in enumerate(zip(sizes, values)):
        y = 26 + i * 34
        pic.text(0, y + 20, f"n={n}")
        wide = max(3, min(150, v / 64 * 150 if f(64) <= 64 else v / f(64) * 150))
        pic.cell(52, y, wide, 26, "", look)
        pic.text(52 + wide + 6, y + 19, v)
    pic.width = 265
    return pic
steps = [show("O(log n): halving", math.log2, "b"), show("O(n): one loop", lambda n: n, "a"), show("O(n^2): a loop in a loop", lambda n: n * n, "c")]
---
- Twice the data, and one step more. That's hardly noticeable, also for a million items: 20 steps.
- Twice the data, twice the steps. Often that can't be avoided: you have to look at everything at least once.
- Twice the data, four times the steps. At 64 items, it's 4096. At a million, a million million.
```

## Examples

### Count the steps

```python "Two ways to find a double"
def loop_in_loop(items):
    steps = 0
    for i, first in enumerate(items):
        for second in items[i + 1:]:
            steps += 1
            if first == second:
                return True, steps
    return False, steps

def with_a_set(items):
    steps = 0
    seen = set()
    for item in items:
        steps += 1
        if item in seen:
            return True, steps
        seen.add(item)
    return False, steps

for n in [10, 100, 1000]:
    items = list(range(n))                 # no doubles: the worst case
    print(f"n={n:<5} loop in loop: {loop_in_loop(items)[1]:>7}   with a set: {with_a_set(items)[1]:>5}")
```
```output
n=10    loop in loop:      45   with a set:    10
n=100   loop in loop:    4950   with a set:   100
n=1000  loop in loop:  499500   with a set:  1000
```

Ten times the data costs the first one a hundred times the steps. The second one trades memory for time: the set takes up space, too.

### Best and worst

```python "It depends on the data"
def find(items, wanted):
    for steps, item in enumerate(items, start=1):
        if item == wanted:
            return steps
    return len(items)

names = [f"name{n}" for n in range(1000)]
print("first one:", find(names, "name0"))
print("last one:", find(names, "name999"))
print("not there:", find(names, "nobody"))
print("on average:", sum(find(names, name) for name in names) / len(names))
```
```output
first one: 1
last one: 1000
not there: 1000
on average: 500.5
```

Big O usually means the **worst case**: 1000 steps for 1000 names. On average it's half of that, but half of `n` still grows with `n`, so it's `O(n)` as well.

### A hidden loop

```python "One line can be a whole loop"
def unique_slow(items):
    result = []
    for item in items:
        if item not in result:        # this looks through the whole result
            result.append(item)
    return result

def unique(items):
    return list(dict.fromkeys(items))

items = [n % 700 for n in range(5000)]
assert unique(items) == unique_slow(items)

import timeit
slow = timeit.timeit(lambda: unique_slow(items), number=1)
fast = timeit.timeit(lambda: unique(items), number=1)
print("The hidden loop is at least 20 times as slow:", slow > 20 * fast)
```
```output
The hidden loop is at least 20 times as slow: True
```

`unique_slow` has only one `for`, but `not in result` is a loop too. So it's `O(n²)`.

### A realistic one: will it be ready tonight?

```python "Estimate before you start"
import math

GROWTH = {
    "O(n)": lambda n: n,
    "O(n log n)": lambda n: n * math.log2(n),
    "O(n^2)": lambda n: n ** 2,
}

def estimate(seconds, measured, planned, growth):
    """If n = measured took this long, how long does n = planned take?"""
    return seconds * growth(planned) / growth(measured)

def readable(seconds):
    for size, name in [(86400, "days"), (3600, "hours"), (60, "minutes")]:
        if seconds >= size:
            return f"{seconds / size:.1f} {name}"
    return f"{seconds:.1f} seconds"

for name, growth in GROWTH.items():
    print(f"{name:11} {readable(estimate(0.5, 1000, 1_000_000, growth))}")
```
```output
O(n)        8.3 minutes
O(n log n)  16.7 minutes
O(n^2)      5.8 days
```

You try your program with 1000 rows, and it takes half a second. With a million rows, it takes eight minutes, a quarter of an hour, or nearly six days. It's good to know that before you go home.

> **Try this:** what does it say for `O(log n)`, such as looking something up in a sorted list?

## Common mistakes

### Thinking that `O(1)` means fast

It means: it doesn't get slower with more data. Something that always takes a minute is `O(1)` as well. And for ten items, an `O(n²)` recipe can win, because its steps are simple. Growth only matters when things grow.

### Improving the wrong part

If a program first sorts (`O(n log n)`) and then does a loop in a loop (`O(n²)`), the sorting doesn't matter. Look for the part that grows the fastest.

### Forgetting the second size

```python wrong "Two lists: n times m"
def shared(a, b):
    return [item for item in a if item in b]

print(shared([1, 2, 3], [2, 3, 4]))
```
```output
[2, 3]
```

If `a` has `n` items, and `b` has `m`, this takes `n × m` steps. With 1000 and 1000, that's a million. Make a set of `b` first, and it's `n + m`: 2000.

## Exercises

::: exercise which-growth "Measure the growth"
Write `growth(steps_small, steps_large)`. The first number is the steps for `n` items, and the second for `2n` items. Return `"O(1)"` if they're equal, `"O(n)"` if it's twice as much, and `"O(n^2)"` if it's four times as much. It needn't be exact: 10 percent more or less is fine. For anything else, return `"something else"`.

```starter
def growth(steps_small, steps_large):
    return "O(n)"

print(growth(100, 205))
```
hint: Calculate `ratio = steps_large / steps_small`.
hint: `abs(ratio - 2) <= 0.2` means: 2, with 10 percent to spare.
```solution
def growth(steps_small, steps_large):
    ratio = steps_large / steps_small
    for expected, name in [(1, "O(1)"), (2, "O(n)"), (4, "O(n^2)")]:
        if abs(ratio - expected) <= expected * 0.1:
            return name
    return "something else"

print(growth(100, 205))
```

```tests
# The three kinds
assert [growth(50, 50), growth(100, 200), growth(100, 400)] == ["O(1)", "O(n)", "O(n^2)"], f"I got {[growth(50, 50), growth(100, 200), growth(100, 400)]}."
# Not quite exact
assert growth(100, 205) == "O(n)" and growth(45, 190) == "O(n^2)", f"For 45 and 190 I got {growth(45, 190)}."
# Something else
assert growth(100, 300) == "something else", f"For 100 and 300 I got {growth(100, 300)}."
assert growth(100, 230) == "something else", f"230 is more than 10 percent away from 200, but for 100 and 230 I got {growth(100, 230)}."
```
```wrong
def growth(steps_small, steps_large):
    ratio = round(steps_large / steps_small)
    return {1: "O(1)", 2: "O(n)", 4: "O(n^2)"}.get(ratio, "something else")
```
:::

::: exercise pair-sum "From n² to n"
`has_pair(numbers, total)` tells if two different positions in the list add up to `total`. It tries every pair. Rewrite it with one loop and a set.

```starter
def has_pair(numbers, total):
    for i in range(len(numbers)):
        for j in range(i + 1, len(numbers)):
            if numbers[i] + numbers[j] == total:
                return True
    return False

print(has_pair([4, 9, 1, 7], 11))
```
hint: For each number, you know which partner you need: `total - number`.
hint: Have you seen that partner before? Keep a set of the numbers you've had.
```solution
def has_pair(numbers, total):
    seen = set()
    for number in numbers:
        if total - number in seen:
            return True
        seen.add(number)
    return False

print(has_pair([4, 9, 1, 7], 11))
```

```tests
# Yes and no
assert has_pair([4, 9, 1, 7], 11) is True and has_pair([4, 9, 1, 7], 100) is False
# A number can't be its own partner
assert has_pair([5, 1], 10) is False, "There's only one 5, so 5 + 5 isn't possible."
assert has_pair([5, 1, 5], 10) is True, "Here there are two fives."
# Quick for a long list
import time as _t
_n = list(range(0, 40000, 2))
_s = _t.perf_counter()
assert has_pair(_n, 1) is False
assert _t.perf_counter() - _s < 0.5, "For 20,000 numbers it takes too long. Is there still a loop in a loop?"
```
```wrong
def has_pair(numbers, total):
    known = set(numbers)
    return any(total - number in known for number in numbers)
```
:::

::: exercise count-steps "How many steps?"
Write `halving_steps(n)`. It counts how many times you can halve `n` (with `//`) until it's 1. That's how many steps it takes to find something in a sorted list of `n` items.

```starter
def halving_steps(n):
    return n

for n in [8, 1000, 1_000_000]:
    print(n, halving_steps(n))
```
hint: `while n > 1:` and in it `n //= 2`.
```solution
def halving_steps(n):
    steps = 0
    while n > 1:
        n //= 2
        steps += 1
    return steps

for n in [8, 1000, 1_000_000]:
    print(n, halving_steps(n))
```
A thousand times more data, and only ten steps more.

```tests
# 8 is halved three times
assert halving_steps(8) == 3 and halving_steps(1) == 0, f"For 8 and 1 I got {halving_steps(8)} and {halving_steps(1)}."
# Large numbers
assert halving_steps(1000) == 9 and halving_steps(1_000_000) == 19, f"For 1000 and a million I got {halving_steps(1000)} and {halving_steps(1_000_000)}."
```
```wrong
def halving_steps(n):
    steps = 0
    while n > 0:
        n //= 2
        steps += 1
    return steps
```
:::

## Quiz

```quiz
? A program takes 1 second for 1000 rows, and it's `O(n²)`. How long does it take for 10,000 rows?
- 10 seconds :: That's what `O(n)` would do.
+ 100 seconds :: Ten times the data, 10 × 10 times the work.
- 1 second :: Only an `O(1)` program doesn't notice.

? A function first walks through all the items to add them up, and then walks through them again to print them. What's its Big O?
- `O(n²)` :: The loops are after each other, not inside each other.
+ `O(n)` :: Two times `n` steps. Fixed factors don't count.
- `O(2)` :: The number of steps grows with the list.

? Why is `x in a_set` faster than `x in a_list` for a large collection?
- A set is always sorted :: It isn't.
+ A set knows where to look, and a list has to be searched from the start :: `O(1)` against `O(n)`.
- A set is smaller :: It takes more memory, in fact.
```
