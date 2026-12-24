---
id: 6.12
title: Doing several things at once: choosing a tool
summary: Is your program waiting or calculating? That decides between async, threads and processes.
before: functions, and measuring time as in lesson 6.5
related: 6.13, 6.14, 7.6, 7.11, 9.1
source: FA002 | FastAPI documentation | Sebastián Ramírez | Concurrency and async / await | https://fastapi.tiangolo.com/async/
source: GE093 | Python documentation | Python Software Foundation | Python support for free threading | https://docs.python.org/3/howto/free-threading-python.html
source: GE093 | Python documentation | Python Software Foundation | library, concurrent.futures | https://docs.python.org/3/library/concurrent.futures.html
---

## What it is and when to use it

Normally, a program does one thing after the other. Sometimes that's a waste. If you fetch a hundred web pages, nearly all the time goes into *waiting* for an answer. And if you resize a hundred photos, one processor core works hard while the other seven do nothing.

These are two different problems, and they need different tools. So the first question is always:

**Is my program slow because it's waiting, or because it's calculating?**

Think of a kitchen. While the soup simmers, you don't stand there watching it. You cut the salad. One cook can keep four pans going, because pans mostly need time, not hands. That's the answer to waiting. But if there are a hundred carrots to be peeled, it doesn't help to switch between carrots. You need more cooks.

## The syntax

### Three tools

| Tool | Good for | How many |
|---|---|---|
| async | waiting | thousands |
| threads | waiting | tens |
| processes | calculating | one per core |

- **async** ([[6.14|lesson 6.14]]): one cook, many pans. Your code says where it waits, with `await`. You need libraries that can work with it. The module is `asyncio`.
- **threads** ([[6.13|lesson 6.13]]): several cooks in one kitchen. This works with ordinary code. They can all reach the same data, which is easy, and dangerous. The module is `concurrent.futures`.
- **processes** ([[6.13|lesson 6.13]]): several kitchens. Each one is a complete Python with its own memory, on its own processor core. Data has to be copied from one to the other. The module is `concurrent.futures` again.

### The GIL

Why don't threads help with calculating? Ordinary Python has a lock, the **GIL** (global interpreter lock): only one thread at a time can run Python steps. There's one knife in the kitchen. While a thread waits for a file or the network, it puts the knife down, and another can go on. That's why threads do help with waiting.

There's also a **free-threaded** version of Python, without this lock. It has been officially supported since 3.14, as a separate choice when you install. In that one, threads do use all the cores. It's still new: some packages don't work with it yet, and a single thread is a bit slower.

### First, though

Often you don't need any of this. A better method, a cache ([[6.6|lesson 6.6]]) or NumPy ([[9.1|lesson 9.1]]) can make a slow program a hundred times faster, without the headaches of doing things at the same time.

## See it happen

```picture "Three downloads, and three calculations"
---
W = [("wait", "waiting")]
def one(until):
    return lanes({"one by one": [(0, 1, "a", "ask"), (1, 4, "wait", "waiting"), (4, 5, "b", "ask"), (5, 8, "wait", "waiting"), (8, 9, "c", "ask"), (9, 12, "wait", "waiting")]}, until, unit=18, title="waiting, one by one")
def together(until):
    return lanes({"page 1": [(0, 1, "a", ""), (1, 4, "wait", "wait")], "page 2": [(1, 2, "b", ""), (2, 5, "wait", "wait")], "page 3": [(2, 3, "c", ""), (3, 6, "wait", "wait")]}, until, unit=18, title="waiting, at the same time")
def threads():
    return lanes({"sum 1": [(0, 1, "a", ""), (3, 4, "a", ""), (6, 7, "a", ""), (9, 10, "a", "")], "sum 2": [(1, 2, "b", ""), (4, 5, "b", ""), (7, 8, "b", ""), (10, 11, "b", "")], "sum 3": [(2, 3, "c", ""), (5, 6, "c", ""), (8, 9, "c", ""), (11, 12, "c", "")]}, unit=18, title="calculating, with threads")
def processes():
    return lanes({"core 1": [(0, 4, "a", "sum 1")], "core 2": [(0, 4, "b", "sum 2")], "core 3": [(0, 4, "c", "sum 3")], " ": [(0, 12, "dim", "")]}, unit=18, title="calculating, with processes")
steps = [one(None), together(None), threads(), processes()]
---
- Three web pages, one after the other. The dashed parts are waiting. It takes 12 seconds, and there's work in only 3 of them.
- Ask for all three right away, and wait for them together: 6 seconds. That's what async and threads do.
- Now three calculations, with threads. There's nothing to wait for, so they take turns. It still takes 12 seconds.
- With processes, every calculation has its own core: 4 seconds.
```

