---
id: 8.11
title: Graphs
summary: Things and the connections between them, and two ways to explore them.
before: queues (lesson 8.5), recursion (lesson 8.8) and trees (lesson 8.9)
related: 8.5, 8.8, 8.9, 8.12
source: GE028 | Data Structures and Information Retrieval in Python | Allen B. Downey | Breadth First Search | https://allendowney.github.io/DSIRP/bfs.html
source: GE138 | The Recursive Book of Recursion | Al Sweigart | chapter 4, Backtracking and Tree Traversal Algorithms (mazes) | https://inventwithpython.com/recursion/chapter4.html
---

## What it is and when to use it

Cities and the roads between them. People and their friends. Web pages and links. Tasks, and which one has to be done first. All of these are **graphs**: things (**nodes**) with connections (**edges**).

A tree is a graph too, but a tame one: there's exactly one way from the top to each node. In an ordinary graph, you can walk in circles. So you have to remember where you've been.

Once you've turned a problem into a graph, the solution is often ready-made. "Can I get from A to B?", "how many steps is it?", "which people belong together?", "in what order do I do this?" are all questions about graphs.

There are two ways to explore one:

- **Breadth-first** (BFS): first all the neighbours, then their neighbours. Like a ripple in a pond. It finds the way with the **fewest steps**.
- **Depth-first** (DFS): go on as far as you can, and turn back at a dead end. Like walking through a maze.

## The syntax

### Store it: a dictionary with neighbours

```syntax
friends = {
    "Ana": ["Bo", "Cleo"],
    "Bo": ["Ana", "Dee"],
    "Cleo": ["Ana"],
    "Dee": ["Bo"],
}
---
"Ana": ["Bo", "Cleo"] :: Ana is connected to Bo and to Cleo.
"Bo": ["Ana", "Dee"] :: If the connection goes both ways, it's in there twice. A one-way street is only in there once.
```

### Explore it

```syntax
from collections import deque

seen = {start}
queue = deque([start])
while queue:
    node = queue.popleft()
    for neighbour in graph[node]:
        if neighbour not in seen:
            seen.add(neighbour)
            queue.append(neighbour)
---
seen = {start} :: Where we've been. Without this, you'd go round in circles.
queue = deque([start]) :: What still has to be visited.
queue.popleft() :: The one that has been waiting the longest. That makes it breadth-first. With `pop()`, it's depth-first.
if neighbour not in seen: :: Every node gets in the queue only once.
```

## See it happen

From A to all the others. The number next to a dot says how many steps away it is.

```picture "Like a ripple in a pond"
from collections import deque

graph = {"A": "BC", "B": "ADE", "C": "AE", "D": "BF", "E": "BCF", "F": "DE"}
steps = {"A": 0}
queue = deque("A")
while queue:
    node = queue.popleft()
    for next in graph[node]:
        if next not in steps:
            steps[next] = steps[node] + 1
            queue.append(next)
---
P = {"A": (20, 100), "B": (90, 45), "C": (90, 155), "D": (170, 45), "E": (170, 155), "F": (240, 100)}
def draw(line, v, stack):
    if "steps" not in v or line not in (5, 7) and not (line == 11):
        return None
    if line == 11 and v["next"] not in "CEF":
        return None
    if line == 7 and v["node"] not in "":
        return None
    links = {(a, b): None for a in v["graph"] for b in v["graph"][a] if a < b}
    waiting = list(v.get("queue", "A"))
    return graph(P, links, notes=v["steps"], good=[n for n in v["steps"]], now=waiting) + words("queue: " + " ".join(waiting))
---
- A is 0 steps from itself. It's in the queue (yellow).
- A's neighbours are B and C. They're 1 step away.
- B is next in line. Its neighbours D and E are 2 steps away. A has been visited already.
- C has nothing new. Then D finds F, at 3 steps. E gets there too, but F already has its number.
```

## Examples

### The shortest way

