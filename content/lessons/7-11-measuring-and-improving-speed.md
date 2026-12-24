---
id: 7.11
title: Measuring and improving speed
summary: Find out where the time goes before you change anything.
before: functions, collections (module 3) and decorators (lesson 6.5)
related: 6.6, 6.11, 6.12, 8.1, 9.1, how-to/measure-how-long-something-takes
source: GE013 | Beyond the Basic Stuff with Python | Al Sweigart | chapter 13, Measuring Performance and Big O Algorithm Analysis | https://inventwithpython.com/beyond/chapter13.html
source: GE042 | The Hitchhiker's Guide to Python | Kenneth Reitz and others | Speed | https://docs.python-guide.org/scenarios/speed/
source: GE093 | Python documentation | Python Software Foundation | library, timeit and cProfile | https://docs.python.org/3/library/profile.html
---

## What it is and when to use it

Your program is slow. Where does the time go? Most people guess, and most people guess wrong. They spend a day making something twice as fast that took one percent of the time.

So the rule is: **first make it work, then measure, and only then make it fast, if it's still needed.**

- `time.perf_counter()` tells how long one part takes.
- `timeit` compares two small pieces of code fairly.
- A **profiler**, `cProfile`, tells for a whole program how much time each function took.

And ask yourself what "fast enough" is. A script that runs once a week may take a minute. A button on a website may not.

## The syntax

### Compare two small pieces

```syntax
import timeit

seconds = timeit.timeit("sum(numbers)", globals=globals(), number=1000)
---
"sum(numbers)" :: The code, as a text.
globals=globals() :: Lets it use the names of your program.
number=1000 :: How many times it runs. You get the seconds for all of them together.
```

### Profile a program

```syntax
import cProfile, pstats

with cProfile.Profile() as profile:
    main()
pstats.Stats(profile).sort_stats("cumulative").print_stats(10)
---
cProfile.Profile() :: Records every call in the block.
sort_stats("cumulative") :: The slowest first, counting everything that a function called.
print_stats(10) :: Shows the top ten.
```

Or without changing your program, in the terminal: `python -m cProfile -s cumulative program.py`.

In the table, `ncalls` is how often a function was called, `tottime` the time in the function itself, and `cumtime` including the functions it called.

## Examples

Times are different on every computer and every time you run something. So these programs show how things compare, and not the seconds themselves.

### A fair comparison

```python "Three ways to build a long text"
import timeit

words = ["tea"] * 5000

def with_plus():
    text = ""
    for word in words:
        text = text + word + " "
    return text

def with_join():
    return " ".join(words) + " "

assert with_plus() == with_join()                       # first: do they give the same?
slow = min(timeit.repeat(with_plus, number=20, repeat=3))
fast = min(timeit.repeat(with_join, number=20, repeat=3))
print("join is at least 3 times as fast:", slow > 3 * fast)
```
```output
join is at least 3 times as fast: True
```

`repeat` measures three times, and `min` takes the best. The slower ones were only disturbed by something else on your computer.

### Which function is it?

```python "Ask the profiler"
import cProfile
import pstats

def load():
    return [n * 7 % 1000 for n in range(3000)]

def find_doubles(numbers):
    doubles = []
    for i, number in enumerate(numbers):
        if number in numbers[:i] and number not in doubles:
            doubles.append(number)
    return doubles

def report(doubles):
    return f"{len(doubles)} doubles"

def main():
    print(report(find_doubles(load())))

with cProfile.Profile() as profile:
    main()

stats = pstats.Stats(profile)
times = {name: values[3] for (_, _, name), values in stats.stats.items()}
total = times["main"]
for name in ["load", "find_doubles", "report"]:
    share = times[name] / total
    print(f"{name:13} {'nearly everything' if share > 0.9 else 'next to nothing'}")
```
```output
1000 doubles
load          next to nothing
find_doubles  nearly everything
report        next to nothing
```

Now you know: making `load` faster would be a waste of time. All the work is in `find_doubles`.

### Repair the right thing

