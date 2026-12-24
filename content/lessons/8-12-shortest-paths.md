---
id: 8.12
title: Shortest paths
summary: Find the quickest route when not every road is equally long.
before: graphs (lesson 8.11) and heaps (lesson 8.10)
related: 8.10, 8.11, 8.13
source: GE028 | Data Structures and Information Retrieval in Python | Allen B. Downey | Breadth First Search (Dijkstra's algorithm) | https://allendowney.github.io/DSIRP/bfs.html
source: GE093 | Python documentation | Python Software Foundation | library, heapq (priority queue implementation notes) | https://docs.python.org/3/library/heapq.html#priority-queue-implementation-notes
---

## What it is and when to use it

Breadth-first search finds the route with the fewest **stops**. But the route with the fewest stops isn't always the quickest: one long road can take longer than three short ones. As soon as the connections have a length, a time or a price, you need something else.

In 1956, Edsger Dijkstra thought of a method, over a cup of coffee, that's still in every navigation system. The idea: always go on from the place that's **closest to the start so far**. If you do that, then the first time you leave a place, you're certain that there's no shorter way to get there.

You'd use it for routes, for sending messages through a network, and for every problem in which you go from one state to another at a cost. The only condition: no connection may cost less than nothing.

## The syntax

A graph with lengths is a dictionary of dictionaries:

```syntax
roads = {
    "A": {"B": 7, "C": 2},
    "B": {"D": 1},
    "C": {"B": 3, "D": 8},
    "D": {},
}
---
"A": {"B": 7, "C": 2} :: From A to B is 7, and from A to C is 2.
```

```syntax
heap = [(0, start)]
best = {start: 0}
while heap:
    distance, node = heapq.heappop(heap)
    if distance > best[node]:
        continue
    for neighbour, length in roads[node].items():
        new = distance + length
        if new < best.get(neighbour, math.inf):
            best[neighbour] = new
            heapq.heappush(heap, (new, neighbour))
---
heap = [(0, start)] :: Places to go on from, with their distance. The closest one comes out first.
best = {start: 0} :: The shortest distance that we know so far, for each place.
if distance > best[node]: :: An old entry. In the meantime, we've found a shorter way to this place.
new = distance + length :: How long is it, if we go through this node?
if new < best.get(neighbour, math.inf): :: Better than what we knew? Then store it.
```

## See it happen

From A to D. The numbers next to the dots are the shortest distances so far.

```picture "The short road isn't the straight one"
import heapq, math
roads = {"A": {"B": 7, "C": 2}, "B": {"D": 1}, "C": {"B": 3, "D": 8}, "D": {}}

heap, best = [(0, "A")], {"A": 0}
while heap:
    distance, node = heapq.heappop(heap)
    for near, length in roads[node].items():
        new = distance + length
        if new < best.get(near, math.inf):
            best[near] = new
            heapq.heappush(heap, (new, near))
---
P = {"A": (20, 100), "B": (120, 40), "C": (120, 160), "D": (225, 100)}
def draw(line, v, stack):
    if "best" not in v or line not in (4, 6, 11):
        return None
    if line == 6 and (v["distance"] > v["best"][v["node"]] or v["node"] == "A"):
        return None
    if line == 11 and not (v["node"] == "A" and v["near"] == "C" or v["node"] in "CB" and v["near"] == "D"):
        return None
    now = v.get("node", "A")
    links = {(a, b): n for a in v["roads"] for b, n in v["roads"][a].items()}
    marks = {(now, near): "now" for near in v["roads"][now]} if line != 4 else {}
    seen = {k: "good" for k in v["best"]}
    pic = graph(P, links, notes=v["best"], good=list(seen), now=[now, *marks])
    return pic + words("heap: " + "  ".join(f"{n} {d}" for d, n in sorted(v["heap"])))
---
- We only know the start: A is 0 away from itself.
- From A, B is 7 away and C is 2. Both go in the heap.
- C is the closest one, so it comes out first. Its 2 is final: every other way would be longer.
- Through C, B is only 2 + 3 = 5 away. That's better than 7. D is 10, for now.
- Next comes B, with its 5. The old 7 is still in the heap, but it's of no use any more.
- Through B, D is 6 away. Better than 10.
- D comes out, with 6. Everything that's left in the heap is longer, so we're done.
```

## Examples

### Dijkstra's method

```python "The quickest route"
import heapq
import math

roads = {
    "Home": {"Bridge": 7, "Market": 2},
    "Market": {"Home": 2, "Bridge": 3, "Station": 8},
    "Bridge": {"Home": 7, "Market": 3, "Station": 1},
    "Station": {"Market": 8, "Bridge": 1},
    "Island": {},
}

def quickest(roads, start, goal):
    """Returns (minutes, route), or None if there's no way."""
    best = {start: 0}
    came_from = {}
    heap = [(0, start)]
    while heap:
        minutes, place = heapq.heappop(heap)
        if place == goal:
            route = [goal]
            while route[-1] != start:
                route.append(came_from[route[-1]])
            return minutes, route[::-1]
        if minutes > best[place]:
            continue
        for neighbour, length in roads[place].items():
            new = minutes + length
            if new < best.get(neighbour, math.inf):
                best[neighbour] = new
                came_from[neighbour] = place
                heapq.heappush(heap, (new, neighbour))
    return None

print(quickest(roads, "Home", "Station"))
print(quickest(roads, "Home", "Island"))
```
```output
(6, ['Home', 'Market', 'Bridge', 'Station'])
None
```

The route with the fewest stops would take 8 or 10 minutes. This one has more stops, and takes 6.

### All distances at once

```python "How far is everything?"
import heapq
import math

def distances(roads, start):
    best = {start: 0}
    heap = [(0, start)]
    while heap:
        distance, place = heapq.heappop(heap)
        if distance > best[place]:
            continue
        for neighbour, length in roads[place].items():
            if distance + length < best.get(neighbour, math.inf):
                best[neighbour] = distance + length
                heapq.heappush(heap, (distance + length, neighbour))
    return best

roads = {"A": {"B": 4, "C": 1}, "B": {"D": 1}, "C": {"B": 2, "D": 5}, "D": {}}
print(distances(roads, "A"))

hospitals = {"C", "D"}
found = distances(roads, "A")
print("Nearest hospital:", min(hospitals, key=found.get))
```
```output
{'A': 0, 'B': 3, 'C': 1, 'D': 4}
Nearest hospital: C
```

If you don't stop at a goal, you get the distances to everything you can reach. That's no more work than for the farthest one.

### A grid with hills

```python "Which way costs the least effort?"
import heapq

HEIGHTS = ["11191", "91191", "11111", "19991", "11111"]

def cheapest(heights):
    """Entering a cell costs its number. From the top left to the bottom right."""
    cost = [[int(sign) for sign in line] for line in heights]
    rows, columns = len(cost), len(cost[0])
    best = {(0, 0): 0}
    heap = [(0, 0, 0)]
    while heap:
        total, r, c = heapq.heappop(heap)
        if (r, c) == (rows - 1, columns - 1):
            return total
        for nr, nc in [(r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)]:
            if 0 <= nr < rows and 0 <= nc < columns:
                new = total + cost[nr][nc]
                if new < best.get((nr, nc), float("inf")):
                    best[nr, nc] = new
                    heapq.heappush(heap, (new, nr, nc))

print(cheapest(HEIGHTS))
```
```output
8
```

### A realistic one: two jugs

Sometimes you have to see that it *is* a shortest path. Here the "places" are amounts of water.

```python "Two jugs and a tap"
import heapq

def measure(size_a, size_b, wanted):
    """The least water you need from the tap, to have exactly `wanted` litres in one of the jugs."""
    start = (0, 0)
    best, heap = {start: 0}, [(0, start, [])]
    while heap:
        used, (a, b), story = heapq.heappop(heap)
        if wanted in (a, b):
            return used, story
        over = min(a, size_b - b)
        back = min(b, size_a - a)
        for state, water, text in [
            ((size_a, b), size_a - a, "fill A"), ((a, size_b), size_b - b, "fill B"),
            ((0, b), 0, "empty A"), ((a, 0), 0, "empty B"),
            ((a - over, b + over), 0, "A into B"), ((a + back, b - back), 0, "B into A"),
        ]:
            new = used + water
            if new < best.get(state, float("inf")):
                best[state] = new
                heapq.heappush(heap, (new, state, story + [text]))

water, story = measure(3, 5, 4)
print(water, "litres:", ", ".join(story))
```
```output
9 litres: fill A, A into B, fill A, A into B, empty B, A into B, fill A, A into B
```

Each combination of the two jugs is a node. Filling, emptying and pouring are the edges, and the cost is the water from the tap. Dijkstra's method doesn't mind what the nodes are.

> **Try this:** what do you have to change to find the solution with the fewest *steps*?

## Common mistakes

### A cost below zero

```python wrong "Too sure, too soon"
import heapq

roads = {"A": {"B": 5, "C": 8}, "C": {"B": -6}, "B": {}}
best, heap = {"A": 0}, [(0, "A")]
final = {}
while heap:
    distance, node = heapq.heappop(heap)
    if node in final:
        continue
    final[node] = distance
    for near, length in roads[node].items():
        heapq.heappush(heap, (distance + length, near))
print(final["B"])
```
```output
5
```

Through C, B is only 2 away. But B was already finished when C came along. The method relies on roads that never make things shorter. For costs below zero, there's another method, by Bellman and Ford.

### Forgetting the old entries

A place can be in the heap more than once. `if distance > best[node]: continue` skips the old ones. Without that line, the answer is still right, but it can do a lot of useless work.

### Breadth-first for roads with a length

If all roads are equally long, breadth-first is simpler and faster. If not, it gives the wrong answer without a warning.

## Exercises

::: exercise path-length "How long is this route?"
Write `length(roads, route)`. `route` is a list of places. Return the total length, or `None` if two places that follow each other aren't connected.

```starter
def length(roads, route):
    return len(route) - 1

roads = {"A": {"B": 7, "C": 2}, "B": {"D": 1}, "C": {"B": 3}, "D": {}}
print(length(roads, ["A", "C", "B", "D"]))
```
hint: `pairwise(route)` from `itertools` gives each place with the next one.
```solution
from itertools import pairwise

def length(roads, route):
    total = 0
    for here, there in pairwise(route):
        if there not in roads[here]:
            return None
        total += roads[here][there]
    return total

roads = {"A": {"B": 7, "C": 2}, "B": {"D": 1}, "C": {"B": 3}, "D": {}}
print(length(roads, ["A", "C", "B", "D"]))
```

```tests
_r = {"A": {"B": 7, "C": 2}, "B": {"D": 1, "A": 0}, "C": {"B": 3}, "D": {}}
# Three roads
assert length(_r, ["A", "C", "B", "D"]) == 6, f"I got {length(_r, ['A', 'C', 'B', 'D'])}."
# No connection, also not in the other direction
assert length(_r, ["A", "D"]) is None and length(_r, ["D", "B"]) is None, "From A to D, and from D to B, there's no road."
# A road of length 0 is a road
assert length(_r, ["B", "A"]) == 0, "From B to A there's a road of length 0."
# Staying where you are
assert length(_r, ["A"]) == 0
```
```wrong
from itertools import pairwise

def length(roads, route):
    total = 0
    for here, there in pairwise(route):
        if not roads[here].get(there):
            return None
        total += roads[here][there]
    return total
```
:::

::: exercise own-dijkstra "Write it yourself"
Write `shortest(roads, start, goal)`, which returns the shortest distance, or `None` if there's no way. Try it without looking at the lesson.

```starter
def shortest(roads, start, goal):
    return roads[start].get(goal)

roads = {"A": {"B": 7, "C": 2}, "B": {"D": 1}, "C": {"B": 3, "D": 8}, "D": {}}
print(shortest(roads, "A", "D"))
```
hint: A heap with `(distance, place)`, beginning with `(0, start)`.
hint: When a place comes off the heap for the first time, its distance is final. Keep those in a set.
```solution
import heapq

def shortest(roads, start, goal):
    heap, done = [(0, start)], set()
    while heap:
        distance, place = heapq.heappop(heap)
        if place == goal:
            return distance
        if place in done:
            continue
        done.add(place)
        for neighbour, length in roads[place].items():
            heapq.heappush(heap, (distance + length, neighbour))
    return None

roads = {"A": {"B": 7, "C": 2}, "B": {"D": 1}, "C": {"B": 3, "D": 8}, "D": {}}
print(shortest(roads, "A", "D"))
```
This version keeps a set of finished places instead of a dictionary with the best distances. Both are fine.

```tests
_r = {"A": {"B": 7, "C": 2}, "B": {"D": 1}, "C": {"B": 3, "D": 8}, "D": {}}
# The detour is shorter
assert shortest(_r, "A", "D") == 6, f"I got {shortest(_r, 'A', 'D')}."
# Nowhere to go, and nothing to do
assert shortest(_r, "D", "A") is None and shortest(_r, "A", "A") == 0
# With circles
_c = {"a": {"b": 1}, "b": {"c": 1, "a": 1}, "c": {"a": 1, "d": 5}, "d": {}}
assert shortest(_c, "a", "d") == 7
# A larger one, compared with trying everything
import random as _r2
_s = _r2.Random(5)
_n = range(12)
_g = {i: {j: _s.randint(1, 20) for j in _n if j != i and _s.random() < 0.3} for i in _n}
_d = {i: {j: (0 if i == j else _g[i].get(j, 10**9)) for j in _n} for i in _n}
for k in _n:
    for i in _n:
        for j in _n:
            _d[i][j] = min(_d[i][j], _d[i][k] + _d[k][j])
for j in _n:
    _want = _d[0][j] if _d[0][j] < 10**9 else None
    assert shortest(_g, 0, j) == _want, f"In a larger example I got {shortest(_g, 0, j)} instead of {_want}."
```
```wrong
from collections import deque

def shortest(roads, start, goal):
    best = {start: 0}
    queue = deque([start])
    while queue:
        place = queue.popleft()
        for neighbour, length in roads[place].items():
            if neighbour not in best:
                best[neighbour] = best[place] + length
                queue.append(neighbour)
    return best.get(goal)
```
:::

::: exercise with-toll "Roads with a toll"
`roads` now has pairs: `{"A": {"B": (10, 3)}}` means 10 minutes and 3 euros. Write `quickest(roads, start, goal, budget)`: the least minutes, without spending more than `budget`. Return `None` if it can't be done.

```starter
import heapq

def quickest(roads, start, goal, budget):
    return None

roads = {"A": {"B": (10, 0), "C": (3, 4)}, "B": {"D": (10, 0)}, "C": {"D": (3, 4)}, "D": {}}
print(quickest(roads, "A", "D", 5), quickest(roads, "A", "D", 8))
```
hint: A place alone isn't enough. The state is `(place, money spent)`.
hint: Put `(minutes, spent, place)` in the heap, and only add a neighbour if the money is enough. Keep the states you've had in a set.
```solution
import heapq

def quickest(roads, start, goal, budget):
    heap, done = [(0, 0, start)], set()
    while heap:
        minutes, spent, place = heapq.heappop(heap)
        if place == goal:
            return minutes
        if (place, spent) in done:
            continue
        done.add((place, spent))
        for neighbour, (time, toll) in roads[place].items():
            if spent + toll <= budget:
                heapq.heappush(heap, (minutes + time, spent + toll, neighbour))
    return None

roads = {"A": {"B": (10, 0), "C": (3, 4)}, "B": {"D": (10, 0)}, "C": {"D": (3, 4)}, "D": {}}
print(quickest(roads, "A", "D", 5), quickest(roads, "A", "D", 8))
```

```tests
_r = {"A": {"B": (10, 0), "C": (3, 4)}, "B": {"D": (10, 0)}, "C": {"D": (3, 4)}, "D": {}}
# Rich and poor
assert quickest(_r, "A", "D", 8) == 6 and quickest(_r, "A", "D", 5) == 20, f"With 8 and 5 euros I got {quickest(_r, 'A', 'D', 8)} and {quickest(_r, 'A', 'D', 5)}."
# Not enough for any way
assert quickest({"A": {"B": (1, 9)}, "B": {}}, "A", "B", 5) is None
# Arriving later, but with more money left, can be the right way
_t = {"A": {"M": (1, 5), "N": (3, 0)}, "N": {"M": (3, 0)}, "M": {"Z": (1, 5)}, "Z": {}}
assert quickest(_t, "A", "Z", 5) == 7, f"The quick way to M leaves no money for the last road. The answer is 7, and I got {quickest(_t, 'A', 'Z', 5)}."
```
```wrong
import heapq

def quickest(roads, start, goal, budget):
    heap, done = [(0, 0, start)], set()
    while heap:
        minutes, spent, place = heapq.heappop(heap)
        if place == goal:
            return minutes
        if place in done:
            continue
        done.add(place)
        for neighbour, (time, toll) in roads[place].items():
            if spent + toll <= budget:
                heapq.heappush(heap, (minutes + time, spent + toll, neighbour))
    return None
```
:::

## Quiz

```quiz
? When is breadth-first enough?
- Always :: Not if the roads have different lengths.
+ If every step costs the same :: Then the fewest steps is also the shortest.
- If the graph is small :: The size doesn't matter for the right answer.

? Which place does Dijkstra's method go on from?
- The one that was found last :: That's depth-first.
+ The one with the smallest distance from the start so far :: That's why there's a heap.
- The one that looks closest to the goal :: That's an idea for a faster method, called A*.

? Why may no road cost less than zero?
- A heap can't hold them :: It can.
+ A finished place could then still get a shorter route :: And the method never looks back.
- Distances are always whole numbers :: They may be floats too.
```
