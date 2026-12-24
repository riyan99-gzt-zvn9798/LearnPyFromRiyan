---
id: 12.1
title: Number guessing game
summary: The computer thinks of a number, and you find it. Your first complete game.
before: loops, conditions and functions (module 2)
related: 2.4, 2.6, 2.7, 7.9, 8.2, 12.3
source: GE057 | Invent Your Own Computer Games with Python | Al Sweigart | Chapter 3: Guess the Number | https://inventwithpython.com/invent4thed/chapter3.html
source: GE129 | The Big Book of Small Python Projects | Al Sweigart | Guess the Number | https://inventwithpython.com/bigbookpython/project31.html
---

## What you'll make

```still "This is how it goes"
I'm thinking of a number from 1 to 100. You have 7 tries.
Your guess: 50
too high
Your guess: twenty
Type a whole number from 1 to 100.
Your guess: 20
too low, but close
Your guess: 22
Right! You needed 3 tries.
```

It's a small program, but everything of a real one is in it: chance, a loop, choices, and people who type something silly.

You build it in three steps. Each step is a function, and the checks tell you if it works. In step 2, you'll find the solution of step 1 already filled in, so you can go on even if you got stuck.

## Step by step

### Step 1: how far off is it?

The heart of the game is a function that compares two numbers. It doesn't print anything, and it doesn't ask anything. That makes it easy to test.

::: exercise guess-hint "The hint"
Write `hint(secret, guess)`. It returns `right`, `too low` or `too high`. If the guess is wrong, but not more than 3 away, `, but close` comes behind it.

```starter
def hint(secret, guess):
    return "right"

print(hint(22, 20))
```
hint: First decide about too low or too high, and keep that text in a variable.
hint: `abs(secret - guess)` is how far it's away.
```solution
def hint(secret, guess):
    if guess == secret:
        return "right"
    if guess < secret:
        text = "too low"
    else:
        text = "too high"
    if abs(secret - guess) <= 3:
        text += ", but close"
    return text

print(hint(22, 20))
```

```tests
# Right
assert hint(22, 22) == "right", f"For the right guess I got {hint(22, 22)!r}."
# Far away
assert hint(22, 5) == "too low" and hint(22, 90) == "too high", f"For 5 and 90 I got {hint(22, 5)!r} and {hint(22, 90)!r}."
# Close
assert hint(22, 20) == "too low, but close" and hint(22, 25) == "too high, but close", f"For 20 and 25 I got {hint(22, 20)!r} and {hint(22, 25)!r}."
# Just not close
assert hint(22, 18) == "too low" and hint(22, 26) == "too high", "4 away isn't close any more."
```
```wrong
def hint(secret, guess):
    if guess == secret:
        return "right"
    if abs(secret - guess) <= 3:
        return "close"
    return "too low" if guess < secret else "too high"
```
:::

### Step 2: ask until it's a good answer

People type `twenty`, or `500`, or nothing at all. `int("twenty")` stops your program with an error. So look first, and only then convert.

::: exercise guess-ask "Ask for a number"
Write `ask(low, high)`. It asks `Your guess: `. If the answer is a whole number from `low` to `high`, it returns that number as an `int`. Otherwise it prints `Type a whole number from 1 to 100.` (with the right numbers), and asks again.

```starter
def ask(low, high):
    return int(input("Your guess: "))

print(ask(1, 100))
```
```input
twenty
500
42
```
hint: `while True:` with a `return` as soon as the answer is good.
hint: `text.isdecimal()` is `True` if there are only digits in it. Spaces around it go away with `strip()`.
```solution
def ask(low, high):
    while True:
        text = input("Your guess: ").strip()
        if text.isdecimal() and low <= int(text) <= high:
            return int(text)
        print(f"Type a whole number from {low} to {high}.")

print(ask(1, 100))
```

```tests
import builtins as _b, contextlib as _c, io as _io
def _type(*answers):
    """Calls ask with these answers. Returns (result, what it printed)."""
    _left = list(answers)
    def _input(prompt=""):
        assert _left, "Your function asks again, although the last answer was fine."
        return _left.pop(0)
    _old, _b.input, _seen = _b.input, _input, _io.StringIO()
    try:
        with _c.redirect_stdout(_seen):
            return ask(1, 100), _seen.getvalue()
    finally:
        _b.input = _old
# A good answer
assert _type("42") == (42, ""), f"For '42' I got {_type('42')[0]!r}."
# The limits
assert _type("1")[0] == 1 and _type("100")[0] == 100, "1 and 100 are both allowed."
# Letters, nothing, and numbers outside
_r = _type("twenty", "", "0", "101", "7")
assert _r[0] == 7, f"After some wrong answers, I typed 7, and got {_r[0]!r}."
assert _r[1].count("Type a whole number from 1 to 100.") == 4, "After each wrong answer, it should say what it wants."
# Below zero, and with a dot
assert _type("-5", "3.5", " 8 ")[0] == 8, "-5 and 3.5 are wrong. Spaces around a number don't matter."
```
```wrong
def ask(low, high):
    text = input("Your guess: ")
    while not text.isdecimal():
        print(f"Type a whole number from {low} to {high}.")
        text = input("Your guess: ")
    return int(text)
```
:::

### Step 3: the game

Now put them together. The number that you look for comes in from outside, as an argument. So you can test the game with a number that you know.

::: exercise guess-play "One game"
Write `play(secret, tries)`. It asks for a guess from 1 to 100, and prints the hint. If the guess is right, it prints `Right! You needed 3 tries.` and returns that number. If all tries are used up, it prints `No more tries. It was 22.` and returns 0. Say `1 try` if it was only one.

