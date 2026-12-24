---
id: 12.12
title: Maze maker and solver
summary: Make a new maze each time, and let the computer find the shortest way out.
before: stacks and queues (lesson 8.5), backtracking (lesson 8.8) and graphs (lesson 8.11)
related: 8.5, 8.8, 8.11, 8.12, 11.2, 11.5
source: GE129 | The Big Book of Small Python Projects | Al Sweigart | Maze Runner 2D | https://inventwithpython.com/bigbookpython/project44.html
source: GE083 | Problem Solving with Algorithms and Data Structures using Python | Bradley N. Miller and David L. Ranum | 4.11 Exploring a Maze | https://runestone.academy/ns/books/published/pythonds3/Recursion/ExploringaMaze.html
---

## What you'll make

```still "A new one each time"
#############
#S#   #     #
# # # # ### #
# # #   #   #
# ##### # # #
#     # # # #
##### ### # #
#         #E#
#############
```

There are two halves, and each is an algorithm that you already know:

- **Making** is digging. You walk through solid rock, always to a random neighbour where you haven't been yet. If you're stuck, you go back to the last place where there was still something to dig. That's backtracking, with a **stack**.
- **Solving** is flooding. You pour water in at the start. After one step it's in all neighbours, after two in theirs. When it reaches the end, you know the shortest way. That's a **queue**.

The maze consists of rooms, in rows and columns: `(0, 0)`, `(0, 1)` and so on. Between two rooms that are next to each other, there's a wall or an opening.

## Step by step

### Step 1: dig

::: exercise maze-dig "Openings between rooms"
Write `dig(rows, columns, rng)`. A room is a tuple `(row, column)`. Return a set with the openings. An opening is a `frozenset` with the two rooms that it connects. Begin in room `(0, 0)`. As long as the stack isn't empty: look at the room on top. If it has neighbours where you haven't been, choose one with `rng.choice`, make an opening, and put it on the stack. If not, take the room off.

```starter
import random

def dig(rows, columns, rng):
    return set()

print(len(dig(3, 4, random.Random(1))))
```
hint: The neighbours of `(row, column)` are one step up, down, left and right, as long as they're inside.
hint: Keep a set with all the rooms where you've been.
```solution
import random

def neighbours(room, rows, columns):
    row, column = room
    for next_room in [(row - 1, column), (row + 1, column), (row, column - 1), (row, column + 1)]:
        if 0 <= next_room[0] < rows and 0 <= next_room[1] < columns:
            yield next_room

def dig(rows, columns, rng):
    stack, seen, openings = [(0, 0)], {(0, 0)}, set()
    while stack:
        here = stack[-1]
        new = [room for room in neighbours(here, rows, columns) if room not in seen]
        if not new:
            stack.pop()
            continue
        there = rng.choice(new)
        openings.add(frozenset([here, there]))
        seen.add(there)
        stack.append(there)
    return openings

print(len(dig(3, 4, random.Random(1))))
```

```tests
def _reached(openings):
    _seen, _todo = {(0, 0)}, [(0, 0)]
    while _todo:
        _h = _todo.pop()
        for _o in openings:
            if _h in _o:
                (_t,) = _o - {_h}
                if _t not in _seen: _seen.add(_t); _todo.append(_t)
    return _seen
_m = dig(5, 7, random.Random(3))
# Openings between neighbours
assert all(isinstance(_o, frozenset) and len(_o) == 2 for _o in _m), "Each opening should be a frozenset with two rooms."
assert all(sum(abs(_x - _y) for _x, _y in zip(*_o)) == 1 for _o in _m), "An opening should connect two rooms that are next to each other."
# Every room can be reached
assert len(_reached(_m)) == 35, f"You can reach {len(_reached(_m))} of the 35 rooms."
assert all(0 <= _r < 5 and 0 <= _c < 7 for _o in _m for _r, _c in _o), "Some rooms are outside the maze."
# No detours: exactly one way between two rooms
assert len(_m) == 34, f"With 35 rooms there should be 34 openings, and there are {len(_m)}. With more, there are two ways to the same room."
# Another number, another maze
assert dig(5, 7, random.Random(3)) == _m and dig(5, 7, random.Random(4)) != _m, "Use rng.choice, so that the same number gives the same maze."
# A very large one
assert len(dig(60, 60, random.Random(1))) == 3599 and dig(1, 1, random.Random(1)) == set()
```
```wrong
import random

def dig(rows, columns, rng):
    openings = set()
    for row in range(rows):
        for column in range(columns):
            if row + 1 < rows and rng.random() < 0.5:
                openings.add(frozenset([(row, column), (row + 1, column)]))
            if column + 1 < columns and rng.random() < 0.5:
                openings.add(frozenset([(row, column), (row, column + 1)]))
    return openings
```
:::

