---
id: 8.13
title: Dynamic programming
summary: Solve each small part once, write down the answer, and build up the large one.
before: recursion (lesson 8.8) and caching (lesson 6.6)
related: 2.12, 6.6, 8.1, 8.8, 8.12
source: GE138 | The Recursive Book of Recursion | Al Sweigart | chapter 7, Memoization and Dynamic Programming | https://inventwithpython.com/recursion/chapter7.html
source: GE083 | Problem Solving with Algorithms and Data Structures using Python | Brad Miller and David Ranum | chapter 4.12, Dynamic Programming | https://runestone.academy/ns/books/published/pythonds3/Recursion/DynamicProgramming.html
---

## What it is and when to use it

In how many ways can you climb 30 stairs, one or two at a time? You can work it out with recursion. But then you calculate the answer for 5 stairs thousands of times, because every route comes past there.

**Dynamic programming** has a fancy name, and a simple idea: if the same small questions come back again and again, write down the answers. There are two ways:

- **From the top down**: ordinary recursion, with a memory. In Python, that's often just `@cache`.
- **From the bottom up**: fill in a table, beginning with the smallest question.

You can use it when a problem has two properties. The large answer can be made out of smaller answers. And the small questions overlap. Many problems of the kind "the cheapest", "the longest" or "in how many ways" are like that: comparing texts, planning, packing, giving change.

The hard part isn't the code. It's finding the right small question.

## The syntax

### Top down

```syntax
from functools import cache

@cache
def ways(stairs):
    if stairs <= 1:
        return 1
    return ways(stairs - 1) + ways(stairs - 2)
---
@cache :: Remembers each answer. That turns `O(2ⁿ)` into `O(n)`.
if stairs <= 1: :: The smallest questions, whose answers you know.
ways(stairs - 1) + ways(stairs - 2) :: The last step was one stair, or two.
```

### Bottom up

```syntax
def ways(stairs):
    table = [1, 1]
    for n in range(2, stairs + 1):
        table.append(table[n - 1] + table[n - 2])
    return table[stairs]
---
table = [1, 1] :: The answers for 0 and 1 stairs.
table[n - 1] + table[n - 2] :: Every new answer uses the ones that are there already.
```

| | top down | bottom up |
|---|---|---|
| How you write it | like you think | you have to find the order |
| Deep recursion | can be a problem | no |
| Works out | only what's needed | everything |

## See it happen

What's the smallest number of coins for each amount, with coins of 1, 3 and 4?

```picture "The table fills up"
coins = [1, 3, 4]
fewest = [0]
for amount in range(1, 8):
    options = [fewest[amount - coin] for coin in coins if coin <= amount]
    fewest.append(min(options) + 1)
---
def draw(line, v, stack):
    if line not in (2, 5):
        return None
    f, a = v["fewest"], v.get("amount", 0)
    if a in (4, 5):
        return None
    looked = [a - c for c in v["coins"] if c <= a] if line == 5 else []
    cells = f + [""] * (8 - len(f))
    return row(cells, "fewest coins for each amount", now=looked, good=[len(f) - 1], wide=33)
---
- For an amount of 0, you need 0 coins. The numbers below the cells are the amounts.
- For 1: take the coin of 1. Then 0 is left, and that costs 0 coins. Plus 1.
- For 2: only the coin of 1 fits. Then 1 is left.
- For 3: with a coin of 1, 2 is left (2 coins). With a coin of 3, nothing is left. That's better.
- For 6: look back 1, 3 and 4 places. The smallest there is 1, at amount 3. So 3 + 3, two coins.
- For 7: 3 + 4. Always taking the largest coin works here, but for 6 it would have given 4 + 1 + 1.
```

## Examples

### With and without a memory

