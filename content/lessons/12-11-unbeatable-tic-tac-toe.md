---
id: 12.11
title: Unbeatable tic-tac-toe
summary: A computer player that looks ahead to the end of every game. You can draw, but you can't win.
before: recursion (lesson 8.8), and remembering results (lesson 6.6 or 8.13)
related: 6.6, 8.1, 8.8, 8.9, 8.13, 11.2
source: GE057 | Invent Your Own Computer Games with Python | Al Sweigart | Chapter 10: Tic-Tac-Toe, and chapter 16: Reversegam AI Simulation | https://inventwithpython.com/invent4thed/chapter10.html
source: GE129 | The Big Book of Small Python Projects | Al Sweigart | Tic-Tac-Toe | https://inventwithpython.com/bigbookpython/project76.html
source: GE081 | Practice Python Projects | Sundeep Agarwal | Square Tic Tac Toe AI | https://learnbyexample.github.io/practice_python_projects/square_tic_tac_toe/square_tic_tac_toe_ai.html
---

## What you'll make

```still "This is how it goes"
 X | 2 | 3
---+---+---
 4 | O | 6
---+---+---
 7 | 8 | X
Your move: 3
```

You could teach the computer tricks: "take the middle first", "block two in a row". There's always one that you forget. This program doesn't know any tricks. For each move, it plays on to the end of the game in its head, in *all* possible ways, and then chooses the best.

That method is called **minimax**, and it's in every chess program. The idea: I choose what's best for me, but I know that you'll choose what's best for *you*.

## Step by step

The board is a string with 9 signs, from the top left to the bottom right: `"X...O...X"`. A dot is an empty place. A string can't change, so every move makes a new board, and nothing gets mixed up while the computer is thinking.

### Step 1: the rules

::: exercise ttt-rules "Who has won?"
Write two functions. `winner(board)` returns `"X"`, `"O"`, or `None` if nobody has three in a row. `moves(board)` returns a list with the places (0 to 8) where you can still go. If someone has won already, that's an empty list.

```starter
def winner(board):
    return None

def moves(board):
    return list(range(9))

print(winner("XXX.OO..."), moves("X...O...X"))
```
hint: Write down the 8 lines as tuples: three across, three down, two diagonal.
hint: A line is won if its three signs are the same, and not a dot.
```solution
LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]

def winner(board):
    for a, b, c in LINES:
        if board[a] != "." and board[a] == board[b] == board[c]:
            return board[a]
    return None

def moves(board):
    if winner(board):
        return []
    return [place for place in range(9) if board[place] == "."]

print(winner("XXX.OO..."), moves("X...O...X"))
```

```tests
# All eight lines, for both
for _l in [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]:
    for _p in "XO":
        _b = "".join(_p if _i in _l else "." for _i in range(9))
        assert winner(_b) == _p, f"{_p} has three in a row at {_l}, but I got {winner(_b)!r}."
# Nobody
assert winner(".........") is None and winner("XOXXOOOXX") is None, "Here, nobody has three in a row."
assert winner("XX.OO....") is None
# Where can you go?
assert moves("X...O...X") == [1, 2, 3, 5, 6, 7], f"I got {moves('X...O...X')}."
assert moves(".........") == list(range(9)) and moves("XOXXOOOXX") == []
# It's over
assert moves("XXX.OO...") == [], "X has won, so there are no more moves."
```
```wrong
LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]

def winner(board):
    for a, b, c in LINES:
        if board[a] == board[b] == board[c]:
            return board[a]
    return None

def moves(board):
    return [place for place in range(9) if board[place] == "."]
```
:::

### Step 2: look ahead

What is a board worth? If X has won: 1. If O has won: -1. If it's full: 0. And if the game isn't over yet? Then try each move, and look what *that* board is worth. X takes the highest, and O the lowest. The function calls itself, until every game has ended.

