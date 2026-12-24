---
id: 8.10
title: Heaps and priority queues
summary: Always get the most important one first, without sorting everything.
before: queues (lesson 8.5), trees (lesson 8.9) and Big O (lesson 8.1)
related: 7.3, 8.5, 8.9, 8.12
source: GE028 | Data Structures and Information Retrieval in Python | Allen B. Downey | Priority Queues and Heaps | https://allendowney.github.io/DSIRP/heap.html
source: GE093 | Python documentation | Python Software Foundation | library, heapq | https://docs.python.org/3/library/heapq.html
---

## What it is and when to use it

In a hospital, it isn't who comes first that's helped first, but who needs it most. That's a **priority queue**. New patients keep coming in, and each time you want the most urgent one.

You could sort the list again after each new arrival. That's a lot of work, because you only need the first one, not the order of all the others. A **heap** does exactly enough: the smallest is always at the front, and the rest is only roughly in order.

| Action | sorted list | heap |
|---|---|---|
| look at the smallest | `O(1)` | `O(1)` |
| take the smallest | `O(n)` | `O(log n)` |
| add one | `O(n)` | `O(log n)` |

You'd use one for scheduling (which job is next?), for "the ten largest of a million", for simulations, and for finding the shortest route ([[8.12|lesson 8.12]]).

## The syntax

```syntax
import heapq

heap = []
heapq.heappush(heap, 5)
smallest = heapq.heappop(heap)
heapq.heapify(items)
best = heapq.nlargest(3, items)
---
heap = [] :: A heap is an ordinary list. Only change it with the functions of `heapq`.
heapq.heappush(heap, 5) :: Add something.
heapq.heappop(heap) :: Take out the smallest.
heapq.heapify(items) :: Makes a heap of a list that you already have.
heapq.nlargest(3, items) :: The three largest, highest first. There's `nsmallest` too, and both take a `key`.
```

`heap[0]` is the smallest, without taking it out.

It's always the **smallest** that comes first. If you want the largest first, Python 3.14 has `heappush_max` and `heappop_max`. In older versions, people store the numbers with a minus.

## See it happen

You can picture a heap as a tree in which each node is smaller than its children. In the list, the children of position `i` are at `2i + 1` and `2i + 2`.

```picture "A new one rises to its place"
heap = [2, 5, 3, 9, 6]

heap.append(1)
i = 5
while i > 0 and heap[i] < heap[(i - 1) // 2]:
    up = (i - 1) // 2
    heap[i], heap[up] = heap[up], heap[i]
    i = up
---
def shape(h, i=0):
    return None if i >= len(h) else (h[i], shape(h, 2 * i + 1), shape(h, 2 * i + 2))
def draw(line, v, stack):
    h = v["heap"]
    if line == 1:
        return tree(shape(h)) + row(h, "the same, as a list")
    if line == 3:
        return tree(shape(h), now=[1]) + row(h, "the same, as a list", now=[5])
    if line == 7:
        return tree(shape(h), now=[1]) + row(h, "the same, as a list", now=[v["up"]])
---
- The smallest is at the top. Each number is smaller than the two below it. More order than that isn't needed.
- 1 is added at the end. It's smaller than the one above it, and that's not allowed.
- So they change places. Now it's below the 2, and still smaller.
- Once more. It's at the top, after two swaps. In a heap of a million, it would be at most twenty.
```

## Examples

### In and out

```python "Always the smallest"
import heapq

heap = [7, 2, 9]
heapq.heapify(heap)
heapq.heappush(heap, 4)
print("next:", heap[0])

order = []
while heap:
    order.append(heapq.heappop(heap))
print(order)
```
```output
next: 2
[2, 4, 7, 9]
```

If you take everything out, it comes out sorted. That's a sorting method of its own: heapsort.

### Who's next?

```python "The waiting room"
import heapq
from itertools import count

class WaitingRoom:
    def __init__(self):
        self._heap = []
        self._number = count()

    def arrive(self, name, urgency):
        """1 is the most urgent."""
        heapq.heappush(self._heap, (urgency, next(self._number), name))

    def call_next(self):
        urgency, _, name = heapq.heappop(self._heap)
        return name

    def __len__(self):
        return len(self._heap)

room = WaitingRoom()
for name, urgency in [("Ana", 3), ("Bo", 1), ("Cleo", 3), ("Dee", 2)]:
    room.arrive(name, urgency)
print([room.call_next() for _ in range(len(room))])
```
```output
['Bo', 'Dee', 'Ana', 'Cleo']
```