```python "Count the calls"
from functools import cache

calls = 0

def ways(stairs):
    global calls
    calls += 1
    return 1 if stairs <= 1 else ways(stairs - 1) + ways(stairs - 2)

print(ways(20), "ways,", calls, "calls")

calls = 0

@cache
def ways(stairs):
    global calls
    calls += 1
    return 1 if stairs <= 1 else ways(stairs - 1) + ways(stairs - 2)

print(ways(20), "ways,", calls, "calls")
```
```output
10946 ways, 21891 calls
10946 ways, 21 calls
```

One line extra. For 80 stairs, the first version would take longer than the universe has existed.

### Change with the fewest coins

```python "And which coins are they?"
def change(coins, amount):
    fewest = [0] + [None] * amount
    last = [None] * (amount + 1)
    for total in range(1, amount + 1):
        for coin in coins:
            if coin <= total and fewest[total - coin] is not None:
                if fewest[total] is None or fewest[total - coin] + 1 < fewest[total]:
                    fewest[total] = fewest[total - coin] + 1
                    last[total] = coin
    if fewest[amount] is None:
        return None
    result = []
    while amount:
        result.append(last[amount])
        amount -= last[amount]
    return result

print(change([1, 3, 4], 6))
print(change([1, 2, 5, 10, 20, 50], 88))
print(change([5, 10], 3))
```
```output
[3, 3]
[1, 2, 5, 10, 20, 50]
None
```

The table says how *many*. To know *which* ones, also store the choice you made, and walk back at the end.

### How much do two texts differ?

```python "The number of changes"
from functools import cache

def changes(a, b):
    """How many letters do you have to add, remove or replace to get from a to b?"""
    @cache
    def solve(i, j):
        if i == len(a) or j == len(b):
            return (len(a) - i) + (len(b) - j)
        if a[i] == b[j]:
            return solve(i + 1, j + 1)
        return 1 + min(solve(i + 1, j), solve(i, j + 1), solve(i + 1, j + 1))
    return solve(0, 0)

print(changes("cake", "lake"), changes("tea", "teapot"), changes("sunday", "saturday"))

words = ["coffee", "cookie", "toffee", "copy"]
typed = "cofee"
print("Did you mean", min(words, key=lambda word: changes(typed, word)) + "?")
```
```output
1 3 3
Did you mean coffee?
```

The small question here is: "how many changes for the rest of `a` from `i`, and the rest of `b` from `j`?" Spelling checkers use this, and so does Python itself, for "Did you mean ...?".

### A realistic one: what do you pack?

```python "The most value that fits"
def pack(items, limit):
    """items = {name: (weight, value)}. Returns (value, names)."""
    best = [(0, ())] * (limit + 1)               # best[w]: the best for weight w
    for name, (weight, value) in items.items():
        for room in range(limit, weight - 1, -1):   # from large to small: each item only once
            old_value, names = best[room - weight]
            if old_value + value > best[room][0]:
                best[room] = (old_value + value, (*names, name))
    return best[limit]

gear = {"tent": (6, 30), "stove": (3, 14), "books": (4, 16), "camera": (2, 9), "food": (5, 25)}
for limit in [5, 10, 14]:
    value, names = pack(gear, limit)
    print(f"{limit:>2} kg: value {value}, {', '.join(names)}")
```
```output
 5 kg: value 25, food
10 kg: value 48, stove, camera, food
14 kg: value 69, tent, stove, food
```

This is the famous **knapsack problem**. Trying all subsets, as in [[8.8|lesson 8.8]], doubles the work with each item. The table needs only `items × limit` steps.

> **Try this:** what happens if the inner loop goes from small to large? Try it with a limit of 12, and look at the names.

## Common mistakes

### A greedy choice

```python wrong "The largest first"
def greedy(coins, amount):
    result = []
    for coin in sorted(coins, reverse=True):
        while coin <= amount:
            result.append(coin)
            amount -= coin
    return result

print(greedy([1, 3, 4], 6))
```
```output
[4, 1, 1]
```

