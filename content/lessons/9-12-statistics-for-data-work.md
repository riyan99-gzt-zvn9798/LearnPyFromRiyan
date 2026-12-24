---
id: 9.12
title: Statistics for data work
summary: How sure are you? Spread, samples, correlation, and what chance can do.
before: averages (lesson 7.4), NumPy (lesson 9.1) and charts (lesson 9.10)
related: 7.4, 9.7, 9.10, 9.13
source: GE009 | An Introduction to Statistical Learning with Applications in Python | Gareth James, Daniela Witten, Trevor Hastie, Robert Tibshirani and Jonathan Taylor | chapters 3 and 5, Linear Regression, and Resampling Methods | https://www.statlearning.com
source: GE093 | Python documentation | Python Software Foundation | library, statistics | https://docs.python.org/3/library/statistics.html
---

## What it is and when to use it

You asked 20 customers, and 65 percent like the new menu. Would it be 65 percent if you had asked everyone? Your new button gets 12 clicks out of 200, and the old one got 9. Is it better, or was it luck?

Statistics is the craft of not fooling yourself. You don't need many formulas. With a computer you can **simulate** what chance does, and see for yourself whether your result is special.

Four questions to ask about any number:

1. How are the values **spread**? An average alone hides a lot.
2. Is it everybody, or a **sample**? How was that sample chosen?
3. How **uncertain** is it? What would another sample give?
4. Do two things go together because one **causes** the other, or is there something else?

## The syntax

| Code | What it tells |
|---|---|
| `a.mean()`, `np.median(a)` | the middle |
| `a.std(ddof=1)` | the usual distance from the average |
| `np.percentile(a, [5, 95])` | 90 percent lies between these |
| `np.corrcoef(a, b)[0, 1]` | do they go together? From -1 to 1 |
| `rng.choice(a, size=50)` | a random sample |

`std` is the **standard deviation**. For many things in nature, about two thirds of the values lie within one standard deviation of the average, and 95 percent within two. With `ddof=1`, it's the right one for a sample. pandas does that by itself, and NumPy doesn't.

### The bootstrap: how uncertain is my number?

```syntax
rng = np.random.default_rng(1)
averages = [rng.choice(sample, size=len(sample)).mean() for _ in range(2000)]
low, high = np.percentile(averages, [2.5, 97.5])
---
rng.choice(sample, size=len(sample)) :: Draw as many as you have, from your own sample, and put each one back. Some come up twice, and others not at all.
for _ in range(2000) :: Do that 2000 times, and calculate the average each time.
np.percentile(averages, [2.5, 97.5]) :: 95 percent of those averages lie between these two. That's a good measure of your uncertainty: the **95% confidence interval**.
```

## See it happen

We throw a dice, and take the average of a few throws. We do that 2000 times. How often does each average occur?

```picture "Larger samples, less luck"
---
import numpy as np
rng = np.random.default_rng(2)
def shape(n):
    means = rng.integers(1, 7, (2000, n)).mean(axis=1)
    counts, _ = np.histogram(means, bins=np.linspace(0.75, 6.25, 12))
    pic = Picture()
    top = counts.max()
    for i, c in enumerate(counts):
        h = c / top * 110
        if c:
            pic.cell(i * 23, 110 - h, 19, h, "", "a")
        if i % 2 == 1 or i in (0, 10):
            pass
    for v in (1, 2, 3, 4, 5, 6):
        pic.text((v - 1) * 46 + 9.5, 130, v, "dim", middle=True)
    pic.text(0, 154, f"average of {n} throw" + ("s" if n > 1 else ""))
    pic.width, pic.height = 256, 160
    return pic
steps = [shape(1), shape(2), shape(10), shape(50)]
---
- One throw: every number is equally likely. An "average" of 6 is quite normal.
- Two throws: the middle comes up more often. For a 6, you need two sixes.
- Ten throws: averages below 2 or above 5 hardly ever happen.
- Fifty throws: it's nearly always close to 3.5. That's why a large sample can be trusted more than a small one.
```

