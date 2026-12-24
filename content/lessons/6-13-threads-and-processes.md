---
id: 6.13
title: Threads and processes
summary: Divide work over helpers with a pool, and avoid the mistakes that only happen sometimes.
before: choosing a tool (lesson 6.12), context managers (lesson 6.7) and the main check (lesson 4.8)
related: 4.8, 6.7, 6.12, 6.14
source: GE111 | Python 3 Module of the Week | Doug Hellmann | threading, Manage Concurrent Operations Within a Process | https://pymotw.com/3/threading/index.html
source: GE093 | Python documentation | Python Software Foundation | library, concurrent.futures | https://docs.python.org/3/library/concurrent.futures.html
source: GE093 | Python documentation | Python Software Foundation | library, threading | https://docs.python.org/3/library/threading.html
---

## What it is and when to use it

In [[6.12|the previous lesson]] you saw which tool fits: threads for waiting, processes for calculating. This lesson shows how to use them.

The easiest way is a **pool**: a fixed group of helpers. You hand it a list of jobs, and it divides them. The module `concurrent.futures` has a pool of threads and a pool of processes that you use in exactly the same way.

With threads comes a new kind of mistake. Two threads that change the same thing at the same moment can get in each other's way. It goes well a thousand times, and then once it doesn't. So the best advice is: let helpers **return** something, instead of changing shared data.

The browser can't start threads or processes, so run the programs on this page on your own computer.

## The syntax

```syntax
from concurrent.futures import ThreadPoolExecutor

with ThreadPoolExecutor(max_workers=8) as pool:
    results = list(pool.map(fetch, addresses))
---
ThreadPoolExecutor :: A pool of threads. For processes, write `ProcessPoolExecutor`. The rest stays the same.
max_workers=8 :: How many helpers. For processes, leave it out: you get one per core.
as pool: :: At the end of the block, it waits until everything is ready.
pool.map(fetch, addresses) :: Calls `fetch` for every address. The results come in the order of the addresses, whoever is ready first.
```

### One job at a time

```syntax
future = pool.submit(fetch, address)
future.result()
---
pool.submit(fetch, address) :: Hands in one job, and goes on right away. You get a receipt, a **future**.
future.result() :: Waits for the answer. If the function raised an error, you get that error here.
```

`as_completed(futures)` gives the futures in the order in which they're ready.

### A lock

```syntax
lock = threading.Lock()

with lock:
    total += amount
---
lock = threading.Lock() :: Make one lock, that all the threads share.
with lock: :: Only one thread at a time can be in here. The others wait at the door.
```

## See it happen

Two threads both add 1 to `total`. Adding is really three steps: read, add, write.

```picture "Two threads get in each other's way"
---
def frame(a, b, total, look=""):
    pic = lanes({"Ana": a, "Bo": b}, unit=62, clock=False)
    return pic + words(f"total = {total}", look)
R, W = "a", "b"
steps = [
    frame([(0, 1, "a", "read 5")], [], 5),
    frame([(0, 1, "a", "read 5")], [(1, 2, "a", "read 5")], 5),
    frame([(0, 1, "a", "read 5"), (2, 3, "b", "put 6")], [(1, 2, "a", "read 5")], 6),
    frame([(0, 1, "a", "read 5"), (2, 3, "b", "put 6")], [(1, 2, "a", "read 5"), (3, 4, "b", "put 6")], 6, "bad"),
    frame([(0, 1, "a", "read 5"), (1, 2, "b", "put 6")], [(0, 2, "wait", "waits"), (2, 3, "a", "read 6"), (3, 4, "b", "put 7")], 7, "good"),
]
---
- Ana reads the total, which is 5, and is going to add 1 to it.
- Before Ana can write, it's Bo's turn. Bo also reads 5.
- Ana writes 6.
- Bo writes 6 too, after having read 5. Two additions, and only one of them counts.
- With a lock, Bo has to wait until Ana is completely done, and then reads 6 and writes 7.
```

This is called a **race condition**: the result depends on who happens to be first.

## Examples

### Threads for waiting

```local weather.py "Several cities at once"
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

DELAYS = {"Oslo": 0.6, "Lima": 0.2, "Cairo": 0.4}


def temperature(city):
    time.sleep(DELAYS[city])                     # pretend to ask a website
    if city == "Cairo":
        raise ConnectionError("no answer")
    return {"Oslo": -3, "Lima": 24}[city]


with ThreadPoolExecutor() as pool:
    jobs = {pool.submit(temperature, city): city for city in DELAYS}
    for job in as_completed(jobs):
        city = jobs[job]
        try:
            print(f"{city}: {job.result()} degrees")
        except ConnectionError as problem:
            print(f"{city}: {problem}")
```
```output
Lima: 24 degrees
Cairo: no answer
Oslo: -3 degrees
```

One failing city doesn't stop the others. The dictionary `jobs` remembers which future belongs to which city.

### Processes for calculating