Tuples are compared from left to right, so the urgency counts first. The number in the middle makes sure that with the same urgency, whoever came first goes first. And it prevents Python from having to compare the names, or something that can't be compared at all.

### The top of a very long list

```python "The three best of a hundred thousand"
import heapq
import random

source = random.Random(1)

def scores():
    for n in range(100_000):
        yield source.randint(0, 10**9), f"player{n}"

best = heapq.nlargest(3, scores())
for points, name in best:
    print(name, points)
```
```output
player47275 999984193
player51619 999934942
player24294 999932633
```

`nlargest` never has more than three players in its hands. So it works for a stream that doesn't fit in memory. For just one, use `max`. And if you want nearly all of them, sort.

### A realistic one: a day at the counter

```python "A simulation"
import heapq

def simulate(customers, counters):
    """customers = [(arrives, takes)], in order of arrival. Returns how long each one waits."""
    free_at = [0] * counters              # when is each counter free again?
    heapq.heapify(free_at)
    waits = []
    for arrives, takes in customers:
        free = heapq.heappop(free_at)     # the counter that's free first
        begins = max(arrives, free)
        waits.append(begins - arrives)
        heapq.heappush(free_at, begins + takes)
    return waits

customers = [(0, 5), (1, 5), (2, 5), (3, 1), (4, 1), (5, 5)]
for counters in [1, 2, 3]:
    waits = simulate(customers, counters)
    print(f"{counters} counters: waits {waits}, longest {max(waits)}")
```
```output
1 counters: waits [0, 4, 8, 12, 12, 12], longest 12
2 counters: waits [0, 0, 3, 3, 3, 3], longest 3
3 counters: waits [0, 0, 0, 2, 2, 1], longest 2
```

A second counter makes an enormous difference, and a third only a little. You can find out such things before you hire anyone.

> **Try this:** what happens if quick customers (1 minute) get a counter of their own?

## Common mistakes

### Thinking that the list is sorted

```python wrong "Only the first one is certain"
import heapq

heap = [5, 1, 4, 2, 3]
heapq.heapify(heap)
print(heap)
```
```output
[1, 2, 4, 5, 3]
```

Only `heap[0]` has a meaning. For the order, take them out one by one, or use `sorted`.

### Changing it yourself

```python wrong "Nobody told the heap"
import heapq

heap = [1, 5, 9]
heap[0] = 20
print(heapq.heappop(heap))
```
```output
20
```

20 isn't the smallest. Only use `heappush` and `heappop`. To replace the smallest, there's `heapq.heapreplace(heap, 20)`.

### Things that can't be compared

```python wrong "Two dictionaries"
import heapq

jobs = []
heapq.heappush(jobs, (1, {"name": "mail"}))
heapq.heappush(jobs, (1, {"name": "print"}))
```
```output
Traceback (most recent call last):
  File "main.py", line 5, in <module>
    heapq.heappush(jobs, (1, {"name": "print"}))
    ~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
TypeError: '<' not supported between instances of 'dict' and 'dict'
```

With an equal priority, Python looks at the second item of the tuple. Put a counter in between, as in the waiting room.

## Exercises

::: exercise smallest-k "The k cheapest"
Write `cheapest(prices, k)`. `prices` is a dictionary with products and prices. Return the names of the `k` cheapest products, cheapest first.

```starter
def cheapest(prices, k):
    return list(prices)[:k]

print(cheapest({"tea": 2.5, "cake": 18, "pie": 12, "juice": 3}, 2))
```
hint: `heapq.nsmallest(k, prices, key=prices.get)`
```solution
import heapq

def cheapest(prices, k):
    return heapq.nsmallest(k, prices, key=prices.get)

print(cheapest({"tea": 2.5, "cake": 18, "pie": 12, "juice": 3}, 2))
```

```tests
_p = {"cake": 18, "tea": 2.5, "pie": 12, "juice": 3}
# The two cheapest
assert cheapest(_p, 2) == ["tea", "juice"], f"I got {cheapest(_p, 2)}."
# More than there are, and none
assert cheapest(_p, 9) == ["tea", "juice", "pie", "cake"] and cheapest(_p, 0) == []
```
```wrong
import heapq

def cheapest(prices, k):
    return heapq.nsmallest(k, prices)
```
:::