### Step 2: the shortest way

```picture "Water in a maze"
---
from collections import deque
world = ["S.#....", "#.#.##.", "....#..", ".##.#.#", ".#....E"]
rows, cols = 5, 7
start, end = (0, 0), (4, 6)
far, queue, steps = {start: 0}, deque([start]), []
def show(way=(), new=()):
    cells = [["#" if world[r][c] == "#" else far.get((r, c), "E" if (r, c) == end else "") for c in range(cols)] for r in range(rows)]
    walls = [(r, c) for r in range(rows) for c in range(cols) if world[r][c] == "#"]
    return grid(cells, wait=[p for p in far if p not in new and p not in way], dim=walls, now=list(new), good=list(way))
came = {start: None}
steps.append(show(new=[start]))
level = 0
while end not in far:
    new = []
    for spot in [p for p, d in far.items() if d == level]:
        for dr, dc in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
            n = spot[0] + dr, spot[1] + dc
            if 0 <= n[0] < rows and 0 <= n[1] < cols and world[n[0]][n[1]] != "#" and n not in far:
                far[n] = level + 1
                came[n] = spot
                new.append(n)
    level += 1
    if level in (1, 2, 4, 6, 8) or end in far:
        steps.append(show(new=new))
way = [end]
while came[way[-1]]:
    way.append(came[way[-1]])
steps.append(show(way=way))
---
- The water comes in at the start. The number says how many steps it took to get there.
- After one step, it's in the only room that you can go to.
- After two steps.
- After four steps. From the 3, it went to the left and to the right at the same time.
- After six steps, there are three arms. The one at the bottom left is a dead end. That doesn't matter: the others just go on.
- After eight steps.
- After ten steps, the water reaches the exit. There can't be a shorter way, because then the water would have been here earlier.
- Now walk back: from the 10 to the 9 next to it, then to an 8, and so on. For that, you remember for each room where the water came from.
```

::: exercise maze-solve "Follow the water"
Write `solve(openings, start, end)`. It returns the shortest way as a list of rooms, from the start to the end. If there's no way, it returns `None`. Work with a queue, and remember for each room from which room you came. In the end, you walk back from the end to the start.

```starter
from collections import deque

def solve(openings, start, end):
    return None

openings = {frozenset([(0, 0), (0, 1)]), frozenset([(0, 1), (1, 1)])}
print(solve(openings, (0, 0), (1, 1)))
```
hint: First make a dictionary with the neighbours of each room out of the openings.
hint: `came_from = {start: None}` is also the list of rooms where you've been.
```solution
from collections import defaultdict, deque

def solve(openings, start, end):
    next_to = defaultdict(list)
    for a, b in openings:
        next_to[a].append(b)
        next_to[b].append(a)
    came_from, queue = {start: None}, deque([start])
    while queue:
        room = queue.popleft()
        if room == end:
            break
        for other in next_to[room]:
            if other not in came_from:
                came_from[other] = room
                queue.append(other)
    if end not in came_from:
        return None
    way = [end]
    while way[-1] != start:
        way.append(came_from[way[-1]])
    return way[::-1]

openings = {frozenset([(0, 0), (0, 1)]), frozenset([(0, 1), (1, 1)])}
print(solve(openings, (0, 0), (1, 1)))
```

