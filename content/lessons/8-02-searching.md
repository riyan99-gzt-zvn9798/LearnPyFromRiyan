---
id: 8.2
title: Searching
summary: Find something in twenty steps among a million items.
before: Big O (lesson 8.1), `while` loops and lists
related: 3.1, 8.1, 8.7, 8.9
source: GE138 | The Recursive Book of Recursion | Al Sweigart | chapter 5, Divide-and-Conquer Algorithms (Binary Search) | https://inventwithpython.com/recursion/chapter5.html
source: GE028 | Data Structures and Information Retrieval in Python | Allen B. Downey | Implementing Mapping Types (analysis of search algorithms) | https://allendowney.github.io/DSIRP/hashmap.html
source: GE093 | Python documentation | Python Software Foundation | library, bisect | https://docs.python.org/3/library/bisect.html
---

## What it is and when to use it

How do you look for a word in a paper dictionary? You don't start at page 1. You open it in the middle. Too far? Then it must be in the first half, and you do the same again there.

That's **binary search**. Every step throws away half of what's left, so a million items take only 20 steps. There's one condition: the items must be **sorted**.

- Not sorted, and you search once: walk through it (**linear search**). That's what `in` and `index` do.
- Sorted: binary search. Python has it ready-made, in the module `bisect`.
- You search often, and only want to know "is it there?": use a set or a dictionary.

Binary search has one more strength: it also finds the place where something *would* be. "What's the first price above 50?" A set can't answer that.

## The syntax

```syntax
from bisect import bisect_left, bisect_right, insort

prices = [10, 20, 20, 30]
bisect_left(prices, 20)
bisect_right(prices, 20)
insort(prices, 25)
---
bisect_left(prices, 20) :: The position of the first 20: 1. If there's no 20, it's the position where it would go.
bisect_right(prices, 20) :: The position just after the last 20: 3.
insort(prices, 25) :: Puts 25 in the right place, so the list stays sorted.
```

## See it happen

Where's the 31? `low` and `high` are the ends of the part where it can still be. The dimmed cells are out of the game.

```picture "Halving"
items = [3, 8, 15, 22, 31, 40, 57]
low, high = 0, 6
while low <= high:
    middle = (low + high) // 2
    if items[middle] == 31:
        break
    if items[middle] < 31:
        low = middle + 1
    else:
        high = middle - 1
---
def draw(line, v, stack):
    if line not in (2, 4, 6, 8, 10):
        return None
    items, low, high = v["items"], v["low"], v["high"]
    out = [i for i in range(7) if not low <= i <= high]
    m = v.get("middle") if line in (4, 6) else None
    return row(items, dim=out, wide=36, names={"low": low, "high": high, **({"middle": m} if m is not None else {})}, now=[m] if line == 4 else [], good=[m] if line == 6 else [])
---
- At first, it can be anywhere.
- Look in the middle: 22.
- 22 is too small. So it must be to the right of it, and `low` moves.
- The middle of what's left: 40.
- 40 is too large, so `high` moves to the left of it.
- One cell is left. Is that the one?
- Yes. Three looks, for seven items.
```

## Examples

### Write it yourself

```python "Binary search"
def find(items, wanted):
    """Position of wanted in a sorted list, or None."""
    low, high = 0, len(items) - 1
    while low <= high:
        middle = (low + high) // 2
        if items[middle] == wanted:
            return middle
        if items[middle] < wanted:
            low = middle + 1
        else:
            high = middle - 1
    return None

names = ["Ana", "Bo", "Cleo", "Dee", "Eli", "Fay"]
print(find(names, "Dee"), find(names, "Zoe"))
```
```output
3 None
```

It works for everything that can be compared with `<`, so for texts too.

### How many looks?

```python "A million items"
def count_looks(size, wanted):
    low, high, looks = 0, size - 1, 0
    while low <= high:
        middle = (low + high) // 2
        looks += 1
        if middle == wanted:
            return looks
        if middle < wanted:
            low = middle + 1
        else:
            high = middle - 1

for size in [10, 1000, 1_000_000]:
    print(f"{size:>9} items: at most {max(count_looks(size, n) for n in range(0, size, max(1, size // 997)))} looks")
```
```output
       10 items: at most 4 looks
     1000 items: at most 10 looks
  1000000 items: at most 20 looks
```

### Let bisect do it

