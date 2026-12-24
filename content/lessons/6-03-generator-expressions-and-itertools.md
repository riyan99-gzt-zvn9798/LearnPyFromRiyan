---
id: 6.3
title: Generator expressions and itertools
summary: Generators in one line, and a toolbox of ready-made loops.
before: generators (lesson 6.2) and comprehensions (lesson 3.9)
related: 3.3, 3.9, 6.2, 8.10
source: GE111 | Python 3 Module of the Week | Doug Hellmann | itertools, Iterator Functions | https://pymotw.com/3/itertools/index.html
source: GE093 | Python documentation | Python Software Foundation | library, itertools | https://docs.python.org/3/library/itertools.html
source: GE093 | Python documentation | Python Software Foundation | Functional programming guide, Generator expressions and list comprehensions | https://docs.python.org/3/howto/functional.html#generator-expressions-and-list-comprehensions
---

## What it is and when to use it

A comprehension between square brackets makes a whole list. Between **round** brackets, it makes a generator: it hands out the items one at a time. That's called a **generator expression**. Use it when you only pass the items on, to `sum`, `max`, `any` or a loop.

The module `itertools` has the loops that programmers write again and again: put lists after each other, take the first ten, make groups, make all combinations. They're lazy too, and fast. When you're about to write a loop with a counter and three `if`s, look here first.

## The syntax

```syntax
total = sum(price * 1.2 for price in prices)
big = (p for p in prices if p > 100)
---
price * 1.2 for price in prices :: A generator expression. If it's the only argument, you don't need extra brackets.
(p for p in prices if p > 100) :: On its own, it needs round brackets. Nothing has been calculated yet.
```

### The most useful tools

```values "Join, cut and combine"
from itertools import accumulate, batched, chain, combinations, islice, pairwise, permutations, product, repeat, takewhile, zip_longest
---
list(chain([1, 2], [3])) :: [1, 2, 3] :: after each other
list(chain.from_iterable([[1, 2], [3]])) :: [1, 2, 3] :: the same, for a list of lists
list(islice("abcdef", 3)) :: ['a', 'b', 'c'] :: the first three
list(islice("abcdef", 1, 4)) :: ['b', 'c', 'd'] :: a slice of something without positions
list(batched("abcde", 2)) :: [('a', 'b'), ('c', 'd'), ('e',)] :: in packets of two
list(pairwise([1, 4, 9])) :: [(1, 4), (4, 9)] :: every item with its neighbour
list(accumulate([1, 2, 3])) :: [1, 3, 6] :: running total
list(takewhile(str.isdigit, "12ab3")) :: ['1', '2'] :: until it's no longer true
list(zip_longest("ab", "x", fillvalue="-")) :: [('a', 'x'), ('b', '-')] :: `zip` that doesn't stop early
list(product("ab", [1, 2])) :: [('a', 1), ('a', 2), ('b', 1), ('b', 2)] :: everything with everything
list(combinations("abc", 2)) :: [('a', 'b'), ('a', 'c'), ('b', 'c')] :: all pairs, the order doesn't count
len(list(permutations("abc"))) :: 6 :: all orders
```

There's also `count(10)` (10, 11, 12, for ever), `cycle("ab")` (a, b, a, b, for ever), and `groupby`, which you'll see below.

## Examples

### No list in between

```python "The same answer, less memory"
import sys

squares_list = [n * n for n in range(100_000)]
squares = (n * n for n in range(100_000))

print(sys.getsizeof(squares_list) > 100 * sys.getsizeof(squares))
print(sum(squares) == sum(squares_list))
print(any(n > 50 for n in range(10**12)))
```
```output
True
True
True
```

The last line looks at 52 numbers, and not at a million million. `any` stops as soon as it knows the answer.

### Packets

```python "Three on a row"
from itertools import batched

photos = [f"photo{n}" for n in range(1, 9)]
for row in batched(photos, 3):
    print(" | ".join(row))
```
```output
photo1 | photo2 | photo3
photo4 | photo5 | photo6
photo7 | photo8
```