::: exercise tie-ropes "Tie the ropes together"
Tying two ropes together costs as much as their lengths together. Write `cost(ropes)`: the lowest total cost to make one rope of all of them. For `[4, 3, 2, 6]` that's 29: first 2 + 3 = 5, then 4 + 5 = 9, then 6 + 9 = 15.

```starter
def cost(ropes):
    total = 0
    long = ropes[0]
    for rope in ropes[1:]:
        long += rope
        total += long
    return total

print(cost([4, 3, 2, 6]))
```
hint: Always tie the two **shortest** ones together, and put the result back.
hint: A heap gives you the shortest one each time.
```solution
import heapq

def cost(ropes):
    heap = list(ropes)
    heapq.heapify(heap)
    total = 0
    while len(heap) > 1:
        both = heapq.heappop(heap) + heapq.heappop(heap)
        total += both
        heapq.heappush(heap, both)
    return total

print(cost([4, 3, 2, 6]))
```

```tests
# Four ropes
assert cost([4, 3, 2, 6]) == 29, f"I got {cost([4, 3, 2, 6])}."
# Here sorting once isn't enough
assert cost([5, 5, 5, 5]) == 40, f"For four ropes of 5 I got {cost([5, 5, 5, 5])}. Put the new rope back between the others."
# Nothing to tie
assert cost([7]) == 0
# The list of the caller doesn't change
_l = [3, 1, 2]
cost(_l)
assert _l == [3, 1, 2], "The list of the caller changed."
```
```wrong
def cost(ropes):
    total = 0
    ordered = sorted(ropes)
    long = ordered[0]
    for rope in ordered[1:]:
        long += rope
        total += long
    return total
```
:::

::: exercise running-top "The best three so far"
Write a generator `best_so_far(numbers, k)`. After each number, it yields a sorted list (highest first) with the `k` highest numbers up to now. Never keep more than `k` numbers.

```starter
def best_so_far(numbers, k):
    seen = []
    for number in numbers:
        seen.append(number)
        yield sorted(seen, reverse=True)[:k]

print(list(best_so_far([5, 1, 8, 3], 2)))
```
hint: Keep a heap of the best `k`. The smallest of those is at the front, and that one is the first to go.
hint: `heapq.heappushpop(heap, number)` puts one in and takes the smallest out.
```solution
import heapq

def best_so_far(numbers, k):
    heap = []
    for number in numbers:
        if len(heap) < k:
            heapq.heappush(heap, number)
        else:
            heapq.heappushpop(heap, number)
        yield sorted(heap, reverse=True)

print(list(best_so_far([5, 1, 8, 3], 2)))
```

```tests
# Two best
assert list(best_so_far([5, 1, 8, 3], 2)) == [[5], [5, 1], [8, 5], [8, 5]], f"I got {list(best_so_far([5, 1, 8, 3], 2))}."
# Equal numbers
assert list(best_so_far([4, 4, 4], 2)) == [[4], [4, 4], [4, 4]]
# It doesn't keep everything
import weakref as _w
class _N:
    def __init__(self, n): self.n = n
    def __lt__(self, other): return self.n < other.n
_refs = []
def _many():
    for n in range(50):
        x = _N(n)
        _refs.append(_w.ref(x))
        yield x
        del x
for _best in best_so_far(_many(), 3):
    pass
    _alive = sum(r() is not None for r in _refs)
    assert _alive <= 6, f"There are {_alive} numbers in memory, though only 3 are needed."
```
```wrong
import heapq

def best_so_far(numbers, k):
    seen = []
    for number in numbers:
        heapq.heappush(seen, number)
        yield heapq.nlargest(k, seen)
```
:::

## Quiz

```quiz
? What does `heap[0]` give?
- The one that was added first :: That's a queue.
+ The smallest one :: That's what a heap guarantees.
- Any of them :: For the other positions that's nearly true.

? What does this print?
| import heapq
| h = [4, 9, 6]
| heapq.heapify(h)
| heapq.heappush(h, 1)
| print(heapq.heappop(h), heapq.heappop(h))
- `4 9` :: 1 was added, and that's smaller.
+ `1 4` :: The smallest, and then the smallest of the rest.
- `1 9` :: After 1, the smallest one is 4.

? You need the 5 largest of a million numbers. What's the best way?
- Sort everything, and take 5 :: That works, but it's more work than needed.
+ `heapq.nlargest(5, numbers)` :: It only keeps 5 at a time.
- Call `max` five times :: You'd have to take each one out, and walk through everything five times.
```
