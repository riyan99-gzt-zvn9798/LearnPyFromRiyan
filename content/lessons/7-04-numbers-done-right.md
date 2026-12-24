---
id: 7.4
title: Numbers done right
summary: Exact amounts of money, fractions, averages, and chance.
before: numbers (lesson 1.5) and importing modules (lesson 1.10)
related: 1.5, 7.9, 9.12, how-to/round-a-number, how-to/make-a-random-choice
source: GE093 | Python documentation | Python Software Foundation | library, decimal, fractions, statistics, random and secrets | https://docs.python.org/3/library/numeric.html
source: GE111 | Python 3 Module of the Week | Doug Hellmann | decimal, Fixed and Floating Point Math | https://pymotw.com/3/decimal/index.html
source: GE011 | Automate the Boring Stuff with Python | Al Sweigart | chapter 3, Loops (random numbers) | https://automatetheboringstuff.com/3e/chapter3.html
---

## What it is and when to use it

`0.1 + 0.2` gives `0.30000000000000004`. A `float` is stored in binary, with a limited number of digits, so many decimal numbers aren't exact. For measurements, that's fine. For money, or for anything where a cent matters, it isn't.

Python has a better tool for each kind of number:

| Module | For |
|---|---|
| `decimal` | exact decimal numbers: money |
| `fractions` | exact fractions: 1/3 |
| `statistics` | average, median and spread |
| `random` | chance in games, tests and simulations |
| `secrets` | chance that nobody may guess: passwords |

## The syntax

### Decimal

```syntax
from decimal import ROUND_HALF_UP, Decimal

price = Decimal("19.99")
total = (price * 3).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
---
Decimal("19.99") :: Make it from a **text**. From a float, the mistake is in there already.
.quantize(Decimal("0.01") :: Round to two decimals.
rounding=ROUND_HALF_UP :: Halves go up, as people expect. Without this, they go to the nearest even number.
```

```values "Fractions and statistics"
from fractions import Fraction
import statistics
marks = [6, 7, 7, 9, 10, 3]
---
Fraction(1, 3) + Fraction(1, 6) :: Fraction(1, 2) :: exact, and simplified
Fraction("0.125") :: Fraction(1, 8) :: from a decimal number
float(Fraction(1, 8)) :: 0.125 :: and back
statistics.mean(marks) :: 7 :: the average
statistics.median(marks) :: 7.0 :: the middle one
statistics.mode(marks) :: 7 :: the most common one
round(statistics.stdev(marks), 2) :: 2.45 :: how far they're spread
```

### Chance

| Code | Gives |
|---|---|
| `random.randint(1, 6)` | a whole number, 1 and 6 included |
| `random.random()` | a float from 0 up to 1 |
| `random.uniform(1.5, 2)` | a float between these |
| `random.choice(items)` | one item |
| `random.choices(items, weights=[3, 1], k=5)` | five items, with replacement |
| `random.sample(items, 3)` | three different ones |
| `random.shuffle(items)` | nothing: it mixes the list itself |
| `random.seed(42)` | from here on, the same "chance" each time |
| `secrets.token_hex(16)` | a text that nobody can guess |
| `secrets.choice(items)` | one item, safe for passwords |

## Examples

### A receipt that adds up

```python "Money"
from decimal import ROUND_HALF_UP, Decimal

CENT = Decimal("0.01")

def money(amount):
    return amount.quantize(CENT, rounding=ROUND_HALF_UP)

print(0.1 + 0.1 + 0.1 == 0.3)
print(Decimal("0.1") * 3 == Decimal("0.3"))

net = Decimal("19.95") * 3
tax = money(net * Decimal("0.21"))
print(net, tax, net + tax)
```
```output
False
True
59.85 12.57 72.42
```

Another good way is to count in whole cents, with `int`. Then there's nothing to round, except when you divide.

### Exact fractions

```python "Half a recipe"
from fractions import Fraction

recipe = {"flour": Fraction(3, 4), "sugar": Fraction(1, 3), "milk": Fraction(5, 4)}

for name, cups in recipe.items():
    half = cups / 2
    print(f"{name}: {half} cup, about {float(half):.2f}")
print(sum(recipe.values()), "cups in all")
```
```output
flour: 3/8 cup, about 0.38
sugar: 1/6 cup, about 0.17
milk: 5/8 cup, about 0.62
7/3 cups in all
```