```tests
_o = lambda *pairs: {frozenset(_p) for _p in pairs}
# A simple way
_m = _o([(0, 0), (0, 1)], [(0, 1), (1, 1)], [(1, 1), (1, 0)])
assert solve(_m, (0, 0), (1, 0)) == [(0, 0), (0, 1), (1, 1), (1, 0)], f"I got {solve(_m, (0, 0), (1, 0))}."
# The other way round, and staying where you are
assert solve(_m, (1, 0), (0, 1)) == [(1, 0), (1, 1), (0, 1)] and solve(_m, (0, 0), (0, 0)) == [(0, 0)]
# No way
assert solve(_m, (0, 0), (5, 5)) is None and solve(set(), (0, 0), (0, 1)) is None, "If you can't get there, return None."
# Two ways: take the shortest
_ring = _o(*[[(0, _i), (0, _i + 1)] for _i in range(6)], [(0, 6), (1, 6)], [(0, 0), (1, 0)], *[[(1, _i), (1, _i + 1)] for _i in range(6)])
assert len(solve(_ring, (0, 0), (1, 1))) == 3, f"There's a way with 3 rooms, but I got one with {len(solve(_ring, (0, 0), (1, 1)))}. Use a queue, and not a stack."
assert len(solve(_ring, (0, 0), (0, 2))) == 3, f"In the other direction, there's a way with 3 rooms as well. I got one with {len(solve(_ring, (0, 0), (0, 2)))}."
# A large one, quickly
_big = {frozenset([(_r, _c), (_r, _c + 1)]) for _r in range(90) for _c in range(90)} | {frozenset([(_r, _c), (_r + 1, _c)]) for _r in range(90) for _c in range(90)}
assert len(solve(_big, (0, 0), (90, 89))) == 180, "In a large field without walls, the way to the other side is 180 rooms long."
```
```wrong
def solve(openings, start, end):
    next_to = {}
    for a, b in openings:
        next_to.setdefault(a, []).append(b)
        next_to.setdefault(b, []).append(a)
    stack = [[start]]
    seen = {start}
    while stack:
        way = stack.pop()
        if way[-1] == end:
            return way
        for other in sorted(next_to.get(way[-1], [])):
            if other not in seen:
                seen.add(other)
                stack.append(way + [other])
    return None
```
:::

### Step 3: draw it

::: exercise maze-draw "Walls and openings"
Write `draw(openings, rows, columns, marks)`. It returns the maze as text. The picture has `2 * rows + 1` lines of `2 * columns + 1` signs. Room `(row, column)` is on line `2 * row + 1`, at place `2 * column + 1`. The opening between two rooms is exactly between them. Everything else is `#`. `marks` is a dictionary with a sign for some rooms, such as `{(0, 0): "S"}`. The other rooms are spaces.

```starter
def draw(openings, rows, columns, marks):
    return "#" * (2 * columns + 1)

print(draw({frozenset([(0, 0), (0, 1)])}, 1, 2, {(0, 0): "S", (0, 1): "E"}))
```
hint: Begin with a list of lists full of `#`. Then the rooms, then the openings.
hint: The place between `(r1, c1)` and `(r2, c2)` is line `r1 + r2 + 1`, place `c1 + c2 + 1`.
```solution
def draw(openings, rows, columns, marks):
    signs = [["#"] * (2 * columns + 1) for _ in range(2 * rows + 1)]
    for row in range(rows):
        for column in range(columns):
            signs[2 * row + 1][2 * column + 1] = marks.get((row, column), " ")
    for (r1, c1), (r2, c2) in openings:
        signs[r1 + r2 + 1][c1 + c2 + 1] = " "
    return "\n".join("".join(line) for line in signs)

print(draw({frozenset([(0, 0), (0, 1)])}, 1, 2, {(0, 0): "S", (0, 1): "E"}))
```

```tests
_o = lambda *pairs: {frozenset(_p) for _p in pairs}
# One row
assert draw(_o([(0, 0), (0, 1)]), 1, 2, {(0, 0): "S", (0, 1): "E"}) == "#####\n#S E#\n#####", f"I got:\n{draw(_o([(0, 0), (0, 1)]), 1, 2, {(0, 0): 'S', (0, 1): 'E'})}"
# Without openings
assert draw(set(), 2, 2, {}) == "#####\n# # #\n#####\n# # #\n#####", f"Two by two rooms without openings gave:\n{draw(set(), 2, 2, {})}"
# An opening downwards
assert draw(_o([(0, 1), (1, 1)]), 2, 2, {(1, 0): "."}) == "#####\n# # #\n### #\n#.# #\n#####", f"With one opening on the right I got:\n{draw(_o([(0, 1), (1, 1)]), 2, 2, {(1, 0): '.'})}"
# Three by five
_l = draw(set(), 3, 5, {}).split("\n")
assert len(_l) == 7 and all(len(_x) == 11 for _x in _l)
```
```wrong
def draw(openings, rows, columns, marks):
    signs = [["#"] * (2 * columns + 1)] * (2 * rows + 1)
    for row in range(rows):
        for column in range(columns):
            signs[2 * row + 1][2 * column + 1] = marks.get((row, column), " ")
    for (r1, c1), (r2, c2) in openings:
        signs[r1 + r2 + 1][c1 + c2 + 1] = " "
    return "\n".join("".join(line) for line in signs)
```
:::