3 + 3 is better. Taking what looks best right now is called **greedy**. It's fast, and for the coins of most countries it happens to be right. For other problems it isn't. Always check with a small example that you can work out by hand.

### Forgetting something in the question

If the answer also depends on how much money is left, then that has to be an argument (or a second dimension of the table) too. A cached function must not look at anything that changes outside it.

### A recursion that's too deep

`ways(5000)` with `@cache` gives a `RecursionError`: the first call goes 5000 levels down before there's any answer. Fill the table from the bottom up instead.

## Exercises

::: exercise stairs-three "Three at a time"
Write `ways(stairs)`: in how many ways can you climb the stairs if you may take 1, 2 or 3 at a time? `ways(3)` is 4: 1+1+1, 1+2, 2+1 and 3. It must also be quick for 100 stairs, and work for 5000.

```starter
def ways(stairs):
    if stairs < 0:
        return 0
    if stairs == 0:
        return 1
    return ways(stairs - 1) + ways(stairs - 2) + ways(stairs - 3)

print(ways(3), ways(10))
```
hint: Begin with `table = [1, 1, 2]`: the answers for 0, 1 and 2 stairs.
hint: Each new answer is the sum of the last three.
```solution
def ways(stairs):
    table = [1, 1, 2]
    while len(table) <= stairs:
        table.append(sum(table[-3:]))
    return table[stairs]

print(ways(3), ways(10))
```

```tests
# Small ones
assert [ways(n) for n in range(6)] == [1, 1, 2, 4, 7, 13], f"For 0 to 5 stairs I got {[ways(n) for n in range(6)]}."
# Without asking the same thing again and again
import sys as _s
_seen = 0
def _count(frame, event, arg):
    global _seen
    if event == "call" and frame.f_code.co_name == "ways":
        _seen += 1
        assert _seen < 20000, "For 25 stairs, it calls itself more than 20,000 times."
_old = _s.gettrace()
_s.settrace(_count)
try:
    _got = ways(25)
finally:
    _s.settrace(_old)
assert _got == 2555757, f"For 25 stairs I got {_got}."
# Many stairs
try:
    assert ways(5000) % 1000 == 529, "The answer for 5000 stairs isn't right."
except RecursionError:
    raise AssertionError("For 5000 stairs, the recursion is too deep. Use a table.") from None
```
```wrong
from functools import cache

@cache
def ways(stairs):
    if stairs < 0:
        return 0
    if stairs == 0:
        return 1
    return ways(stairs - 1) + ways(stairs - 2) + ways(stairs - 3)
```
:::

::: exercise best-houses "Not two neighbours"
Along a street, each house pays you a different amount for a charity. You can't ring at two houses next to each other. Write `most(amounts)`, the most you can collect. For `[3, 10, 9, 4, 8]` that's 20: 3 + 9 + 8.

```starter
def most(amounts):
    return max(sum(amounts[::2]), sum(amounts[1::2]))

print(most([3, 10, 9, 4, 8]))
```
hint: The small question: what's the most for the first `n` houses?
hint: Either you skip house `n`: the answer for `n - 1`. Or you ring there: its amount plus the answer for `n - 2`.
```solution
def most(amounts):
    before, best = 0, 0
    for amount in amounts:
        before, best = best, max(best, before + amount)
    return best

print(most([3, 10, 9, 4, 8]))
```
Only the last two answers are needed, so there's no table at all, just two names.