### Average or median?

```python "One rich neighbour"
import statistics

incomes = [28, 31, 30, 27, 33, 900]
print("average:", round(statistics.mean(incomes)))
print("median:", statistics.median(incomes))
print("without the last one:", statistics.mean(incomes[:-1]))
```
```output
average: 175
median: 30.5
without the last one: 29.8
```

One extreme number pulls the average far up. The median, the middle one, hardly moves. If the two are far apart, look at the numbers before you report anything.

### A realistic one: simulate a game

```python "What are your chances?"
import random

def play(source):
    """Roll two dice. You win with 7 or 11."""
    return source.randint(1, 6) + source.randint(1, 6) in (7, 11)

source = random.Random(2026)
for games in [10, 1000, 100_000]:
    wins = sum(play(source) for _ in range(games))
    print(f"{games:6} games: {wins / games:.3f}")
print(f"calculated:   {8 / 36:.3f}")
```
```output
    10 games: 0.300
  1000 games: 0.246
100000 games: 0.222
calculated:   0.222
```

With more games, the result gets closer to the calculated chance. `random.Random(2026)` is a source of its own with a fixed start. So your test gives the same numbers every time, and other parts of the program don't influence it.

> **Try this:** how large is the chance that two people in a group of 23 have the same birthday? Simulate it.

## Common mistakes

### A Decimal from a float

```python wrong "Too late"
from decimal import Decimal

print(Decimal(0.1))
```
```output
0.1000000000000000055511151231257827021181583404541015625
```

`0.1` was already a float, with its small mistake. Now you see it in full. Write `Decimal("0.1")`.

### `round` and halves

```python wrong "Where's the 3?"
print(round(2.5), round(3.5), round(2.675, 2))
```
```output
2 4 2.67
```

`round` sends a half to the nearest **even** number: 2.5 becomes 2, and 3.5 becomes 4. Over many numbers, that's fairer. And 2.675 can't be stored exactly, it's a little less. If the tax office wants halves to go up, use `Decimal` with `ROUND_HALF_UP`.

### `random` for a password

```python wrong "Can be guessed"
import random

random.seed(7)
print("".join(random.choice("abcdef123456") for _ in range(10)))
```
```output
fc15ab3bf4
```

`random` follows a fixed calculation. Someone who knows enough of its numbers can work out the next ones. For passwords, tokens and lotteries, use `secrets`:

```python fixed "Nobody can predict this one"
import secrets
import string

letters = string.ascii_letters + string.digits
password = "".join(secrets.choice(letters) for _ in range(16))
print(len(password), password.isalnum())
```
```output
16 True
```

### Comparing floats with `==`

Use `math.isclose(a, b)` for floats. It allows for the tiny differences.

## Exercises

::: exercise split-bill "Split it to the cent"
Write `split(total, people)`. `total` is a text such as `"100.00"`. Return a list of `Decimal` amounts, one for each person, with two decimals. Together they must be exactly the total. If it can't be divided equally, the first ones pay a cent more. `split("10.00", 3)` gives 3.34, 3.33 and 3.33.

```starter
from decimal import Decimal

def split(total, people):
    return [Decimal(total) / people] * people

print(split("10.00", 3))
```
hint: Count in cents: `cents = int(Decimal(total) * 100)`.
hint: `divmod(cents, people)` gives what everyone pays, and how many cents are left.
```solution
from decimal import Decimal

def split(total, people):
    cents = int(Decimal(total) * 100)
    each, left = divmod(cents, people)
    return [Decimal(each + (1 if i < left else 0)) / 100 for i in range(people)]

print(split("10.00", 3))
```

```tests
# 10 euros for 3
_got = split("10.00", 3)
assert _got == [Decimal("3.34"), Decimal("3.33"), Decimal("3.33")], f"I got {_got}."
# It always adds up
for _t, _p in [("0.05", 3), ("99.99", 7), ("20", 4)]:
    assert sum(split(_t, _p)) == Decimal(_t) and len(split(_t, _p)) == _p, f"split({_t!r}, {_p}) gives {split(_t, _p)}."
# They're Decimals
assert all(isinstance(_a, Decimal) for _a in _got)
```
```wrong
from decimal import Decimal

def split(total, people):
    each = (Decimal(total) / people).quantize(Decimal("0.01"))
    return [each] * people
```
:::

