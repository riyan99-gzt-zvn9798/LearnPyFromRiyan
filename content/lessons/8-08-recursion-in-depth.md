---
id: 8.8
title: Recursion in depth and backtracking
summary: Try something, and if it doesn't work out, take it back and try the next.
before: recursion (lesson 2.12), stacks (lesson 8.5) and generators (lesson 6.2)
related: 2.12, 6.3, 8.4, 8.9, 8.13
source: GE138 | The Recursive Book of Recursion | Al Sweigart | chapters 4 and 6, Backtracking and Tree Traversal Algorithms, and Permutations and Combinations | https://inventwithpython.com/recursion/chapter4.html
source: GE093 | Python documentation | Python Software Foundation | library, itertools.permutations | https://docs.python.org/3/library/itertools.html#itertools.permutations
---

## What it is and when to use it

In [[2.12|lesson 2.12]], a function called itself to solve a smaller version of the same problem. Now for problems where you have to **choose**, and you don't know beforehand which choice is right.

Think of a maze. At each corner you pick a way. If it leads to a dead end, you walk back to the last corner and try another one. That's **backtracking**: choose, go on, and if it doesn't work, take the choice back.

You'd use it for puzzles (sudoku, mazes, crosswords), for timetables, for all the ways to combine something, and for "is there any solution at all?".

It tries everything if it has to, so it can get slow: with 10 choices and 10 steps, there are ten thousand million possibilities. The art is to see early that a road leads nowhere.

## The syntax

Nearly all backtracking looks like this:

```syntax
def solve(state):
    if is_finished(state):
        return True
    for choice in possible_choices(state):
        make(choice, state)
        if solve(state):
            return True
        undo(choice, state)
    return False
---
if is_finished(state): :: The base case: a solution has been found.
for choice in possible_choices(state): :: Only the choices that are allowed. The fewer, the faster.
make(choice, state) :: Try it.
if solve(state): :: Solve the rest, by calling itself.
undo(choice, state) :: It didn't work. Put everything back as it was.
return False :: All choices were tried. Whoever called this has to choose something else.
```

## See it happen

Find the way from the top left to `E`. Dark cells are walls.

```picture "A maze, with a wrong turn"
maze = [". . # .", "# . . .", ". . # #", "# . # E", ". . . ."]
maze = [row.split() for row in maze]
path = []

def walk(r, c):
    if not (0 <= r < 5 and 0 <= c < 4) or maze[r][c] in "#x":
        return False
    path.append((r, c))
    if maze[r][c] == "E":
        return True
    maze[r][c] = "x"
    for dr, dc in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
        if walk(r + dr, c + dc):
            return True
    path.pop()
    return False

walk(0, 0)
---
def draw(line, v, stack):
    maze, path = stack[0].get("maze"), stack[0].get("path")
    last = path[-1] if path else None
    if not (line == 8 and last in [(0, 0), (1, 1), (0, 3), (2, 1), (4, 1), (3, 3)] or line == 15 and last in [(1, 3), (1, 1)]):
        return None
    spots = [(r, c) for r in range(5) for c in range(4)]
    walls = [s for s in spots if maze[s[0]][s[1]] == "#"]
    dead = [s for s in spots if maze[s[0]][s[1]] == "x" and s not in path]
    rows = [["E" if s == "E" else "" for s in r] for r in maze]
    return grid(rows, size=34, **{"c": walls, "bad": dead, "good": path, "now": [last]})
---
- We begin at the top left. The green cells are the path so far, and yellow is where we are.
- At each cell, we first try right, then down, left and up. To the right is a wall here, so we went down.
- Right, right, and up. This is a dead end: nothing but walls, and cells where we've been.
- So we take a step back. The red cell won't be tried again.
- And two more. Here there's still another way.
- Down this time.
- And two more down. Here we can go to the right again.
- And there's `E`. The path that's left is the solution.
```

## Examples

### All orders