## Examples

### The same average, another story

```python "Look at the spread"
import numpy as np

bus_a = np.array([9, 10, 10, 11, 10, 9, 11, 10])
bus_b = np.array([2, 25, 4, 3, 28, 2, 14, 2])

for name, minutes in [("A", bus_a), ("B", bus_b)]:
    print(f"bus {name}: average {minutes.mean():.0f}, spread {minutes.std(ddof=1):.1f}, "
          f"median {np.median(minutes):.0f}, longest {minutes.max()}")
```
```output
bus A: average 10, spread 0.8, median 10, longest 11
bus B: average 10, spread 11.0, median 4, longest 28
```

Both buses are ten minutes late on average. For bus A, you can plan for that. For bus B, you can't.

### How uncertain is a survey?

```python "The bootstrap"
import numpy as np

rng = np.random.default_rng(1)

def interval(sample, statistic=np.mean, rounds=4000):
    """Where 95 percent of the results lie, if you'd do it again."""
    results = [statistic(rng.choice(sample, size=len(sample))) for _ in range(rounds)]
    return np.percentile(results, [2.5, 97.5])

for size in [20, 200, 2000]:
    likes = np.array([1] * round(size * 0.65) + [0] * round(size * 0.35))
    low, high = interval(likes)
    print(f"{size:>5} people: {likes.mean():.0%} like it, probably between {low:.0%} and {high:.0%}")
```
```output
   20 people: 65% like it, probably between 45% and 85%
  200 people: 65% like it, probably between 58% and 72%
 2000 people: 65% like it, probably between 63% and 67%
```

With 20 people, "65 percent" means: somewhere between a bit less than half and most of them. You need **four times** as many people to make the uncertainty half as large.

### Is the new button better?

```python "Shuffle the labels"
import numpy as np

rng = np.random.default_rng(5)
old = np.array([1] * 9 + [0] * 191)       # 9 clicks from 200 visitors
new = np.array([1] * 12 + [0] * 188)      # 12 clicks

difference = new.mean() - old.mean()
together = np.concatenate([old, new])

chance = []
for _ in range(5000):
    rng.shuffle(together)
    chance.append(together[200:].mean() - together[:200].mean())
as_large = np.mean(np.array(chance) >= difference)

print(f"difference: {difference:.1%}")
print(f"by pure luck, it's at least that large in {as_large:.0%} of the cases")
```
```output
difference: 1.5%
by pure luck, it's at least that large in 33% of the cases
```

Suppose the two buttons are equally good. Then it doesn't matter which visitor saw which, and you may mix them all up. In about a third of those mixed-up worlds, the "new" one also wins by this much. So this proves nothing yet. This number is called the **p-value**. People often use 5 percent as the border, but that's a habit, not a law of nature.

### A realistic one: ice cream and accidents

```python "They go together, but why?"
import numpy as np

rng = np.random.default_rng(8)
heat = rng.uniform(5, 32, 2000)                             # the temperature on 2000 days
ice_cream = 10 * heat + rng.normal(0, 40, 2000)
drowning = 0.3 * heat + rng.normal(0, 1.5, 2000)

print("ice cream and drowning:", np.corrcoef(ice_cream, drowning)[0, 1].round(2))

for low, high in [(8, 11), (17, 20), (28, 31)]:
    days = (heat >= low) & (heat < high)
    print(f"on days from {low} to {high} degrees:", np.corrcoef(ice_cream[days], drowning[days])[0, 1].round(2))
```
```output
ice cream and drowning: 0.73
on days from 8 to 11 degrees: 0.05
on days from 17 to 20 degrees: 0.04
on days from 28 to 31 degrees: 0.05
```

Does ice cream cause drowning? No: on warm days, people buy more ice cream *and* swim more. Compare days with about the same temperature, and there's hardly any relation left. (The data is made up, but the effect is real.) A **correlation** shows that two things go together. It never shows why. To find that out, you need an experiment in which chance decides who gets what.