```python "Counting in a sorted list"
from bisect import bisect_left, bisect_right, insort

temperatures = sorted([18, 21, 15, 18, 24, 19, 18])
print(temperatures)

print("how many times 18:", bisect_right(temperatures, 18) - bisect_left(temperatures, 18))
print("how many below 20:", bisect_left(temperatures, 20))
print("first one above 20:", temperatures[bisect_right(temperatures, 20)])

insort(temperatures, 20)
print(temperatures)
```
```output
[15, 18, 18, 18, 19, 21, 24]
how many times 18: 3
how many below 20: 5
first one above 20: 21
[15, 18, 18, 18, 19, 20, 21, 24]
```

### A realistic one: a table with steps

```python "Which rate applies?"
from bisect import bisect_right

# From this weight on, you pay this much
WEIGHTS = [0, 1, 5, 20]
COSTS = [4, 7, 12, 30]

def postage(weight):
    if weight < 0:
        raise ValueError("weight can't be negative")
    return COSTS[bisect_right(WEIGHTS, weight) - 1]

print([postage(weight) for weight in [0.2, 1, 4.9, 5, 100]])

GRADES = "FEDCBA"
print([GRADES[bisect_right([40, 50, 60, 70, 80], score)] for score in [39, 40, 79, 95]])
```
```output
[4, 7, 7, 12, 30]
['F', 'E', 'B', 'A']
```

That's shorter than a row of `elif`s, and the table can come from a file.

> **Try this:** where does a parcel of exactly 20 kilos end up? And with `bisect_left`?

## Common mistakes

### The list isn't sorted

```python wrong "It looks in the wrong half"
from bisect import bisect_left

items = [30, 10, 20]
place = bisect_left(items, 30)
print(place < len(items) and items[place] == 30)
```
```output
False
```

The 30 is in there, but binary search doesn't find it, and there's no error. Sort first. If you have to sort just for one search, `in` is quicker.

### `bisect_left` isn't "found"

```python wrong "What's at that place?"
from bisect import bisect_left

names = ["Ana", "Cleo"]
print(names[bisect_left(names, "Bo")])
```
```output
Cleo
```

It gives the place where "Bo" *would* go. Check if it's really there, and also that the place isn't past the end:

```python fixed "Check both"
from bisect import bisect_left

def contains(items, wanted):
    place = bisect_left(items, wanted)
    return place < len(items) and items[place] == wanted

names = ["Ana", "Cleo"]
print(contains(names, "Bo"), contains(names, "Cleo"), contains(names, "Zoe"))
```
```output
False True False
```

### Off by one

With `low = middle` instead of `middle + 1`, the search can go on for ever with two items left. Always try your own version with 0, 1 and 2 items, and with something that isn't there.

## Exercises

::: exercise first-at-least "The first that's large enough"
Write `first_at_least(numbers, limit)`. The list is sorted. Return the first number that's `limit` or more, or `None` if there isn't one. Use `bisect`.

```starter
def first_at_least(numbers, limit):
    return numbers[0]

print(first_at_least([10, 20, 30], 15))
```
hint: `bisect_left` gives the position of the first number that isn't smaller than `limit`.
hint: If that position is `len(numbers)`, there's none.
```solution
from bisect import bisect_left

def first_at_least(numbers, limit):
    place = bisect_left(numbers, limit)
    return numbers[place] if place < len(numbers) else None

print(first_at_least([10, 20, 30], 15))
```

```tests
# In between, and exactly
assert first_at_least([10, 20, 30], 15) == 20 and first_at_least([10, 20, 30], 20) == 20, f"For 15 and 20 I got {first_at_least([10, 20, 30], 15)} and {first_at_least([10, 20, 30], 20)}."
# At the ends
assert first_at_least([10, 20, 30], 1) == 10
try:
    assert first_at_least([10, 20, 30], 31) is None and first_at_least([], 5) is None
except IndexError:
    raise AssertionError("If no number is large enough, return None.") from None
# Without walking through the list
class _Count(list):
    looks = 0
    def __getitem__(self, i):
        _Count.looks += 1
        return super().__getitem__(i)
    def __iter__(self): raise AssertionError("Use bisect, instead of a loop over the whole list.")
_c = _Count(range(0, 200000, 2))
assert first_at_least(_c, 99999) == 100000
```
```wrong
from bisect import bisect_right

def first_at_least(numbers, limit):
    place = bisect_right(numbers, limit)
    return numbers[place] if place < len(numbers) else None
```
:::

::: exercise guess-number "Guess in as few turns as possible"
I'm thinking of a number from `low` to `high`. `answer(guess)` says `"higher"`, `"lower"` or `"yes"`. Write `guess_all(low, high, answer)`, which returns the list of your guesses. For 1 to 100, you never need more than 7.

