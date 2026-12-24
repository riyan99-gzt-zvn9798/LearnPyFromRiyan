---
title: How do I measure how long something takes?
summary: Take `time.perf_counter()` before and after, or use `timeit` for something very short.
related: 6.5, 6.7, 7.11
source: GE093 | Python documentation | Python Software Foundation | library, time.perf_counter and timeit | https://docs.python.org/3/library/time.html#time.perf_counter
---

## Short answer

```python "Before and after"
import time

start = time.perf_counter()
time.sleep(0.2)                       # the work
seconds = time.perf_counter() - start
print(f"{seconds:.1f} seconds")
```
```output
0.2 seconds
```

Use `perf_counter`, and not `time.time()`. That one is the clock on the wall, which can be put forward or back.

## A block, with `with`

```python "A timer you can use again"
import time
from contextlib import contextmanager

@contextmanager
def timer(name):
    start = time.perf_counter()
    try:
        yield
    finally:
        print(f"{name}: {time.perf_counter() - start:.1f} s")

with timer("waiting"):
    time.sleep(0.1)
```
```output
waiting: 0.1 s
```

## Something very short

One run of a tiny piece of code is too short to measure. `timeit` runs it many times:

```python "Which one is faster?"
import timeit

in_list = timeit.timeit("9999 in items", setup="items = list(range(10000))", number=200)
in_set = timeit.timeit("9999 in items", setup="items = set(range(10000))", number=200)
print("The set is faster:", in_set < in_list)
```
```output
The set is faster: True
```

Lesson [[7.11|7.11]] is about finding out *which part* of a program is slow.