```python "Permutations"
def orders(items):
    if not items:
        yield []
        return
    for i, first in enumerate(items):
        for rest in orders(items[:i] + items[i + 1:]):
            yield [first, *rest]

for order in orders(["tea", "cake", "pie"]):
    print(order)
print(len(list(orders(list("abcde")))), "orders for five things")
```
```output
['tea', 'cake', 'pie']
['tea', 'pie', 'cake']
['cake', 'tea', 'pie']
['cake', 'pie', 'tea']
['pie', 'tea', 'cake']
['pie', 'cake', 'tea']
120 orders for five things
```

Choose who goes first, and put all the orders of the rest behind it. `itertools.permutations` does it faster. But now you can add rules of your own.

### All subsets

```python "Take it, or leave it"
def subsets(items):
    if not items:
        return [[]]
    rest = subsets(items[1:])
    return rest + [[items[0], *chosen] for chosen in rest]

print(subsets(["a", "b", "c"]))

def best_load(boxes, limit):
    """The heaviest load that fits."""
    return max((chosen for chosen in subsets(boxes) if sum(chosen) <= limit), key=sum)

print(best_load([7, 5, 4, 3], 13))
```
```output
[[], ['c'], ['b'], ['b', 'c'], ['a'], ['a', 'c'], ['a', 'b'], ['a', 'b', 'c']]
[5, 4, 3]
```

For each item there are two choices, so `n` items have `2ⁿ` subsets. With 20 items that's a million. With 40, a million million. [[8.13|Lesson 8.13]] has a smarter way for the last problem.

### Eight queens, the small version

```python "Stop as soon as it can't work"
def queens(size):
    """Places for queens on a board, so that none attacks another. One per row."""
    placed = []                     # placed[row] = column
    tried = 0

    def safe(row, column):
        return all(column != c and abs(column - c) != row - r for r, c in enumerate(placed))

    def place(row):
        nonlocal tried
        if row == size:
            return True
        for column in range(size):
            tried += 1
            if safe(row, column):
                placed.append(column)
                if place(row + 1):
                    return True
                placed.pop()
        return False

    place(0)
    return placed, tried

columns, tried = queens(6)
for column in columns:
    print(" ".join("Q" if c == column else "." for c in range(6)))
print(tried, "squares tried, of the", 6 ** 6, "ways to put one in every row")
```
```output
. Q . . . .
. . . Q . .
. . . . . Q
Q . . . . .
. . Q . . .
. . . . Q .
171 squares tried, of the 46656 ways to put one in every row
```

`safe` is what makes it fast. As soon as two queens attack each other, all the boards that start like this are skipped.

### A realistic one: sudoku

```python "Solve a sudoku"
PUZZLE = """
53..7....
6..195...
.98....6.
8...6...3
4..8.3..1
7...2...6
.6....28.
...419..5
....8..79
""".split()

def solve(board):
    best = None
    for r in range(9):
        for c in range(9):
            if board[r][c] == ".":
                options = allowed(board, r, c)
                if best is None or len(options) < len(best[2]):
                    best = (r, c, options)
    if best is None:
        return True                              # no empty cell left
    r, c, options = best
    for digit in options:
        board[r][c] = digit
        if solve(board):
            return True
        board[r][c] = "."
    return False

def allowed(board, r, c):
    box_r, box_c = r // 3 * 3, c // 3 * 3
    used = set(board[r]) | {board[i][c] for i in range(9)}
    used |= {board[i][j] for i in range(box_r, box_r + 3) for j in range(box_c, box_c + 3)}
    return set("123456789") - used

board = [list(line) for line in PUZZLE]
print(solve(board))
for r, line in enumerate(board):
    print("".join(line[:3]), "".join(line[3:6]), "".join(line[6:]))
```
```output
True
534 678 912
672 195 348
198 342 567
859 761 423
426 853 791
713 924 856
961 537 284
287 419 635
345 286 179
```

The trick is to always take the cell with the **fewest** possibilities. If there's only one digit that fits, there's nothing to choose. For most puzzles, it hardly ever has to go back.