```starter
def guess_all(low, high, answer):
    guesses = []
    for guess in range(low, high + 1):
        guesses.append(guess)
        if answer(guess) == "yes":
            return guesses

secret = 42
print(guess_all(1, 100, lambda n: "yes" if n == secret else "higher" if n < secret else "lower"))
```
hint: Always guess the middle: `(low + high) // 2`.
hint: After "higher", `low = guess + 1`. After "lower", `high = guess - 1`.
```solution
def guess_all(low, high, answer):
    guesses = []
    while low <= high:
        guess = (low + high) // 2
        guesses.append(guess)
        reply = answer(guess)
        if reply == "yes":
            return guesses
        if reply == "higher":
            low = guess + 1
        else:
            high = guess - 1

secret = 42
print(guess_all(1, 100, lambda n: "yes" if n == secret else "higher" if n < secret else "lower"))
```

```tests
def _play(secret, low=1, high=100):
    count = 0
    def answer(n):
        nonlocal count
        count += 1
        if count > 200:
            raise AssertionError(f"After 200 guesses, {secret} still isn't found.")
        return "yes" if n == secret else "higher" if n < secret else "lower"
    return guess_all(low, high, answer)
# It finds every number
assert all(_play(n)[-1] == n for n in range(1, 101)), "The last guess should be the number."
# In at most 7 turns
_most = max(len(_play(n)) for n in range(1, 101))
assert _most <= 7, f"For some numbers it takes {_most} guesses."
# Another range
assert _play(5, 5, 5) == [5] and _play(-3, -10, 10)[-1] == -3
```
```wrong
def guess_all(low, high, answer):
    guesses = []
    guess = (low + high) // 2
    while True:
        guesses.append(guess)
        reply = answer(guess)
        if reply == "yes":
            return guesses
        guess += 1 if reply == "higher" else -1
```
:::

::: exercise last-good "The last version that worked"
There are versions 1 to `n`. From some version on, they're all broken. `works(version)` tells if a version works, but it takes long. Write `first_broken(n, works)`, which finds the first broken version with as few calls as possible. There's always at least one broken version.

```starter
def first_broken(n, works):
    for version in range(1, n + 1):
        if not works(version):
            return version

print(first_broken(10, lambda version: version < 7))
```
hint: If the middle one works, the first broken one is after it. If it doesn't, it's the middle one or earlier.
hint: `while low < high:` with `low = middle + 1` or `high = middle`. In the end, they meet.
```solution
def first_broken(n, works):
    low, high = 1, n
    while low < high:
        middle = (low + high) // 2
        if works(middle):
            low = middle + 1
        else:
            high = middle
    return low

print(first_broken(10, lambda version: version < 7))
```
This is what `git bisect` does.

```tests
def _run(n, bad):
    asked = []
    def works(v):
        asked.append(v)
        assert 1 <= v <= n, f"There's no version {v}."
        if len(asked) > 5000:
            raise AssertionError("It goes on for ever.")
        return v < bad
    return first_broken(n, works), len(asked)
# Every possible place
assert all(_run(10, bad)[0] == bad for bad in range(1, 11)), "It doesn't find every first broken version."
assert _run(1, 1)[0] == 1
# With few calls
_calls = max(_run(1000, bad)[1] for bad in (1, 2, 500, 501, 999, 1000))
assert _calls <= 11, f"For 1000 versions it needs {_calls} calls. 10 is enough."
```
```wrong
def first_broken(n, works):
    low, high = 1, n
    while low < high:
        middle = (low + high) // 2
        if works(middle):
            low = middle + 1
        else:
            high = middle - 1
    return low
```
:::

## Quiz

```quiz
? You have a sorted list of 1000 numbers. How many looks does binary search need at most?
- 1000 :: That's walking through it.
- 500 :: Each look throws away half, not one.
+ 10 :: 1000, 500, 250, 125 ... after ten halvings there's one left.

? What does this print?
| from bisect import bisect_left
| print(bisect_left([10, 20, 30], 25))
- `None` :: It always gives a position.
+ `2` :: That's where 25 would go: between 20 and 30.
- `1` :: At position 1 there's 20, and 25 comes after it.

? When is `x in items` better than binary search?
- If the list is sorted and large :: Then binary search wins.
+ If the list isn't sorted, and you search only once :: Sorting takes longer than walking through it.
- Never :: It depends on the situation.
```