```python "From one station to another"
from collections import deque

lines = [("Airport", "Centre"), ("Centre", "Park"), ("Centre", "Museum"), ("Park", "Zoo"),
         ("Museum", "Harbour"), ("Harbour", "Zoo"), ("Zoo", "Beach")]

graph = {}
for a, b in lines:
    graph.setdefault(a, []).append(b)
    graph.setdefault(b, []).append(a)

def route(graph, start, goal):
    came_from = {start: None}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        if node == goal:
            path = []
            while node is not None:
                path.append(node)
                node = came_from[node]
            return path[::-1]
        for neighbour in graph[node]:
            if neighbour not in came_from:
                came_from[neighbour] = node
                queue.append(neighbour)
    return None

print(" > ".join(route(graph, "Airport", "Beach")))
```
```output
Airport > Centre > Park > Zoo > Beach
```

`came_from` remembers from which station you reached each station. At the goal, you walk back along it, and turn the result around.

### Depth-first

```python "Which ones belong together?"
def reachable(graph, start, seen=None):
    seen = set() if seen is None else seen
    seen.add(start)
    for neighbour in graph[start]:
        if neighbour not in seen:
            reachable(graph, neighbour, seen)
    return seen

def groups(graph):
    found, seen = [], set()
    for node in graph:
        if node not in seen:
            group = reachable(graph, node)
            seen |= group
            found.append(sorted(group))
    return found

friends = {"Ana": ["Bo"], "Bo": ["Ana", "Cleo"], "Cleo": ["Bo"], "Dee": ["Eli"], "Eli": ["Dee"], "Fay": []}
print(groups(friends))
```
```output
[['Ana', 'Bo', 'Cleo'], ['Dee', 'Eli'], ['Fay']]
```

For "can I get there at all?", the order doesn't matter, so both ways are fine. Recursion makes depth-first very short.

### A grid is a graph too

```python "Through a maze, with the fewest steps"
from collections import deque

MAZE = """
S.#....
..#.##.
.....#.
.###.#.
...#..E
""".split()

def solve(maze):
    cells = {(r, c): sign for r, line in enumerate(maze) for c, sign in enumerate(line)}
    start = next(place for place, sign in cells.items() if sign == "S")
    came_from, queue = {start: None}, deque([start])
    while queue:
        r, c = place = queue.popleft()
        if cells[place] == "E":
            path = set()
            while place is not None:
                path.add(place)
                place = came_from[place]
            return path
        for neighbour in [(r, c + 1), (r + 1, c), (r, c - 1), (r - 1, c)]:
            if cells.get(neighbour, "#") != "#" and neighbour not in came_from:
                came_from[neighbour] = place
                queue.append(neighbour)

path = solve(MAZE)
print(len(path) - 1, "steps")
for r, line in enumerate(MAZE):
    print("".join("o" if (r, c) in path and sign == "." else sign for c, sign in enumerate(line)))
```
```output
10 steps
So#....
.o#.##.
.oooo#.
.###o#.
...#ooE
```

There's no dictionary with neighbours here. You work them out from the position. In [[8.8|lesson 8.8]], backtracking found *a* way through a maze. Breadth-first finds the shortest.

### A realistic one: in which order?

```python "First the socks, then the shoes"
from graphlib import CycleError, TopologicalSorter

needs = {
    "test": ["install", "write code"],
    "install": ["make environment"],
    "write code": ["install"],
    "publish": ["test", "write readme"],
    "write readme": [],
    "make environment": [],
}

print(list(TopologicalSorter(needs).static_order()))

plan = TopologicalSorter(needs)
plan.prepare()
round_number = 1
while plan.is_active():
    ready = sorted(plan.get_ready())
    print(f"round {round_number}: {', '.join(ready)}")
    plan.done(*ready)
    round_number += 1

try:
    list(TopologicalSorter({"egg": ["chicken"], "chicken": ["egg"]}).static_order())
except CycleError as problem:
    print("Going in circles:", " > ".join(problem.args[1]))
```
```output
['make environment', 'write readme', 'install', 'write code', 'test', 'publish']
round 1: make environment, write readme
round 2: install
round 3: write code
round 4: test
round 5: publish
Going in circles: egg > chicken > egg
```