```python "A better idea beats a faster computer"
import time

def find_doubles_slow(numbers):
    doubles = []
    for i, number in enumerate(numbers):
        if number in numbers[:i] and number not in doubles:
            doubles.append(number)
    return doubles

def find_doubles(numbers):
    seen, doubles = set(), {}
    for number in numbers:
        if number in seen:
            doubles[number] = True
        seen.add(number)
    return list(doubles)

numbers = [n * 7 % 1000 for n in range(3000)]
assert find_doubles(numbers) == find_doubles_slow(numbers)

def seconds(function):
    start = time.perf_counter()
    function(numbers)
    return time.perf_counter() - start

print("At least 20 times as fast:", seconds(find_doubles_slow) > 20 * seconds(find_doubles))
```
```output
At least 20 times as fast: True
```

The slow version looks through the whole list for every number. A set answers "have I seen this?" at once. Module 8 is about such ideas. The `assert` matters: fast and wrong is no good to anyone.

### A realistic one: a report that takes too long

```python "Three improvements in a row"
import time
from functools import cache

RATES = {"USD": 0.92, "GBP": 1.17, "EUR": 1.0}

def fetch_rate(currency):
    time.sleep(0.002)                  # a slow service
    return RATES[currency]

orders = [("USD", 10), ("GBP", 20), ("USD", 5), ("EUR", 8)] * 25

def version1():
    return sum(amount * fetch_rate(currency) for currency, amount in orders)

@cache
def cached_rate(currency):
    return fetch_rate(currency)

def version2():
    return sum(amount * cached_rate(currency) for currency, amount in orders)

def version3():
    totals = {}
    for currency, amount in orders:
        totals[currency] = totals.get(currency, 0) + amount
    return sum(amount * fetch_rate(currency) for currency, amount in totals.items())

def measure(function):
    start = time.perf_counter()
    result = round(function(), 2)
    return result, time.perf_counter() - start

base = measure(version1)
for function in [version2, version3]:
    result, seconds = measure(function)
    print(function.__name__, "same result:", result == base[0], "- over 10 times as fast:", base[1] > 10 * seconds)
```
```output
version2 same result: True - over 10 times as fast: True
version3 same result: True - over 10 times as fast: True
```

The calculation was never the problem. The program asked the same slow question a hundred times, and it only needed three answers.

> **Try this:** run the profiler on `version1`. Which function has the largest `tottime`?

## What usually helps

In this order:

1. **Do less.** Don't ask twice, don't sort in a loop, stop when you've found it, read only the columns you need.
2. **Use the right container.** `in` on a set or dictionary instead of a list. A `deque` for a queue.
3. **Let built-in functions do the work.** `sum`, `max`, `sorted`, `"".join` and `Counter` are written in C.
4. **Use NumPy or pandas** for large amounts of numbers (module 9).
5. **Do things at the same time**, if you're waiting or have cores to spare ([[6.12|lesson 6.12]]).

## Common mistakes

### Guessing

```python wrong "It must be the printing"
def total(numbers):
    result = 0
    for number in numbers:
        result += number
    return result

print("I'll rewrite this loop, it looks slow:", total(range(10)))
```
```output
I'll rewrite this loop, it looks slow: 45
```

Perhaps it looks slow, but it's only called once, with ten numbers. Measure first.

### Measuring too small

One run of something that takes a millionth of a second says nothing. Use `timeit`. And measure with the amount of data that you'll really have: for ten items, everything is fast.

### Unreadable for one percent

A trick that nobody understands costs you more time than it ever saves. If you do need one, write a comment that says why, and what you measured.

### Forgetting to check the result

Keep the slow version for a while, and compare the two in a test.

## Exercises

These exercises count the work instead of the time, because that's the same on every computer.

::: exercise stop-early "Stop when you know"
`has_negative(numbers)` goes through everything, even if the first number is negative already. Make it stop as soon as it knows the answer. It must also work with a generator.

```starter
def has_negative(numbers):
    negative = [number for number in numbers if number < 0]
    return len(negative) > 0

print(has_negative([3, -1, 4]))
```
hint: `return True` in the loop stops right there. Or use `any(...)` with a generator expression.
```solution
def has_negative(numbers):
    return any(number < 0 for number in numbers)

print(has_negative([3, -1, 4]))
```

```tests
# The right answer
assert has_negative([3, -1, 4]) is True and has_negative([3, 0]) is False and has_negative([]) is False
# It stops at once
_seen = []
def _numbers():
    for n in [5, -2, 7, 8, 9]:
        _seen.append(n)
        yield n
has_negative(_numbers())
assert _seen == [5, -2], f"It looked at {_seen}, but after -2 the answer was known."
```
```wrong
def has_negative(numbers):
    return min(numbers, default=0) < 0
```
:::