```picture "From the end back to the start"
---
top, middle, low = (140, 20), [(45, 95), (140, 95), (235, 95)], [(20, 170), (70, 170), (115, 170), (165, 170), (210, 170), (260, 170)]
values = [1, 0, 0, -1, 1, 1]
def show(known=0, choices=(), best="?", now=(), good=(), text=""):
    pic = Picture()
    for i, (x, y) in enumerate(middle):
        pic.line(*top, x, y, "good" if ("top", i) in good else "")
        for j in (2 * i, 2 * i + 1):
            pic.line(x, y, *low[j], "good" if j in good else "")
    pic.dot(*top, 17, best, "now" if "top" in now else "good" if best != "?" else "", "top")
    for i, (x, y) in enumerate(middle):
        pic.dot(x, y, 17, choices[i] if i < len(choices) else "?", "now" if i in now else "", f"m{i}")
    for j, (x, y) in enumerate(low):
        pic.dot(x, y, 15, values[j], "dim", f"l{j}")
    pic.text(0, 212, text, "dim")
    return pic
steps = [
    show(text="X moves, then O, then it's over"),
    show(choices=[0], now=[0], good=[1], text="O takes the lowest"),
    show(choices=[0, -1], now=[1], good=[1, 3], text="O takes the lowest"),
    show(choices=[0, -1, 1], now=[2], good=[1, 3, 4], text="both are 1, so it doesn't matter"),
    show(choices=[0, -1, 1], best=1, now=["top"], good=[1, 3, 4, ("top", 2)], text="X takes the highest"),
]
---
- At the top it's X's turn, with three possible moves. After each of those, O has two. Below, the games are over: 1 is a win for X, -1 for O, and 0 a draw.
- We begin at the bottom. After X's first move, O can choose between 1 and 0. O wants a low number, and takes 0. So this move is worth 0 for X.
- After the second move, O can win: -1. A bad idea, then.
- After the third move, X wins whatever O does.
- Now X can choose between 0, -1 and 1, and takes the highest. The whole board is worth 1, and the third move is the right one.
```

::: exercise ttt-value "What's this board worth?"
Write `value(board, player)`, where `player` is whose turn it is. It returns 1, 0 or -1, if both play as well as possible from here on.

```starter
LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]

def winner(board):
    return next((board[a] for a, b, c in LINES if board[a] != "." and board[a] == board[b] == board[c]), None)

def moves(board):
    return [] if winner(board) else [place for place in range(9) if board[place] == "."]

def play(board, place, player):
    return board[:place] + player + board[place + 1:]

def value(board, player):
    return 0

print(value("XX.OO....", "X"), value("XX.OO....", "O"))
```
hint: The simple cases first: somebody has won, or there are no moves left.
hint: `other = "O" if player == "X" else "X"`, and then the values of all next boards: `[value(play(board, place, player), other) for place in moves(board)]`.
hint: The whole game has half a million endings. Put `@cache` from `functools` above your function ([[6.6|lesson 6.6]]), and each board is only worked out once.
```solution
from functools import cache

LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]

def winner(board):
    return next((board[a] for a, b, c in LINES if board[a] != "." and board[a] == board[b] == board[c]), None)

def moves(board):
    return [] if winner(board) else [place for place in range(9) if board[place] == "."]

def play(board, place, player):
    return board[:place] + player + board[place + 1:]

@cache
def value(board, player):
    if winner(board):
        return 1 if winner(board) == "X" else -1
    if not moves(board):
        return 0
    other = "O" if player == "X" else "X"
    values = [value(play(board, place, player), other) for place in moves(board)]
    return max(values) if player == "X" else min(values)

print(value("XX.OO....", "X"), value("XX.OO....", "O"))
```