```tests
from itertools import product as _p
def _slow(a):
    return max(sum(x for x, on in zip(a, c) if on) for c in _p([0, 1], repeat=len(a)) if not any(c[i] and c[i + 1] for i in range(len(a) - 1)))
# The example
assert most([3, 10, 9, 4, 8]) == 20, f"I got {most([3, 10, 9, 4, 8])}."
# Sometimes you skip two houses
assert most([9, 1, 1, 9]) == 18, f"For [9, 1, 1, 9] I got {most([9, 1, 1, 9])}."
# Few houses
assert most([]) == 0 and most([5]) == 5 and most([2, 7]) == 7
# Many different streets
import random as _r
_s = _r.Random(2)
for _ in range(40):
    _a = [_s.randint(1, 20) for _ in range(_s.randint(1, 9))]
    assert most(_a) == _slow(_a), f"For {_a} I got {most(_a)}, and it should be {_slow(_a)}."
# A long street
assert most([1] * 5000) == 2500
```
```wrong
def most(amounts):
    taken = set()
    for i in sorted(range(len(amounts)), key=lambda i: -amounts[i]):
        if i - 1 not in taken and i + 1 not in taken:
            taken.add(i)
    return sum(amounts[i] for i in taken)
```
:::

::: exercise grid-paths "Through the grid"
You walk from the top left to the bottom right, and only go right or down. Write `cheapest(grid)`. Each cell has a cost, and you pay for every cell you're on, also the first and the last.

```starter
def cheapest(grid):
    return sum(grid[0]) + sum(row[-1] for row in grid[1:])

print(cheapest([[1, 3, 1], [1, 5, 1], [4, 2, 1]]))
```
hint: The small question: what's the cheapest way to get to **this** cell?
hint: You come from above or from the left. So it's this cell plus the cheaper of those two.
```solution
def cheapest(grid):
    best = []
    for r, line in enumerate(grid):
        row = []
        for c, cost in enumerate(line):
            options = []
            if r > 0:
                options.append(best[c])
            if c > 0:
                options.append(row[c - 1])
            row.append(cost + min(options, default=0))
        best = row
    return best[-1]

print(cheapest([[1, 3, 1], [1, 5, 1], [4, 2, 1]]))
```

```tests
# Around the 5
assert cheapest([[1, 3, 1], [1, 5, 1], [4, 2, 1]]) == 7, f"I got {cheapest([[1, 3, 1], [1, 5, 1], [4, 2, 1]])}."
# One row, one column, one cell
assert cheapest([[1, 2, 3]]) == 6 and cheapest([[1], [2]]) == 3 and cheapest([[4]]) == 4
# Always taking the cheaper neighbour isn't good enough
assert cheapest([[1, 2, 9], [3, 9, 9], [1, 1, 1]]) == 7, f"For [[1, 2, 9], [3, 9, 9], [1, 1, 1]] I got {cheapest([[1, 2, 9], [3, 9, 9], [1, 1, 1]])}, and it's 7."
# The grid stays the same
_g = [[1, 2], [3, 4]]
cheapest(_g)
assert _g == [[1, 2], [3, 4]], "The grid of the caller changed."
# A large one
assert cheapest([[1] * 120 for _ in range(120)]) == 239
```
```wrong
def cheapest(grid):
    r = c = 0
    total = grid[0][0]
    while r < len(grid) - 1 or c < len(grid[0]) - 1:
        right = grid[r][c + 1] if c < len(grid[0]) - 1 else float("inf")
        down = grid[r + 1][c] if r < len(grid) - 1 else float("inf")
        if right < down:
            c += 1
        else:
            r += 1
        total += grid[r][c]
    return total
```
:::

## Quiz

```quiz
? When does dynamic programming help?
- For every recursive function :: For merge sort it doesn't: the halves are all different.
+ When the same small questions come back many times :: Then you only have to answer each one once.
- When there's a lot of data :: That's not enough.

? What does `@cache` do for a slow recursive function with overlapping questions?
- It makes each call faster :: Each call takes just as long.
+ It makes sure that each question is answered only once :: Often that's the difference between years and milliseconds.
- It turns it into a loop :: The recursion stays, and so does its depth.

? A greedy method takes the best-looking choice at each step. Is the result always the best?
- Yes, that's why it's called the best choice :: Try it with coins of 1, 3 and 4, and an amount of 6.
+ No, only for some problems :: So check it with small examples first.
- Only if you sort first :: Sorting doesn't solve it.
```