## The whole program

```python "Dig, solve and draw"
import random
from collections import defaultdict, deque


def neighbours(room, rows, columns):
    row, column = room
    for next_room in [(row - 1, column), (row + 1, column), (row, column - 1), (row, column + 1)]:
        if 0 <= next_room[0] < rows and 0 <= next_room[1] < columns:
            yield next_room


def dig(rows, columns, rng):
    """The openings between rooms. There's exactly one way from each room to each other one."""
    stack, seen, openings = [(0, 0)], {(0, 0)}, set()
    while stack:
        here = stack[-1]
        new = [room for room in neighbours(here, rows, columns) if room not in seen]
        if not new:
            stack.pop()                     # stuck: go back one room
            continue
        there = rng.choice(new)
        openings.add(frozenset([here, there]))
        seen.add(there)
        stack.append(there)
    return openings


def solve(openings, start, end):
    """The shortest way as a list of rooms, or None."""
    next_to = defaultdict(list)
    for a, b in openings:
        next_to[a].append(b)
        next_to[b].append(a)
    came_from, queue = {start: None}, deque([start])
    while queue and end not in came_from:
        room = queue.popleft()
        for other in next_to[room]:
            if other not in came_from:
                came_from[other] = room
                queue.append(other)
    if end not in came_from:
        return None
    way = [end]
    while way[-1] != start:
        way.append(came_from[way[-1]])
    return way[::-1]


def draw(openings, rows, columns, marks):
    signs = [["#"] * (2 * columns + 1) for _ in range(2 * rows + 1)]
    for row in range(rows):
        for column in range(columns):
            signs[2 * row + 1][2 * column + 1] = marks.get((row, column), " ")
    for (r1, c1), (r2, c2) in openings:
        signs[r1 + r2 + 1][c1 + c2 + 1] = " "
    return "\n".join("".join(line) for line in signs)


ROWS, COLUMNS = 7, 17
maze = dig(ROWS, COLUMNS, random.Random(12))          # another number, another maze
start, end = (0, 0), (ROWS - 1, COLUMNS - 1)
print(draw(maze, ROWS, COLUMNS, {start: "S", end: "E"}))

way = solve(maze, start, end)
print(f"\nThe way out has {len(way) - 1} steps:\n")
print(draw(maze, ROWS, COLUMNS, dict.fromkeys(way, ".") | {start: "S", end: "E"}))
```
```output
###################################
#S      #                   #     #
####### # # ### ########### ### # #
#   #   # #   # #         # #   # #
# ### ####### ### ####### # # ### #
# #   #     #     #   #   #   #   #
# # ### ### # ##### ### ####### ###
#   #   # # # #     #   #       # #
# ### ### # # # # ### ### ####### #
# #   #   # #   # #   # #   #     #
# # # ### # ####### ### ### ##### #
# # #   # # #       #     #   #   #
# ##### # # # ####### # ##### # # #
#       #     #       #         #E#
###################################

The way out has 80 steps:

###################################
#S . . .#  . . . . . . . . .#  . .#
####### # # ### ########### ### # #
#   #. .# #. .# #. . . . .#.#. .#.#
# ### ####### ### ####### # # ### #
# #. .#. . .#. . .#   #. .#. .#. .#
# # ### ### # ##### ### ####### ###
#. .#. .# #.# #     #. .#. . . .# #
# ### ### # # # # ### ### ####### #
#.#  .#   #.#   # #. .# #. .#     #
# # # ### # ####### ### ### ##### #
#.# #. .# #.#. . . .#     #. .#. .#
# ##### # # # ####### # ##### # # #
#. . . .#  . .#       #      . .#E#
###################################
```

Did you notice that digging and solving are nearly the same? Take from the end of the list, and you go deep, with long winding corridors. Take from the front, and you go wide, and find the shortest way.

## Go further

- Take away twenty more walls at random. Then there are several ways, and the shortest one becomes more interesting.
- Walk through it yourself with the arrow keys, in [[11.2|Pygame]], or with typed commands.
- Make a picture with [[11.5|Pillow]], large enough to print, and give it to a child.
- Dig from a random place in the stack instead of always from the top. The maze looks quite different. Why?
- Read about A* ([[8.12|lesson 8.12]]), which finds the way without flooding everything.