### Neighbours

```python "How much did it change?"
from itertools import pairwise

weights = [70.2, 69.8, 69.9, 68.7]
changes = [round(new - old, 1) for old, new in pairwise(weights)]
print(changes)
print("Longest walk down:", min(changes))
```
```output
[-0.4, 0.1, -1.2]
Longest walk down: -1.2
```

### Groups

```python "Expenses per day"
from itertools import groupby

expenses = [("mon", 12), ("tue", 5), ("mon", 3), ("tue", 20)]
expenses.sort(key=lambda pair: pair[0])

for day, group in groupby(expenses, key=lambda pair: pair[0]):
    amounts = [amount for _, amount in group]
    print(day, amounts, sum(amounts))
```
```output
mon [12, 3] 15
tue [5, 20] 25
```

`groupby` only puts **neighbours** together. So sort by the same key first.

### A realistic one: plan a tournament

```python "Who plays whom, and where?"
from itertools import batched, combinations, cycle

teams = ["Reds", "Blues", "Greens", "Golds"]
fields = cycle(["field 1", "field 2"])

matches = combinations(teams, 2)
for number, day in enumerate(batched(matches, 2), start=1):
    print(f"Day {number}")
    for home, away in day:
        print(f"  {home} - {away} on {next(fields)}")
```
```output
Day 1
  Reds - Blues on field 1
  Reds - Greens on field 2
Day 2
  Reds - Golds on field 1
  Blues - Greens on field 2
Day 3
  Blues - Golds on field 1
  Greens - Golds on field 2
```