::: exercise common-items "Without looking at everything"
`common(a, b)` returns the items of `a` that are also in `b`, in the order of `a`. For two lists of 1000 items, it now makes up to a million comparisons. Make it need only a few thousand.

```starter
def common(a, b):
    return [item for item in a if item in b]

print(common([1, 2, 3], [3, 1]))
```
hint: `in` is slow for a list, and quick for a set.
hint: Make the set **once**, before the loop.
```solution
def common(a, b):
    known = set(b)
    return [item for item in a if item in known]

print(common([1, 2, 3], [3, 1]))
```

```tests
class _Item:
    count = 0
    def __init__(self, n): self.n = n
    def __eq__(self, other):
        _Item.count += 1
        return self.n == other.n
    def __hash__(self): return hash(self.n)
# The same answer as before
assert common([1, 2, 3, 1], [3, 1]) == [1, 3, 1], f"I got {common([1, 2, 3, 1], [3, 1])}."
# With far fewer comparisons
_a, _b = [_Item(n) for n in range(300)], [_Item(n) for n in range(150, 450)]
_got = common(_a, _b)
assert [i.n for i in _got] == list(range(150, 300))
assert _Item.count < 3000, f"For two lists of 300 it still makes {_Item.count} comparisons."
```
```wrong
def common(a, b):
    b = sorted(set(b))
    return [item for item in a if item in b]
```
:::

::: exercise one-pass "Once is enough"
`stats(numbers)` goes through the list three times: for the lowest, the highest and the sum. That's impossible with a generator, which can be read only once. Rewrite it with one loop, so that it works for both. Return `(lowest, highest, average)`.

```starter
def stats(numbers):
    return min(numbers), max(numbers), sum(numbers) / len(numbers)

print(stats([4, 8, 3]))
```
hint: Keep four variables: the lowest, the highest, the total and the count.
hint: Start with `lowest = highest = None`, or use `float("inf")`.
```solution
def stats(numbers):
    lowest, highest = float("inf"), float("-inf")
    total = count = 0
    for number in numbers:
        lowest = min(lowest, number)
        highest = max(highest, number)
        total += number
        count += 1
    return lowest, highest, total / count

print(stats([4, 8, 3]))
```

```tests
# A list
assert stats([4, 8, 3]) == (3, 8, 5), f"I got {stats([4, 8, 3])}."
assert stats([-2, -6]) == (-6, -2, -4), f"For [-2, -6] I got {stats([-2, -6])}."
# A generator
def _stream():
    yield from [5, 1, 9]
try:
    _got = stats(_stream())
except (TypeError, ValueError) as _problem:
    raise AssertionError(f"With a generator it stops: {_problem}.") from None
assert _got == (1, 9, 5), f"With a generator I got {_got}."
# Without making a list of it
import inspect as _i
assert "list(" not in _source and "sorted(" not in _source and "tuple(" not in _source, "Don't put everything in a list first. That fills the memory with a large stream."
```
```wrong
def stats(numbers):
    lowest = highest = total = count = 0
    for number in numbers:
        lowest = min(lowest, number)
        highest = max(highest, number)
        total += number
        count += 1
    return lowest, highest, total / count
```
:::

## Quiz

```quiz
? Your program takes 60 seconds. `load` takes 55 of them, and `calculate` 5. You make `calculate` ten times as fast. How long does it take now?
- 6 seconds :: Only the 5 seconds got shorter.
+ About 55.5 seconds :: That's why you measure first. Look at `load`.
- 30 seconds :: You'd have to work on `load` for that.

? In a profile, a function has a small `tottime` and a large `cumtime`. What does that mean?
- The function itself is slow :: Then `tottime` would be large.
+ It calls something that's slow :: Look at the functions it calls.
- It's called very often :: That's `ncalls`.

? Why do you use `timeit` for something that takes a microsecond?
- It makes the code faster :: It only measures.
+ It runs it thousands of times, so that you can measure it at all :: One run is lost in the noise.
- It shows which line is slow :: A profiler tells you which *function* is slow.
```