```starter
def hint(secret, guess):
    if guess == secret:
        return "right"
    text = "too low" if guess < secret else "too high"
    return text + ", but close" if abs(secret - guess) <= 3 else text

def ask(low, high):
    while True:
        text = input("Your guess: ").strip()
        if text.isdecimal() and low <= int(text) <= high:
            return int(text)
        print(f"Type a whole number from {low} to {high}.")

def play(secret, tries):
    guess = ask(1, 100)
    print(hint(secret, guess))

play(22, 7)
```
```input
50
20
22
```
hint: `for number in range(1, tries + 1):` counts the tries for you.
hint: With `return` in the loop, the game stops right away. What comes below the loop only runs if nobody guessed it.
```solution
def hint(secret, guess):
    if guess == secret:
        return "right"
    text = "too low" if guess < secret else "too high"
    return text + ", but close" if abs(secret - guess) <= 3 else text

def ask(low, high):
    while True:
        text = input("Your guess: ").strip()
        if text.isdecimal() and low <= int(text) <= high:
            return int(text)
        print(f"Type a whole number from {low} to {high}.")

def play(secret, tries):
    for number in range(1, tries + 1):
        guess = ask(1, 100)
        if guess == secret:
            print(f"Right! You needed {number} {'try' if number == 1 else 'tries'}.")
            return number
        print(hint(secret, guess))
    print(f"No more tries. It was {secret}.")
    return 0

play(22, 7)
```

```tests
import builtins as _b, contextlib as _c, io as _io
def _game(secret, tries, *answers):
    _left = [str(a) for a in answers]
    def _input(prompt=""):
        assert _left, "The game goes on, although it should be over."
        return _left.pop(0)
    _old, _b.input, _seen = _b.input, _input, _io.StringIO()
    try:
        with _c.redirect_stdout(_seen):
            _r = play(secret, tries)
        return _r, _seen.getvalue().splitlines()
    finally:
        _b.input = _old
# A normal game
_r, _l = _game(22, 7, 50, 20, 22)
assert _r == 3, f"The third guess was right, so it should return 3, not {_r!r}."
assert _l == ["too high", "too low, but close", "Right! You needed 3 tries."], f"It printed {_l}."
# Right the first time
_r, _l = _game(8, 7, 8)
assert _r == 1 and _l == ["Right! You needed 1 try."], f"With the first guess right, it returned {_r!r} and printed {_l}."
# No more tries
_r, _l = _game(22, 2, 50, 60)
assert _r == 0 and _l[-1] == "No more tries. It was 22.", f"After two wrong guesses with 2 tries, it returned {_r!r} and printed {_l}."
# Right with the last try
assert _game(22, 2, 50, 22)[0] == 2, "The last try counts, too."
# Silly answers aren't tries
assert _game(22, 2, 50, "x", 22)[0] == 2, "An answer that isn't a number shouldn't cost a try."
```
```wrong
def hint(secret, guess):
    if guess == secret:
        return "right"
    text = "too low" if guess < secret else "too high"
    return text + ", but close" if abs(secret - guess) <= 3 else text

def ask(low, high):
    while True:
        text = input("Your guess: ").strip()
        if text.isdecimal() and low <= int(text) <= high:
            return int(text)
        print(f"Type a whole number from {low} to {high}.")

def play(secret, tries):
    number = 1
    guess = ask(1, 100)
    while guess != secret and number < tries:
        print(hint(secret, guess))
        guess = ask(1, 100)
        number += 1
    print(f"Right! You needed {number} tries.")
    return number
```
:::

## The whole program

Type your guesses in the Input box, one on each line. Or copy the program to your own computer, where it's more fun: there you see each hint before you guess again.

```python "Guess the number"
import random


def hint(secret, guess):
    """Compares a guess with the secret number, and says what's wrong with it."""
    if guess == secret:
        return "right"
    text = "too low" if guess < secret else "too high"
    return text + ", but close" if abs(secret - guess) <= 3 else text


def ask(low, high):
    """Keeps asking until someone types a whole number from low to high."""
    while True:
        text = input("Your guess: ").strip()
        if text.isdecimal() and low <= int(text) <= high:
            return int(text)
        print(f"Type a whole number from {low} to {high}.")


def play(secret, tries):
    """One game. Returns the number of tries, or 0 if the player lost."""
    for number in range(1, tries + 1):
        guess = ask(1, 100)
        if guess == secret:
            print(f"Right! You needed {number} {'try' if number == 1 else 'tries'}.")
            return number
        print(hint(secret, guess))
    print(f"No more tries. It was {secret}.")
    return 0


random.seed(5)          # always the same number. Take this line away for a real game
TRIES = 7
print(f"I'm thinking of a number from 1 to 100. You have {TRIES} tries.")
play(random.randint(1, 100), TRIES)
```
```output
I'm thinking of a number from 1 to 100. You have 7 tries.
Your guess: 50
too low
Your guess: 75
too low
Your guess: hello
Type a whole number from 1 to 100.
Your guess: 82
too high, but close
Your guess: 79
too low, but close
Your guess: 80
Right! You needed 5 tries.
```
```input
50
75
hello
82
79
80
```

## Go further

- After a game, ask if the player wants to play again. Count the games, and show the average number of tries.
- With the right plan, 7 tries are always enough. Why? [[8.2|Lesson 8.2]] tells you.
- Turn it round: you think of a number, and the computer guesses. You answer with `low`, `high` or `right`.
- Write real tests for `hint` with pytest ([[7.9|lesson 7.9]]).