> **Try this:** make the three groups of days wider, for instance per 9 degrees. What happens to the correlations, and why?

## Common mistakes

### Who's missing from your sample?

A survey on your website only reaches people who visit your website. Reviews are written by people who are very happy or very angry. Ten thousand answers from the wrong people are worth less than two hundred from a random group. Always ask: who couldn't end up in this data?

### Looking until you find something

```python "Twenty useless pills"
import numpy as np

rng = np.random.default_rng(6)
found = 0
for pill in range(20):
    with_pill, without = rng.normal(0, 1, 50), rng.normal(0, 1, 50)   # no effect at all
    difference = abs(with_pill.mean() - without.mean())
    if difference > 0.4:                                               # happens in about 5% of the cases
        found += 1
        print(f"pill {pill} seems to work! difference {difference:.2f}")
print(found, "of 20 useless pills look useful")
```
```output
pill 10 seems to work! difference 0.44
1 of 20 useless pills look useful
```

If you test twenty things, one will look good by pure luck. Decide **beforehand** what you're going to test, and test what you find once more, with new data.

### Correlation only sees straight lines

`np.corrcoef` can be 0 while there's a clear pattern, such as a curve that goes up and down again. Draw the dots first.

### Too exact

"64.73 percent of our 15 customers" pretends to a precision that you don't have. Say "10 of the 15".

## Exercises

::: exercise outliers "Who's far away?"
Write `unusual(values, limit=2)`. It returns a list of the values that lie more than `limit` standard deviations from the average. Use `ddof=1`.

```starter
import numpy as np

def unusual(values, limit=2):
    return []

print(unusual([10, 11, 9, 10, 12, 8, 10, 40]))
```
hint: Make an array. `abs(array - average) > limit * std` is a mask.
```solution
import numpy as np

def unusual(values, limit=2):
    array = np.array(values)
    far = abs(array - array.mean()) > limit * array.std(ddof=1)
    return array[far].tolist()

print(unusual([10, 11, 9, 10, 12, 8, 10, 40]))
```

```tests
# One is far away
assert unusual([10, 11, 9, 10, 12, 8, 10, 40]) == [40], f"I got {unusual([10, 11, 9, 10, 12, 8, 10, 40])}."
# Below the average counts too
assert unusual([50, 52, 48, 51, 49, 50, 5]) == [5], f"For a value far below the rest I got {unusual([50, 52, 48, 51, 49, 50, 5])}."
# Another limit
assert unusual([1, 2, 3, 4, 5], limit=1) == [1, 5] and unusual([1, 2, 3, 4, 5]) == []
```
```wrong
import numpy as np

def unusual(values, limit=2):
    array = np.array(values)
    return array[array - array.mean() > limit * array.std(ddof=1)].tolist()
```
:::

::: exercise own-bootstrap "The uncertainty of a median"
Write `median_interval(sample, rng, rounds=2000)`. Use the bootstrap to find the interval in which 95 percent of the **medians** lie. Return a tuple `(low, high)`.

```starter
import numpy as np

def median_interval(sample, rng, rounds=2000):
    return min(sample), max(sample)

incomes = [21, 25, 26, 28, 30, 31, 33, 36, 40, 95]
print(median_interval(incomes, np.random.default_rng(1)))
```
hint: `rng.choice(sample, size=len(sample))` draws a new sample, with replacement.
hint: Collect the median of each, and use `np.percentile(medians, [2.5, 97.5])`.
```solution
import numpy as np

def median_interval(sample, rng, rounds=2000):
    medians = [np.median(rng.choice(sample, size=len(sample))) for _ in range(rounds)]
    low, high = np.percentile(medians, [2.5, 97.5])
    return low, high

incomes = [21, 25, 26, 28, 30, 31, 33, 36, 40, 95]
print(median_interval(incomes, np.random.default_rng(1)))
```