Behind each task are the tasks that must be done first. The module `graphlib` finds an order that works, and shows which ones can be done at the same time. pip uses the same idea to install packages, and spreadsheets to calculate cells.

> **Try this:** what happens if "write code" also needs "test"?

## Common mistakes

### Forgetting where you've been

```still wrong "Round and round"
def visit(node):
    print(node)
    for neighbour in graph[node]:
        visit(neighbour)
```

Ana goes to Bo, Bo to Ana, Ana to Bo. It ends in a `RecursionError`. In a tree you don't need `seen`, in a graph you do.

### Marking too late

```python wrong "In the queue five times"
from collections import deque

graph = {"A": ["1", "2", "3", "4", "5"], **{n: ["B"] for n in "12345"}, "B": []}
seen, queue, visits = set(), deque(["A"]), 0
while queue:
    node = queue.popleft()
    seen.add(node)
    visits += 1
    for neighbour in graph[node]:
        if neighbour not in seen:
            queue.append(neighbour)
print(visits, "visits for", len(graph), "nodes")
```
```output
11 visits for 7 nodes
```

B was put in the queue by all five, because it was only marked when its turn came. In a large graph, this explodes. Mark a node when you **put it in** the queue.

### Nodes without neighbours

`graph["F"]` gives a `KeyError` if F was never added as a key. Give every node an entry, also if it has no neighbours, or use `graph.get(node, [])`.

## Exercises

::: exercise make-graph "From pairs to a graph"
Write `make_graph(pairs)`. It gets pairs of names that know each other, and returns a dictionary with, for each name, a **sorted list** of everyone they know. Connections go both ways. A pair may occur twice.

```starter
def make_graph(pairs):
    return {}

print(make_graph([("Ana", "Bo"), ("Bo", "Cleo")]))
```
hint: Use sets while you're building, so that doubles disappear.
hint: For each pair `a, b`, add `b` to the set of `a`, and `a` to the set of `b`.
```solution
from collections import defaultdict

def make_graph(pairs):
    graph = defaultdict(set)
    for a, b in pairs:
        graph[a].add(b)
        graph[b].add(a)
    return {name: sorted(others) for name, others in graph.items()}

print(make_graph([("Ana", "Bo"), ("Bo", "Cleo")]))
```

```tests
# Both ways
_g = make_graph([("Ana", "Bo"), ("Bo", "Cleo")])
assert _g == {"Ana": ["Bo"], "Bo": ["Ana", "Cleo"], "Cleo": ["Bo"]}, f"I got {_g}."
# Doubles, also the other way around
assert make_graph([("b", "a"), ("a", "b"), ("b", "a")]) == {"a": ["b"], "b": ["a"]}, "Each name should be in a list only once."
assert make_graph([]) == {}
```
```wrong
def make_graph(pairs):
    graph = {}
    for a, b in pairs:
        graph.setdefault(a, []).append(b)
        graph.setdefault(b, []).append(a)
    return graph
```
:::

::: exercise steps-away "How many steps?"
Write `distance(graph, start, goal)`. It returns the smallest number of steps from `start` to `goal`, or `None` if you can't get there.

```starter
def distance(graph, start, goal):
    return 1 if goal in graph[start] else None

graph = {"A": ["B", "C"], "B": ["A", "D"], "C": ["A"], "D": ["B"], "X": []}
print(distance(graph, "A", "D"))
```
hint: Breadth-first, with a dictionary `steps` instead of a set: `steps[neighbour] = steps[node] + 1`.
```solution
from collections import deque

def distance(graph, start, goal):
    steps = {start: 0}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        if node == goal:
            return steps[node]
        for neighbour in graph[node]:
            if neighbour not in steps:
                steps[neighbour] = steps[node] + 1
                queue.append(neighbour)
    return None

graph = {"A": ["B", "C"], "B": ["A", "D"], "C": ["A"], "D": ["B"], "X": []}
print(distance(graph, "A", "D"))
```