> **Try this:** count how often `solve` is called. And how often if you simply take the first empty cell?

## Common mistakes

### Not undoing the choice

```python wrong "Old choices are left behind"
def pairs(items, chosen=[]):
    if len(chosen) == 2:
        print(chosen)
        return
    for item in items:
        chosen.append(item)
        pairs(items, chosen)

try:
    pairs(["a", "b"])
except RecursionError:
    print("it never gets back")
```
```output
['a', 'a']
it never gets back
```

After the call, there must be a `chosen.pop()`. Or make a new list each time: `pairs(items, chosen + [item])`. That's a bit slower, and you can't forget anything.

### Storing a list that still changes

```python wrong "Nothing but empty lists"
found = []

def subsets(items, chosen):
    found.append(chosen)
    for i, item in enumerate(items):
        chosen.append(item)
        subsets(items[i + 1:], chosen)
        chosen.pop()

subsets(["a", "b"], [])
print(found)
```
```output
[[], [], [], []]
```

All of these are one and the same list, which was emptied in the end. Store a copy: `found.append(list(chosen))`.

### Too deep

Python stops after about a thousand calls inside each other. If the depth depends on the amount of data, use a loop with a stack of your own ([[8.5|lesson 8.5]]). For puzzles, the depth is small, and you won't have this problem.

## Exercises

::: exercise dice-sum "All throws that add up"
Write `throws(dice, total)`. It returns a list with all the throws of that many dice that add up to `total`, as lists. The order counts: `[1, 2]` and `[2, 1]` are different.

```starter
def throws(dice, total):
    return []

print(throws(2, 4))
```
hint: With 0 dice, there's one throw (`[]`) if the total is 0, and otherwise none.
hint: For each first throw from 1 to 6, put it in front of all the results of `throws(dice - 1, total - first)`.
```solution
def throws(dice, total):
    if dice == 0:
        return [[]] if total == 0 else []
    result = []
    for first in range(1, 7):
        for rest in throws(dice - 1, total - first):
            result.append([first, *rest])
    return result

print(throws(2, 4))
```

```tests
# Two dice
assert sorted(throws(2, 4)) == [[1, 3], [2, 2], [3, 1]], f"I got {throws(2, 4)}."
# How many there are
assert len(throws(2, 7)) == 6 and len(throws(3, 10)) == 27, f"For 3 dice and 10 I got {len(throws(3, 10))} throws, and there are 27."
# Impossible
assert throws(2, 13) == [] and throws(2, 1) == [], "With 2 dice, you can't throw 13 or 1."
```
```wrong
def throws(dice, total):
    if dice == 1:
        return [[total]]
    return [[first, *rest] for first in range(1, 7) for rest in throws(dice - 1, total - first)]
```
:::

::: exercise change-coins "Can you pay it exactly?"
You have the coins in the list `coins`, and each one can be used **once**. Write `pay(coins, amount)`. It returns a list of coins that make exactly that amount, or `None` if it's impossible.

```starter
def pay(coins, amount):
    chosen = []
    for coin in sorted(coins, reverse=True):
        if sum(chosen) + coin <= amount:
            chosen.append(coin)
    return chosen if sum(chosen) == amount else None

print(pay([5, 4, 3], 7))
```
hint: Always taking the largest coin that fits doesn't work here: 5 leaves 2, and there's no 2.
hint: For the first coin there are two choices: with it (`pay(coins[1:], amount - coins[0])`) or without it.
```solution
def pay(coins, amount):
    if amount == 0:
        return []
    if not coins or amount < 0:
        return None
    first, *rest = coins
    with_it = pay(rest, amount - first)
    if with_it is not None:
        return [first, *with_it]
    return pay(rest, amount)

print(pay([5, 4, 3], 7))
```