```tests
_s = [21, 25, 26, 28, 30, 31, 33, 36, 40, 95]
_low, _high = median_interval(_s, np.random.default_rng(1))
# A reasonable interval
assert 25 <= _low <= 28 and 33 <= _high <= 41, f"I got {(_low, _high)}. The median itself is 30.5."
# The one very high income doesn't matter much
assert _high < 60, "One extreme value should hardly change the interval of the median."
# More people, less uncertainty
_big = median_interval(_s * 30, np.random.default_rng(1), 500)
assert _big[1] - _big[0] < (_high - _low) / 2, f"With 300 people, the interval is {_big}. It should be much smaller than with 10."
# If everyone is the same, there's no uncertainty
assert median_interval([5] * 8, np.random.default_rng(1), 50) == (5, 5)
```
```wrong
import numpy as np

def median_interval(sample, rng, rounds=2000):
    means = [np.mean(rng.choice(sample, size=len(sample))) for _ in range(rounds)]
    low, high = np.percentile(means, [2.5, 97.5])
    return low, high
```
:::

::: exercise shuffle-test "Is it luck?"
Write `luck(a, b, rng, rounds=2000)`. Mix the two groups up many times, and return the part of the rounds (from 0 to 1) in which the difference between the averages is at least as large as the real one, **in either direction**.

```starter
import numpy as np

def luck(a, b, rng, rounds=2000):
    return 0.5

print(luck([5, 6, 7, 6], [9, 10, 9, 11], np.random.default_rng(1)))
```
hint: `real = abs(np.mean(a) - np.mean(b))`
hint: Put them together with `np.concatenate`, shuffle, and split them again at `len(a)`.
```solution
import numpy as np

def luck(a, b, rng, rounds=2000):
    real = abs(np.mean(a) - np.mean(b))
    together = np.concatenate([a, b]).astype(float)
    count = 0
    for _ in range(rounds):
        rng.shuffle(together)
        count += abs(together[:len(a)].mean() - together[len(a):].mean()) >= real - 1e-9
    return count / rounds

print(luck([5, 6, 7, 6], [9, 10, 9, 11], np.random.default_rng(1)))
```

```tests
# A clear difference
_p = luck([5, 6, 7, 6], [9, 10, 9, 11], np.random.default_rng(1))
assert 0.005 < _p < 0.07, f"For two clearly different groups I got {_p}. It should be about 0.03."
# No difference
assert luck([1, 2, 3], [1, 2, 3], np.random.default_rng(1), 200) == 1, "If the averages are equal, every mix is at least as different."
# Both directions
_q = luck([9, 10, 9, 11], [5, 6, 7, 6], np.random.default_rng(1))
assert abs(_p - _q) < 0.03, f"The other way around I got {_q} instead of {_p}. Use abs."
# Groups of different sizes
_r = luck([1, 2], [1, 2, 1, 2, 1, 2], np.random.default_rng(1), 500)
assert _r > 0.9, f"For [1, 2] and [1, 2, 1, 2, 1, 2] I got {_r}."
```
```wrong
import numpy as np

def luck(a, b, rng, rounds=2000):
    real = np.mean(b) - np.mean(a)
    together = np.concatenate([a, b]).astype(float)
    count = 0
    for _ in range(rounds):
        rng.shuffle(together)
        count += together[len(a):].mean() - together[:len(a)].mean() >= real - 1e-9
    return count / rounds
```
:::

## Quiz

```quiz
? You asked 100 people, and want to halve the uncertainty. How many do you need?
- 200 :: That makes it only 1.4 times as small.
+ 400 :: Four times as many people, half the uncertainty.
- 150 :: That hardly helps.

? Children with bigger feet read better. What's going on?
- Big feet make you smart :: Think of what else changes with age.
+ Older children have bigger feet, and read better :: Age is behind both.
- It's a mistake in the data :: The relation is real. The explanation isn't what it seems.

? A p-value of 0.4 means ...
- There's a 40 percent chance that the new one is better :: It says nothing directly about that.
+ Pure luck would give a difference like this in 40 percent of the cases :: So it isn't special.
- The new one is 40 percent better :: It isn't about how large the difference is.
```