Three tools together: `combinations` makes all pairs, `batched` cuts them into days, and `cycle` hands out the fields in turn. (A real tournament also makes sure that nobody plays twice on one day. This one doesn't.)

> **Try this:** use `product` to make all the cards of a card game: four suits, thirteen ranks.

## Common mistakes

### Looking inside a generator expression

```python wrong "It's not a list"
squares = (n * n for n in range(5))
print(squares[2])
```
```output
Traceback (most recent call last):
  File "main.py", line 2, in <module>
    print(squares[2])
          ~~~~~~~^^^
TypeError: 'generator' object is not subscriptable
```

It has no positions and no length. Use square brackets if you need those.

### `groupby` without sorting

```python wrong "Two groups for mon"
from itertools import groupby

days = ["mon", "tue", "mon"]
print([day for day, group in groupby(days)])
```
```output
['mon', 'tue', 'mon']
```

```python fixed "Sorted first"
from itertools import groupby

days = ["mon", "tue", "mon"]
print([(day, len(list(group))) for day, group in groupby(sorted(days))])
```
```output
[('mon', 2), ('tue', 1)]
```

If you only want to count, `Counter` is easier.

### More combinations than you can handle

`permutations` of 10 things gives 3,628,800 results, and of 15 things more than a million million. These tools are lazy, so making one is no problem. Putting it in a `list` is.

### The list changed in the meantime

```python wrong "It looks when you ask"
limit = 2
big = (n for n in [1, 2, 3, 4] if n > limit)
limit = 3
print(list(big))
```
```output
[4]
```

The condition is only checked while you go through it. By then, `limit` is 3. With square brackets, everything is done at once.

## Exercises

::: exercise any-all "Are they all valid?"
Write `all_valid(codes)`. It returns `True` if every code has exactly 4 characters and only digits. Use a generator expression.

```starter
def all_valid(codes):
    return True

print(all_valid(["1234", "0000"]), all_valid(["1234", "12a4"]))
```
hint: `all(... for code in codes)`
hint: `code.isdigit()` is true if there are only digits.
```solution
def all_valid(codes):
    return all(len(code) == 4 and code.isdigit() for code in codes)

print(all_valid(["1234", "0000"]), all_valid(["1234", "12a4"]))
```

```tests
# Good and bad codes
assert all_valid(["1234", "0000"]) is True
assert all_valid(["1234", "12a4"]) is False, "12a4 has a letter in it."
assert all_valid(["1234", "12345"]) is False, "12345 has five digits."
# It stops at the first bad one
def _codes():
    yield "abc"
    raise AssertionError("Your function goes on after the first bad code. Don't make a list first.")
assert all_valid(_codes()) is False
```
```wrong
def all_valid(codes):
    return all([len(code) == 4 and code.isdigit() for code in codes])
```
:::

::: exercise biggest-jump "The biggest jump"
Write `biggest_jump(numbers)`. It returns the largest difference between two neighbours, whether it goes up or down. For `[3, 10, 4]`, that's 7. For fewer than two numbers, return 0.

```starter
def biggest_jump(numbers):
    return max(numbers) - min(numbers)

print(biggest_jump([3, 10, 4]))
```
hint: `pairwise` gives the neighbours, and `abs` makes a difference positive.
hint: `max(..., default=0)` handles the empty case.
```solution
from itertools import pairwise

def biggest_jump(numbers):
    return max((abs(b - a) for a, b in pairwise(numbers)), default=0)

print(biggest_jump([3, 10, 4]))
```

```tests
# Up and down
assert biggest_jump([3, 10, 4]) == 7, f"I got {biggest_jump([3, 10, 4])}."
assert biggest_jump([9, 1, 3, 5]) == 8, f"For [9, 1, 3, 5] I got {biggest_jump([9, 1, 3, 5])}."
# Only neighbours count
assert biggest_jump([1, 2, 3, 4, 5]) == 1, f"For [1, 2, 3, 4, 5] I got {biggest_jump([1, 2, 3, 4, 5])}."
# Too few numbers
assert biggest_jump([5]) == 0 and biggest_jump([]) == 0
```
```wrong
from itertools import pairwise

def biggest_jump(numbers):
    return max((b - a for a, b in pairwise(numbers)), default=0)
```
:::

::: exercise outfits "Every outfit"
Write `outfits(shirts, trousers, forbidden)`. It returns a list with all pairs of a shirt and a pair of trousers, except the pairs in `forbidden`.

```starter
def outfits(shirts, trousers, forbidden):
    return []

print(outfits(["red", "blue"], ["black", "green"], [("red", "green")]))
```
hint: `product(shirts, trousers)` gives all the pairs, as tuples.
```solution
from itertools import product

def outfits(shirts, trousers, forbidden):
    return [pair for pair in product(shirts, trousers) if pair not in forbidden]

print(outfits(["red", "blue"], ["black", "green"], [("red", "green")]))
```

```tests
# Three of the four
_got = outfits(["red", "blue"], ["black", "green"], [("red", "green")])
assert _got == [("red", "black"), ("blue", "black"), ("blue", "green")], f"I got {_got}."
# Nothing is forbidden
assert len(outfits("ab", "xyz", [])) == 6
```
```wrong
def outfits(shirts, trousers, forbidden):
    return [pair for pair in zip(shirts, trousers) if pair not in forbidden]
```
:::

## Quiz

```quiz
? What does this print?
| g = (n * 2 for n in [1, 2, 3])
| print(sum(g), sum(g))
- `12 12` :: A generator can only be read once.
+ `12 0` :: The second time it's empty, and the sum of nothing is 0.
- An error :: `sum` of nothing is fine.

? Which one gives `[("a", "b"), ("b", "c")]`?
- `list(combinations("abc", 2))` :: That one also has `("a", "c")`.
+ `list(pairwise("abc"))` :: Only the neighbours.
- `list(batched("abc", 2))` :: That gives `("a", "b")` and `("c",)`.

? `groupby` gives two groups with the same key. What did you forget?
- `list(...)` around the groups :: That doesn't change which groups there are.
+ To sort by that key first :: It only puts neighbours together.
- To import `itertools` :: Then there would be an error.
```