```tests
def _good(coins, amount):
    got = pay(coins, amount)
    if got is None:
        return False
    left = list(coins)
    for coin in got:
        assert coin in left, f"pay({coins}, {amount}) gives {got}, but {coin} isn't there that often."
        left.remove(coin)
    return sum(got) == amount
# Possible
assert _good([5, 4, 3], 7), f"pay([5, 4, 3], 7) gives {pay([5, 4, 3], 7)}."
assert _good([10, 7, 7, 1], 14) and _good([2, 2, 2, 5], 9), "14 is 7 + 7, and 9 is 5 + 2 + 2."
# Nothing to pay
assert pay([5], 0) == []
# Impossible
assert pay([5, 4], 7) is None and pay([], 3) is None and pay([3], 6) is None, "You can use every coin only once."
```
```wrong
def pay(coins, amount):
    if amount == 0:
        return []
    for coin in coins:
        if coin <= amount:
            rest = pay(coins, amount - coin)
            if rest is not None:
                return [coin, *rest]
    return None
```
:::

::: exercise word-board "Is the word on the board?"
Write `on_board(board, word)`. `board` is a list of strings. The letters of the word must be next to each other, horizontally or vertically, and you can use each cell only once.

```starter
def on_board(board, word):
    return all(letter in "".join(board) for letter in word)

print(on_board(["tea", "dcb"], "teacb"))
```
hint: Write an inner function `walk(r, c, i)`: is `word[i:]` there, starting at this cell?
hint: Keep a set of the cells you're using. Add the cell before you go on, and take it out if it didn't work.
```solution
def on_board(board, word):
    used = set()

    def walk(r, c, i):
        if not (0 <= r < len(board) and 0 <= c < len(board[0])):
            return False
        if (r, c) in used or board[r][c] != word[i]:
            return False
        if i == len(word) - 1:
            return True
        used.add((r, c))
        for dr, dc in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
            if walk(r + dr, c + dc, i + 1):
                return True
        used.remove((r, c))
        return False

    return any(walk(r, c, 0) for r in range(len(board)) for c in range(len(board[0])))

print(on_board(["tea", "dcb"], "teacb"))
```

```tests
_b = ["tea", "dcb"]
# On the board
assert on_board(_b, "tea") and on_board(_b, "tdcb") and on_board(_b, "aec"), "tea, tdcb and aec are on the board."
# t-e-a-b-c goes around the corner
assert on_board(_b, "teabcd"), "teabcd goes around the corner."
# Not next to each other
assert not on_board(_b, "tab") and not on_board(_b, "tcb"), "In 'tab', the t and the a aren't next to each other."
# Each cell only once
assert not on_board(["ab", "cd"], "aba"), "For 'aba' you'd need the same a twice."
# Going back is needed here
assert on_board(["aab", "axx"], "aaab"), "'aaab' is there, but the first way you try is a dead end."
```
```wrong
def on_board(board, word):
    used = set()

    def walk(r, c, i):
        if not (0 <= r < len(board) and 0 <= c < len(board[0])):
            return False
        if (r, c) in used or board[r][c] != word[i]:
            return False
        if i == len(word) - 1:
            return True
        used.add((r, c))
        return any(walk(r + dr, c + dc, i + 1) for dr, dc in [(0, 1), (1, 0), (0, -1), (-1, 0)])

    return any(walk(r, c, 0) for r in range(len(board)) for c in range(len(board[0])))
```
:::

## Quiz

```quiz
? What does "backtracking" mean?
- Reading the error message from the bottom up :: That's a traceback.
+ Taking back a choice that led nowhere, and trying the next one :: Like walking back to the last corner in a maze.
- Going through a list backwards :: That's `reversed`.

? How many orders are there for 5 different things?
- 25 :: That's 5 × 5.
+ 120 :: 5 × 4 × 3 × 2 × 1.
- 32 :: That's the number of subsets: 2 × 2 × 2 × 2 × 2.

? What makes backtracking fast enough?
- A faster computer :: One more choice, and the gain is gone.
+ Seeing early that a choice can't work :: Then you skip everything that would have come after it.
- Using a list instead of recursion :: That doesn't make fewer possibilities.
```