```local primes.py "Count prime numbers on all cores"
from concurrent.futures import ProcessPoolExecutor


def is_prime(n):
    if n < 2:
        return False
    return all(n % d for d in range(2, int(n ** 0.5) + 1))


def count_primes(start_stop):
    start, stop = start_stop
    return sum(is_prime(n) for n in range(start, stop))


if __name__ == "__main__":
    parts = [(start, start + 50_000) for start in range(0, 200_000, 50_000)]
    with ProcessPoolExecutor() as pool:
        counts = list(pool.map(count_primes, parts))
    print(counts)
    print("Together:", sum(counts))
```
```output
[5133, 4459, 4256, 4136]
Together: 17984
```

Each process is a new Python that first imports your file. That's why the work starts under `if __name__ == "__main__":`. Without it, every new process would start new processes again. Arguments and results are copied from one process to the other, so give each job a small description of its work, not a huge list.

### Counting with and without a lock

```local race.py "A race that you can lose"
import threading
import time


class Votes:
    def __init__(self):
        self.value = 0
        self.lock = threading.Lock()

    def add_unsafe(self):
        now = self.value
        time.sleep(0)                  # give other threads a chance, as can always happen
        self.value = now + 1

    def add_safe(self):
        with self.lock:
            now = self.value
            time.sleep(0)
            self.value = now + 1


def run(name):
    votes = Votes()

    def work():
        for _ in range(2000):
            getattr(votes, name)()

    threads = [threading.Thread(target=work) for _ in range(4)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()                  # wait until it's done
    return votes.value


print("without a lock, all 8000 counted:", run("add_unsafe") == 8000)
print("with a lock, all 8000 counted:", run("add_safe") == 8000)
```
```output
without a lock, all 8000 counted: False
with a lock, all 8000 counted: True
```

This program starts the threads itself, with `threading.Thread`. You'll see that often in older code. `start` sets it going, and `join` waits for the end.

### A realistic one: check a folder of files

```given texts/a.txt "Three small files to try it with"
tea and cake
```

```given texts/b.txt "The second one"
cake
```

```given texts/c.txt "The third one"
tea tea tea
```

```local wordcount.py "Count words in many files"
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


def count_words(path):
    """Only reads and returns. It changes nothing outside this function."""
    return Counter(path.read_text(encoding="utf-8").split())


def main():
    paths = sorted(Path("texts").glob("*.txt"))
    total = Counter()
    with ThreadPoolExecutor() as pool:
        for path, counts in zip(paths, pool.map(count_words, paths)):
            print(f"{path.name}: {counts.total()} words")
            total += counts
    print(total.most_common(2))


if __name__ == "__main__":
    main()
```
```output
a.txt: 3 words
b.txt: 1 words
c.txt: 3 words
[('tea', 4), ('cake', 2)]
```

No lock is needed. The helpers only return their own count, and the main program is the only one that adds them up. If you can write it like this, do.

> **Try this:** change `ThreadPoolExecutor` into `ProcessPoolExecutor`. Do you have to change anything else?

## Common mistakes

### Forgetting the main check

```still wrong "On Windows and Mac, this never gets going"
from concurrent.futures import ProcessPoolExecutor

pool = ProcessPoolExecutor()
print(list(pool.map(abs, [-1, -2])))
```

Every new process imports this file, and so tries to start processes too. Python stops with a long `RuntimeError` about "an attempt has been made to start a new process". Put the start in `if __name__ == "__main__":`.

### An error that nobody sees

```still wrong "Did it work?"
with ThreadPoolExecutor() as pool:
    for order in orders:
        pool.submit(save, order)
```

If `save` fails, the error is kept in the future, and nobody looks at it. Keep the futures, and call `result()` on each. Or use `list(pool.map(save, orders))`, which raises the first error.

### Two locks, crosswise

Thread 1 has lock A and waits for lock B. Thread 2 has B and waits for A. Both wait for ever. That's a **deadlock**. Use one lock if you can. If you need two, always take them in the same order.

### Lambdas for processes

A function for another process has to be found there by its name. So it must be an ordinary function at the top level of a file. A lambda or an inner function gives an error about "pickle". With threads there's no such rule.

## Exercises

These exercises are about dividing the work, so they run in the browser, without real threads.

::: exercise make-packets "Divide the work"
For small jobs, it's better to send packets. Write `packets(start, stop, count)`, which divides the numbers from `start` up to `stop` into `count` pieces that follow each other, as `(start, stop)` pairs. The sizes may differ by 1 at most, and the larger pieces come first. `packets(0, 10, 3)` gives `[(0, 4), (4, 7), (7, 10)]`.

```starter
def packets(start, stop, count):
    size = (stop - start) // count
    return [(start + i * size, start + (i + 1) * size) for i in range(count)]

print(packets(0, 10, 3))
```
hint: `size, extra = divmod(stop - start, count)` gives the size, and how many pieces get one more.
hint: Loop, and keep track of where the next piece starts.
```solution
def packets(start, stop, count):
    size, extra = divmod(stop - start, count)
    pieces = []
    for i in range(count):
        end = start + size + (1 if i < extra else 0)
        pieces.append((start, end))
        start = end
    return pieces

print(packets(0, 10, 3))
```