::: exercise trimmed-mean "Without the extremes"
In some sports, the highest and the lowest score of the jury don't count. Write `fair_score(scores)`, which gives the average of the others, rounded to 2 decimals. With fewer than 3 scores, raise a `ValueError`.

```starter
import statistics

def fair_score(scores):
    return statistics.mean(scores)

print(fair_score([7, 8, 8, 9, 2]))
```
hint: Sort the scores, and take away the first and the last: `sorted(scores)[1:-1]`.
```solution
import statistics

def fair_score(scores):
    if len(scores) < 3:
        raise ValueError("at least 3 scores are needed")
    return round(statistics.mean(sorted(scores)[1:-1]), 2)

print(fair_score([7, 8, 8, 9, 2]))
```

```tests
# Without the 2 and the 9
assert fair_score([7, 8, 8, 9, 2]) == 7.67, f"I got {fair_score([7, 8, 8, 9, 2])}."
# Only one of the highest is taken away
assert fair_score([9, 9, 9, 1]) == 9, f"For [9, 9, 9, 1] I got {fair_score([9, 9, 9, 1])}."
# Too few scores
try:
    fair_score([5, 6])
except ValueError:
    pass
else:
    assert False, "With two scores, there should be a ValueError."
# The list itself doesn't change
_l = [3, 1, 2]
fair_score(_l)
assert _l == [3, 1, 2], "Your function sorts the list of the caller. Use sorted()."
```
```wrong
import statistics

def fair_score(scores):
    if len(scores) < 3:
        raise ValueError("too few")
    rest = [s for s in scores if s not in (min(scores), max(scores))]
    return round(statistics.mean(rest), 2)
```
:::

::: exercise loaded-dice "Is the dice fair?"
Write `roll_counts(rolls, source)`. It rolls a dice that many times with `source.randint(1, 6)`, and returns a dictionary with the numbers 1 to 6 and how often each came up. A number that never came up must be in there with 0.

```starter
import random

def roll_counts(rolls, source):
    return {}

print(roll_counts(12, random.Random(1)))
```
hint: Start with `{n: 0 for n in range(1, 7)}`.
```solution
import random

def roll_counts(rolls, source):
    counts = {number: 0 for number in range(1, 7)}
    for _ in range(rolls):
        counts[source.randint(1, 6)] += 1
    return counts

print(roll_counts(12, random.Random(1)))
```

```tests
# All six numbers, also with few rolls
_got = roll_counts(2, random.Random(1))
assert sorted(_got) == [1, 2, 3, 4, 5, 6], f"The keys are {sorted(_got)}."
assert sum(_got.values()) == 2
# The same source gives the same counts
assert roll_counts(50, random.Random(5)) == roll_counts(50, random.Random(5)), "Use the source that you're given, and not random itself."
# With many rolls, each comes up about as often
assert all(900 < _n < 1100 for _n in roll_counts(6000, random.Random(3)).values()), "With 6000 rolls, each number should come up about 1000 times."
```
```wrong
import random
from collections import Counter

def roll_counts(rolls, source):
    return dict(Counter(source.randint(1, 6) for _ in range(rolls)))
```
:::

## Quiz

```quiz
? What does this print?
| from decimal import Decimal
| print(Decimal("1.10") + Decimal("2.2"))
- `3.3000000000000003` :: That's what floats give.
+ `3.30` :: Exact, and it keeps the zero.
- `3.3` :: A `Decimal` remembers how many decimals there were.

? The salaries in a firm are 30, 32, 31 and 500. What tells you best what someone usually earns there?
- The average :: That's about 148, and nobody earns that.
+ The median :: The middle: 31.5.
- The highest number :: That's one person.

? You make a link to reset a password. What do you use?
- `random.randint(1, 10**9)` :: Predictable, and too short.
+ `secrets.token_urlsafe()` :: Made for this.
- The time in seconds :: Everyone knows what time it is.
```