## Examples

These programs use threads and processes, and a browser can't start those. So run them on your own computer.

### Waiting

```local waiting.py "Four times one second"
import time
from concurrent.futures import ThreadPoolExecutor


def fetch(page):
    time.sleep(1)                      # pretend that a website needs a second
    return f"page {page}"


def timed(name, work):
    start = time.perf_counter()
    work()
    print(f"{name}: {time.perf_counter() - start:.0f} s")


def one_by_one():
    return [fetch(page) for page in range(4)]


def with_threads():
    with ThreadPoolExecutor(max_workers=4) as pool:
        return list(pool.map(fetch, range(4)))


if __name__ == "__main__":
    timed("one by one", one_by_one)
    timed("four threads", with_threads)
```
```output
one by one: 4 s
four threads: 1 s
```

### Calculating

```local calculating.py "The same, but with real work"
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor


def work(limit):
    return sum(number * number for number in range(limit))


def seconds(pool_class):
    start = time.perf_counter()
    if pool_class is None:
        results = [work(limit) for limit in JOBS]
    else:
        with pool_class(max_workers=4) as pool:
            results = list(pool.map(work, JOBS))
    assert len(results) == 4
    return time.perf_counter() - start


JOBS = [8_000_000] * 4

if __name__ == "__main__":
    alone = seconds(None)
    for name, pool_class in [("threads", ThreadPoolExecutor), ("processes", ProcessPoolExecutor)]:
        faster = alone / seconds(pool_class)
        print(f"{name}: {'faster' if faster > 1.25 else 'no real gain'}")
```
```output
threads: no real gain
processes: faster
```

With threads, the work is divided, but they take turns. With processes, it runs on several cores. In a free-threaded Python, threads would be faster too.

### What do you have?

```local cores.py "Look at your own Python"
import os
import sys

print("More than one core:", os.cpu_count() > 1)
print("Lock (GIL) on:", sys._is_gil_enabled())
```
```output
More than one core: True
Lock (GIL) on: True
```

If the last line says `False`, you have the free-threaded version.

### A realistic one: does it pay off?

```python "Estimate it first"
def estimate(jobs, wait, compute, overhead=0.0, workers=4):
    """Seconds needed, for jobs that each wait and compute for some seconds."""
    alone = jobs * (wait + compute)
    threads = max(jobs * compute, jobs * (wait + compute) / workers)
    processes = jobs * (wait + compute + overhead) / workers
    return alone, threads, processes

cases = {
    "200 web pages": (200, 0.5, 0.01),
    "200 photos": (200, 0.0, 0.4),
    "200 tiny sums": (200, 0.0, 0.0001),
}
for name, (jobs, wait, compute) in cases.items():
    alone, threads, processes = estimate(jobs, wait, compute, overhead=0.002)
    print(f"{name:14} alone {alone:6.2f} s   threads {threads:6.2f} s   processes {processes:6.2f} s")
```
```output
200 web pages  alone 102.00 s   threads  25.50 s   processes  25.60 s
200 photos     alone  80.00 s   threads  80.00 s   processes  20.10 s
200 tiny sums  alone   0.02 s   threads   0.02 s   processes   0.10 s
```

It's only a rough sum, but it shows three things. For waiting, threads and processes do equally well, and threads are lighter. For real work, only processes help. And for tiny jobs, dividing them costs more than the work itself. Make packets of those.

> **Try this:** what happens with 32 workers instead of 4?

## Common mistakes

### Starting too soon

A program that does several things at once is harder to write, to test and to repair. First measure where the time goes. If one function takes 90 percent, look at that one.

### Threads for calculating

It's the most common disappointment: eight threads, and not a second faster. Look at the processor use while your program runs. Is one core at 100 percent? Then it's calculating, and threads won't help.

### Too many at once

Asking a website for a thousand pages at the same moment isn't polite, and it may lock you out. Set a limit, as `max_workers` does, and see [[7.6|lesson 7.6]].

## Exercises

::: exercise which-tool "Which tool?"
Write `choose(waiting, computing, jobs)`. `waiting` and `computing` are the seconds that one job waits and calculates. Return:

- `"nothing"` if everything together takes less than 1 second
- `"processes"` if a job calculates longer than it waits
- `"async"` if there are more than 100 jobs
- `"threads"` otherwise