```tests
# It's over already
assert value("XXXOO....", "O") == 1 and value("OOOXX.X..", "X") == -1 and value("XOXXOOOXX", "X") == 0, "First look if the game is over."
# One move from winning
assert value("XX.OO....", "X") == 1 and value("XX.OO....", "O") == -1, f"Whoever's turn it is wins right away. I got {value('XX.OO....', 'X')} for X, and {value('XX.OO....', 'O')} for O."
# Two chances at once
assert value("X.X.O...X", "O") == 1, "X has two chances to win, and O can only block one of them."
# A clever start isn't enough
assert value("X...O....", "X") == 0, "After X in the corner and O in the middle, nobody can win any more."
# A mistake at the start
assert value("XO.......", "X") == 1, "After X in the corner and O next to it, X can always win."
# The whole game
assert value(".........", "X") == 0, f"If both play well, it's always a draw. I got {value('.........', 'X')}."
```
```wrong
from functools import cache

LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]

def winner(board):
    return next((board[a] for a, b, c in LINES if board[a] != "." and board[a] == board[b] == board[c]), None)

def moves(board):
    return [] if winner(board) else [place for place in range(9) if board[place] == "."]

def play(board, place, player):
    return board[:place] + player + board[place + 1:]

@cache
def value(board, player):
    if winner(board):
        return 1 if winner(board) == "X" else -1
    if not moves(board):
        return 0
    other = "O" if player == "X" else "X"
    return max(value(play(board, place, player), other) for place in moves(board))
```
:::

### Step 3: choose

::: exercise ttt-best "The best move"
Write `best_move(board, player)`, which returns the place with the best value for this player. If there are several, take the first one. `value` is there already.

```starter
from functools import cache

LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]

def winner(board):
    return next((board[a] for a, b, c in LINES if board[a] != "." and board[a] == board[b] == board[c]), None)

def moves(board):
    return [] if winner(board) else [place for place in range(9) if board[place] == "."]

def play(board, place, player):
    return board[:place] + player + board[place + 1:]

OTHER = {"X": "O", "O": "X"}

@cache
def value(board, player):
    if not moves(board):
        return {"X": 1, "O": -1, None: 0}[winner(board)]
    best = max if player == "X" else min
    return best(value(play(board, place, player), OTHER[player]) for place in moves(board))

def best_move(board, player):
    return moves(board)[0]

print(best_move("XX.OO....", "O"))
```
hint: `max(moves(board), key=...)` for X, and `min(...)` for O. Both take the first one if there are several.
hint: The key is the value of the board after that move, with the *other* player's turn.
```solution
from functools import cache

LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]

def winner(board):
    return next((board[a] for a, b, c in LINES if board[a] != "." and board[a] == board[b] == board[c]), None)

def moves(board):
    return [] if winner(board) else [place for place in range(9) if board[place] == "."]

def play(board, place, player):
    return board[:place] + player + board[place + 1:]

OTHER = {"X": "O", "O": "X"}

@cache
def value(board, player):
    if not moves(board):
        return {"X": 1, "O": -1, None: 0}[winner(board)]
    best = max if player == "X" else min
    return best(value(play(board, place, player), OTHER[player]) for place in moves(board))

def best_move(board, player):
    best = max if player == "X" else min
    return best(moves(board), key=lambda place: value(play(board, place, player), OTHER[player]))

print(best_move("XX.OO....", "O"))
```

```tests
import random as _r
# Win if you can
assert best_move("XX.OO....", "X") == 2 and best_move("XO.X.X.O.", "O") == 4, f"X should go to 2 in the first game, and O to 4 in the second. I got {best_move('XX.OO....', 'X')} and {best_move('XO.X.X.O.', 'O')}."
# Otherwise, block
assert best_move("XX..O....", "O") == 2, f"X is about to win at 2. O went to {best_move('XX..O....', 'O')}."
# After a corner, only the middle is good
assert best_move("X........", "O") == 4, f"After X in the corner, O must take the middle, and not {best_move('X........', 'O')}."
# It never loses against someone who plays at random
def _game(computer, seed):
    _rng, _b, _p = _r.Random(seed), ".........", "X"
    while moves(_b):
        _b = play(_b, best_move(_b, _p) if _p == computer else _rng.choice(moves(_b)), _p)
        _p = OTHER[_p]
    return winner(_b)
_results = [(_c, _game(_c, _s)) for _c in "XO" for _s in range(60)]
assert all(_w in (_c, None) for _c, _w in _results), "Your player lost a game."
assert sum(_w == _c for _c, _w in _results) > 60, "Your player should often win against someone who plays at random."
```
```wrong
from functools import cache

LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]

def winner(board):
    return next((board[a] for a, b, c in LINES if board[a] != "." and board[a] == board[b] == board[c]), None)

def moves(board):
    return [] if winner(board) else [place for place in range(9) if board[place] == "."]

def play(board, place, player):
    return board[:place] + player + board[place + 1:]

OTHER = {"X": "O", "O": "X"}

@cache
def value(board, player):
    if not moves(board):
        return {"X": 1, "O": -1, None: 0}[winner(board)]
    best = max if player == "X" else min
    return best(value(play(board, place, player), OTHER[player]) for place in moves(board))

def best_move(board, player):
    return max(moves(board), key=lambda place: value(play(board, place, player), player))
```
:::