```tests
# 10 numbers in 3 pieces
assert packets(0, 10, 3) == [(0, 4), (4, 7), (7, 10)], f"I got {packets(0, 10, 3)}."
# It divides exactly
assert packets(0, 8, 4) == [(0, 2), (2, 4), (4, 6), (6, 8)]
# It doesn't have to start at 0
assert packets(5, 12, 2) == [(5, 9), (9, 12)], f"For 5 to 12 in 2 pieces I got {packets(5, 12, 2)}."
```
```wrong
def packets(start, stop, count):
    size = -(-(stop - start) // count)
    return [(start + i * size, min(stop, start + (i + 1) * size)) for i in range(count)]
```
:::

::: exercise no-sharing "Return, don't share"
`count_letters` changes a dictionary that all helpers share. With threads, that's asking for trouble. Rewrite it so that it only returns the counts of one text. Then write `combine(results)`, which adds a list of those dictionaries together.

```starter
totals = {}

def count_letters(text):
    for letter in text:
        totals[letter] = totals.get(letter, 0) + 1

def combine(results):
    return totals

results = list(map(count_letters, ["aab", "bc"]))
print(combine(results))
```
hint: Make the dictionary inside the function, and return it.
hint: In `combine`, loop over the dictionaries, and over the `items()` of each.
```solution
def count_letters(text):
    counts = {}
    for letter in text:
        counts[letter] = counts.get(letter, 0) + 1
    return counts

def combine(results):
    totals = {}
    for counts in results:
        for letter, number in counts.items():
            totals[letter] = totals.get(letter, 0) + number
    return totals

results = list(map(count_letters, ["aab", "bc"]))
print(combine(results))
```

```tests
# One text
assert count_letters("aab") == {"a": 2, "b": 1}, f"count_letters('aab') gives {count_letters('aab')}."
# The same answer each time, so nothing is shared
assert count_letters("aab") == {"a": 2, "b": 1}, "The second time, the answer is different. Don't use a dictionary outside the function."
# Together
assert combine([{"a": 2, "b": 1}, {"b": 1, "c": 1}]) == {"a": 2, "b": 2, "c": 1}, f"I got {combine([{'a': 2, 'b': 1}, {'b': 1, 'c': 1}])}."
assert combine([]) == {}
```
```wrong
def count_letters(text):
    counts = {}
    for letter in text:
        counts[letter] = counts.get(letter, 0) + 1
    return counts

def combine(results):
    totals = {}
    for counts in results:
        totals |= counts
    return totals
```
:::

::: exercise play-the-race "Play the race yourself"
Threads take turns at any moment. Here you decide the order. `order` is a list of names, and each name takes its next step: first **read** the total, then **write** what they read plus 1. Write `race(order)`, which returns the total at the end. It starts at 0.

```starter
def race(order):
    return len(order) // 2

print(race(["Ana", "Ana", "Bo", "Bo"]))
print(race(["Ana", "Bo", "Ana", "Bo"]))
```
hint: Keep a dictionary with what each one has read: `read = {}`.
hint: If the name is in `read`, this is the writing step: `total = read.pop(name) + 1`. Otherwise it's reading.
```solution
def race(order):
    total = 0
    read = {}
    for name in order:
        if name in read:
            total = read.pop(name) + 1
        else:
            read[name] = total
    return total

print(race(["Ana", "Ana", "Bo", "Bo"]))
print(race(["Ana", "Bo", "Ana", "Bo"]))
```

```tests
# One after the other
assert race(["Ana", "Ana", "Bo", "Bo"]) == 2, f"I got {race(['Ana', 'Ana', 'Bo', 'Bo'])}."
# Mixed up
assert race(["Ana", "Bo", "Ana", "Bo"]) == 1, f"I got {race(['Ana', 'Bo', 'Ana', 'Bo'])}."
# Someone is very slow
assert race(["Ana", "Bo", "Bo", "Bo", "Bo", "Ana"]) == 1, "Ana read 0 at the beginning, and writes 1 at the end."
```
```wrong
def race(order):
    total = 0
    seen = set()
    for name in order:
        if name in seen:
            total += 1
            seen.remove(name)
        else:
            seen.add(name)
    return total
```
:::

## Quiz

```quiz
? In which order does `pool.map(f, [3, 1, 2])` give its results?
- In the order in which they're ready :: That's `as_completed`.
+ In the order of the list: `f(3)`, `f(1)`, `f(2)` :: Even if `f(1)` was ready first.
- In any order :: You can count on the order of the list.

? What is a race condition?
- A program that's too slow :: Speed has nothing to do with it.
+ A result that depends on which thread happens to go first :: That's why it only goes wrong sometimes.
- A thread that waits for ever :: That's a deadlock.

? What's the safest way to use helpers?
- One shared list, and hope for the best :: It goes well, until it doesn't.
+ Every helper returns its own result, and the main program puts them together :: Then there's nothing to fight over.
- A lock around everything :: Then they work one by one, and you've gained nothing.
```