```starter
def choose(waiting, computing, jobs):
    return "nothing"

print(choose(0.5, 0.01, 20))
```
hint: Check them in this order, with `if` and `return`.
```solution
def choose(waiting, computing, jobs):
    if jobs * (waiting + computing) < 1:
        return "nothing"
    if computing > waiting:
        return "processes"
    if jobs > 100:
        return "async"
    return "threads"

print(choose(0.5, 0.01, 20))
```

```tests
# Little work
assert choose(0.01, 0.01, 5) == "nothing", f"For 5 tiny jobs I got {choose(0.01, 0.01, 5)}."
# Calculating
assert choose(0.1, 2, 500) == "processes", f"For 500 heavy jobs I got {choose(0.1, 2, 500)}."
# A lot of waiting, and a little
assert choose(0.5, 0.01, 1000) == "async", f"For 1000 web pages I got {choose(0.5, 0.01, 1000)}."
assert choose(0.5, 0.01, 20) == "threads", f"For 20 web pages I got {choose(0.5, 0.01, 20)}."
```
```wrong
def choose(waiting, computing, jobs):
    if jobs > 100:
        return "async"
    if jobs * (waiting + computing) < 1:
        return "nothing"
    if computing > waiting:
        return "processes"
    return "threads"
```
:::

::: exercise speed-up "How much faster?"
Not everything can be divided. If a program takes 100 seconds, and 20 of those can't be divided, then even with a thousand workers it still takes more than 20 seconds. Write `time_with(total, fixed, workers)`, which gives the time with that many workers: the fixed part, plus the rest divided by the number of workers.

```starter
def time_with(total, fixed, workers):
    return total / workers

for workers in [1, 2, 4, 1000]:
    print(workers, time_with(100, 20, workers))
```
hint: The part that can be divided is `total - fixed`.
```solution
def time_with(total, fixed, workers):
    return fixed + (total - fixed) / workers

for workers in [1, 2, 4, 1000]:
    print(workers, time_with(100, 20, workers))
```
This is known as Amdahl's law. It says: work on the part that can't be divided too.

```tests
# One worker changes nothing
assert time_with(100, 20, 1) == 100
# Four workers
assert time_with(100, 20, 4) == 40, f"With 4 workers I got {time_with(100, 20, 4)}."
# Never faster than the fixed part
assert 20 < time_with(100, 20, 1000) < 21, f"With 1000 workers I got {time_with(100, 20, 1000)}."
```
```wrong
def time_with(total, fixed, workers):
    return max(fixed, total / workers)
```
:::

::: exercise finish-time "When is it ready?"
`jobs` is a list with the seconds that each job takes, in order. There are `workers` workers, and each takes the next job as soon as it's free. Write `finish_time(jobs, workers)`, which gives the moment when everything is ready.

```starter
def finish_time(jobs, workers):
    return sum(jobs) / workers

print(finish_time([3, 1, 1, 1], 2))
```
hint: Keep a list with the moment that each worker is free: `[0] * workers`.
hint: For every job, take the worker who's free first (`min`), and add the seconds of the job to that one.
```solution
def finish_time(jobs, workers):
    free = [0] * workers
    for seconds in jobs:
        first = free.index(min(free))
        free[first] += seconds
    return max(free)

print(finish_time([3, 1, 1, 1], 2))
```

```tests
# Two workers
assert finish_time([3, 1, 1, 1], 2) == 3, f"I got {finish_time([3, 1, 1, 1], 2)}."
# A long job at the end spoils it
assert finish_time([1, 1, 1, 1, 4], 2) == 6, f"For [1, 1, 1, 1, 4] with 2 workers I got {finish_time([1, 1, 1, 1, 4], 2)}."
# One worker, and more workers than jobs
assert finish_time([2, 3], 1) == 5 and finish_time([2, 3], 9) == 3
```
```wrong
def finish_time(jobs, workers):
    totals = [sum(jobs[i::workers]) for i in range(workers)]
    return max(totals)
```
:::

## Quiz

```quiz
? A program downloads 50 files, one by one, and that takes a minute. What helps?
+ Threads or async :: It's mostly waiting, so it can wait for many files at once.
- Processes only :: They'd help too, but they're heavier than needed.
- A faster processor :: The processor has hardly anything to do.

? What does the GIL do?
- It locks your files :: It has nothing to do with files.
+ It lets only one thread at a time run Python steps :: So threads take turns when they calculate.
- It stops you from using more than one process :: Each process has its own lock.

? You divide a million tiny sums over four processes, one by one, and it's slower than before. Why?
- Processes are always slow :: For larger jobs they aren't.
+ Sending each job to a process costs more than the sum :: Send them in large packets.
- There are too few processes :: More of them would make it worse.
```