## The whole program

You are X, and begin. Type the number of a place.

```python "Play against the computer"
from functools import cache

LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]
OTHER = {"X": "O", "O": "X"}


def winner(board):
    for a, b, c in LINES:
        if board[a] != "." and board[a] == board[b] == board[c]:
            return board[a]
    return None


def moves(board):
    """The places where you can still go. None, if the game is over."""
    return [] if winner(board) else [place for place in range(9) if board[place] == "."]


def play(board, place, player):
    return board[:place] + player + board[place + 1:]


@cache
def value(board, player):
    """1 if X will win, -1 if O will win, 0 for a draw, if both play as well as they can."""
    if not moves(board):
        return {"X": 1, "O": -1, None: 0}[winner(board)]
    best = max if player == "X" else min
    return best(value(play(board, place, player), OTHER[player]) for place in moves(board))


def best_move(board, player):
    best = max if player == "X" else min
    return best(moves(board), key=lambda place: value(play(board, place, player), OTHER[player]))


def show(board):
    signs = [str(place + 1) if sign == "." else sign for place, sign in enumerate(board)]
    rows = [f" {' | '.join(signs[row:row + 3])}" for row in (0, 3, 6)]
    print("\n---+---+---\n".join(rows))


def ask(board):
    while True:
        text = input("Your move: ").strip()
        if text.isdecimal() and int(text) - 1 in moves(board):
            return int(text) - 1
        print("Type the number of an empty place.")


board, player = "." * 9, "X"
while moves(board):
    if player == "X":
        show(board)
        board = play(board, ask(board), "X")
    else:
        place = best_move(board, "O")
        print(f"I go to {place + 1}.\n")
        board = play(board, place, "O")
    player = OTHER[player]

show(board)
print({"X": "You win. That can't be true!", "O": "I win.", None: "A draw. Well played."}[winner(board)])
print(f"(I've looked at {value.cache_info().currsize} different boards.)")
```
```output
 1 | 2 | 3
---+---+---
 4 | 5 | 6
---+---+---
 7 | 8 | 9
Your move: 1
I go to 5.

 X | 2 | 3
---+---+---
 4 | O | 6
---+---+---
 7 | 8 | 9
Your move: 5
Type the number of an empty place.
Your move: 9
I go to 2.

 X | O | 3
---+---+---
 4 | O | 6
---+---+---
 7 | 8 | X
Your move: 8
I go to 7.

 X | O | 3
---+---+---
 4 | O | 6
---+---+---
 O | X | X
Your move: 3
I go to 6.

 X | O | X
---+---+---
 4 | O | O
---+---+---
 O | X | X
Your move: 4
 X | O | X
---+---+---
 X | O | O
---+---+---
 O | X | X
A draw. Well played.
(I've looked at 1869 different boards.)
```
```input
1
5
9
8
3
4
```

Without `@cache`, it would look at more than half a million boards for the first move. Many games lead to the same board, only in a different order. With `@cache`, it's a few thousand.

## Go further

- It doesn't try to win *quickly*. Give a win in fewer moves a higher value, for instance `10 - number of moves`.
- Let the computer sometimes make a mistake, so that people like to play against it.
- Try "four in a row" on a larger board. There are far too many games to look at all of them. So stop after 5 moves, and estimate who's better off. That's how chess programs do it.
- Draw the board with [[11.2|Pygame]], and play with the mouse.