```tests
_g = {"A": ["B", "C"], "B": ["A", "D"], "C": ["A"], "D": ["B"], "X": []}
# Two steps, and none
assert distance(_g, "A", "D") == 2 and distance(_g, "A", "A") == 0, f"A to D gives {distance(_g, 'A', 'D')}, and A to A {distance(_g, 'A', 'A')}."
# Can't get there
assert distance(_g, "A", "X") is None, "There's no way to X."
# A detour comes first in the list, and the short way second
_h = {"S": ["1", "G2"], "1": ["2"], "2": ["3"], "3": ["G"], "G2": ["G"], "G": []}
assert distance(_h, "S", "G") == 2, f"There's a way with 2 steps, but I got {distance(_h, 'S', 'G')}."
```
```wrong
def distance(graph, start, goal, seen=()):
    if start == goal:
        return 0
    for neighbour in graph[start]:
        if neighbour not in seen:
            rest = distance(graph, neighbour, goal, (*seen, start))
            if rest is not None:
                return rest + 1
    return None
```
:::

::: exercise flood-fill "Fill the area"
In a drawing program, you click on a cell with the paint bucket. All the connected cells of the same colour change. Write `fill(grid, row, column, colour)`. `grid` is a list of lists. Only cells above, below, left and right count as connected. Change the grid itself.

```starter
def fill(grid, row, column, colour):
    grid[row][column] = colour

picture = [list("..x"), list(".xx"), list("x..")]
fill(picture, 0, 0, "o")
for line in picture:
    print("".join(line))
```
hint: Remember the old colour first. Visit only cells that still have it.
hint: What happens if the new colour is the same as the old one? Then there's nothing to do.
```solution
def fill(grid, row, column, colour):
    old = grid[row][column]
    if old == colour:
        return
    todo = [(row, column)]
    while todo:
        r, c = todo.pop()
        if 0 <= r < len(grid) and 0 <= c < len(grid[0]) and grid[r][c] == old:
            grid[r][c] = colour
            todo += [(r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)]

picture = [list("..x"), list(".xx"), list("x..")]
fill(picture, 0, 0, "o")
for line in picture:
    print("".join(line))
```
The new colour does the job of `seen`: a painted cell isn't visited again.

```tests
def _run(lines, *args):
    grid = [list(line) for line in lines]
    fill(grid, *args)
    return ["".join(line) for line in grid]
# Three connected cells
assert _run(["..x", ".xx", "x.."], 0, 0, "o") == ["oox", "oxx", "x.."], f"I got {_run(['..x', '.xx', 'x..'], 0, 0, 'o')}."
# Diagonal doesn't count
assert _run(["ab", "ba"], 0, 0, "z") == ["zb", "ba"], "Cells that only touch at a corner aren't connected."
# The same colour
import sys as _sys
assert _run(["aa", "aa"], 0, 0, "a") == ["aa", "aa"]
# A large area
assert _run(["." * 60] * 60, 30, 30, "#") == ["#" * 60] * 60
```
```wrong
def fill(grid, row, column, colour):
    old = grid[row][column]
    for r in range(len(grid)):
        for c in range(len(grid[0])):
            if grid[r][c] == old:
                grid[r][c] = colour
```
:::

## Quiz

```quiz
? You want the route with the fewest stops. What do you use?
+ Breadth-first :: It reaches everything in order of distance.
- Depth-first :: That finds a route, but maybe a very long one.
- Sorting :: There's nothing to sort yet.

? In the code for breadth-first, you change `popleft()` into `pop()`. What do you get?
- An error :: Both exist for a `deque`.
+ Depth-first :: Now the newest goes first, so you go on instead of across.
- The same order :: The queue has become a stack.

? Why do you need a set of nodes that you've seen?
- To count them :: That's handy too, but it isn't the reason.
+ In a graph you can walk in circles, and then it never ends :: In a tree, that can't happen.
- A graph can only have unique names :: It keeps you from visiting the same one twice.
```
