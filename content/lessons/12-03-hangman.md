---
id: 12.3
title: Hangman
summary: Guess the word letter by letter, before the flower has lost its petals.
before: strings (module 1), loops (module 2) and sets (lesson 3.7)
related: 1.6, 3.7, 3.9, 12.1, 12.4
source: GE057 | Invent Your Own Computer Games with Python | Al Sweigart | Chapter 7: Designing Hangman with Flowcharts | https://inventwithpython.com/invent4thed/chapter7.html
source: GE129 | The Big Book of Small Python Projects | Al Sweigart | Hangman & Guillotine | https://inventwithpython.com/bigbookpython/project34.html
---

## What you'll make

```still "This is how it goes"
@ @ @ @ @ @    _ _ _ _ _ _
A letter: e
@ @ @ @ @ @    _ e _ _ e _
A letter: a
@ @ @ @ @      _ e _ _ e _    wrong: a
A letter: e
You've already tried e.
```

You know the game. In our version, nobody gets hanged: a flower has six petals, and each wrong letter costs one.

The nice thing about this game: everything you need to know fits in two values, the word and the **set** of letters that were tried. All the rest you can work out from those. How many petals are left? What does the word look like? Is it over? If you keep as little as possible, it can't get out of step.

## Step by step

### Step 1: show the word

::: exercise hangman-mask "Hide the letters"
Write `mask(word, tried)`. `tried` is a set of letters. It returns the word with a space between the letters, and with `_` in place of every letter that hasn't been tried. Signs that aren't letters, such as `-`, are always shown. Capitals don't matter for guessing, but the word keeps its own.

```starter
def mask(word, tried):
    return word

print(mask("pepper", {"e"}))
```
hint: `" ".join(...)` with a part for each letter.
hint: A letter is shown if `letter.lower() in tried or not letter.isalpha()`.
```solution
def mask(word, tried):
    return " ".join(letter if letter.lower() in tried or not letter.isalpha() else "_" for letter in word)

print(mask("pepper", {"e"}))
```

```tests
# Nothing yet
assert mask("pepper", set()) == "_ _ _ _ _ _", f"Without any letters I got {mask('pepper', set())!r}."
# Some letters
assert mask("pepper", {"e"}) == "_ e _ _ e _" and mask("pepper", {"p", "z"}) == "p _ p p _ _", f"With e I got {mask('pepper', {'e'})!r}."
# Capitals
assert mask("Rome", {"r", "e"}) == "R _ _ e", f"With r and e, Rome should be 'R _ _ e', not {mask('Rome', {'r', 'e'})!r}."
# Signs that aren't letters
assert mask("T-shirt 2", {"t"}) == "T - _ _ _ _ t   2", f"The - and the 2 are always shown. I got {mask('T-shirt 2', {'t'})!r}."
```
```wrong
def mask(word, tried):
    return " ".join(letter if letter in tried else "_" for letter in word)
```
:::

### Step 2: how is it going?

::: exercise hangman-state "Won, lost, or go on?"
Write two functions. `wrong_letters(word, tried)` returns a sorted list with the letters that were tried but aren't in the word. `state(word, tried, petals)` returns `"won"` if all letters of the word have been found, `"lost"` if there are at least as many wrong letters as petals, and otherwise `"go on"`.

```starter
def wrong_letters(word, tried):
    return []

def state(word, tried, petals):
    return "go on"

print(wrong_letters("pepper", {"e", "a"}), state("pepper", {"e", "a"}, 6))
```
hint: `set(word.lower())` are the letters of the word. With sets, `tried - letters` is what was wrong.
hint: The needed letters are only the real letters: `{letter for letter in word.lower() if letter.isalpha()}`. Won means that they're all in `tried`: `needed <= tried`.
```solution
def needed(word):
    return {letter for letter in word.lower() if letter.isalpha()}

def wrong_letters(word, tried):
    return sorted(tried - needed(word))

def state(word, tried, petals):
    if needed(word) <= tried:
        return "won"
    if len(wrong_letters(word, tried)) >= petals:
        return "lost"
    return "go on"

print(wrong_letters("pepper", {"e", "a"}), state("pepper", {"e", "a"}, 6))
```

```tests
# Wrong letters, in order
assert wrong_letters("pepper", {"z", "e", "a"}) == ["a", "z"], f"I got {wrong_letters('pepper', {'z', 'e', 'a'})}."
assert wrong_letters("Rome", {"r"}) == [], "r is in Rome, only with a capital."
# Go on
assert state("pepper", {"e", "a"}, 6) == "go on" and state("pepper", set(), 6) == "go on"
# Won
assert state("pepper", {"p", "e", "r", "x"}, 6) == "won", "All letters of pepper were found."
assert state("T-shirt", {"t", "s", "h", "i", "r"}, 6) == "won", "Nobody has to guess the -."
# Lost
assert state("pepper", set("abcdfg"), 6) == "lost" and state("pepper", set("abcdf"), 6) == "go on", "With 6 petals, it's over after 6 wrong letters, and not after 5."
# The sets don't change
_t = {"a"}
state("pepper", _t, 6); wrong_letters("pepper", _t)
assert _t == {"a"}
```
```wrong
def wrong_letters(word, tried):
    return sorted(tried - set(word))

def state(word, tried, petals):
    if set(word) <= tried:
        return "won"
    if len(wrong_letters(word, tried)) > petals:
        return "lost"
    return "go on"
```
:::

### Step 3: one turn

::: exercise hangman-turn "Check what was typed"
Write `check(text, tried)`. It says what's wrong with a guess, or returns an empty text if it's fine. If it isn't exactly one letter, the answer is `Type one letter.` If the letter has been tried already, it's `You've already tried e.` Spaces around it and capitals don't matter.

```starter
def check(text, tried):
    return ""

print(check("e", {"e"}))
```
hint: First `letter = text.strip().lower()`.
hint: `len(letter) != 1 or not letter.isalpha()`
```solution
def check(text, tried):
    letter = text.strip().lower()
    if len(letter) != 1 or not letter.isalpha():
        return "Type one letter."
    if letter in tried:
        return f"You've already tried {letter}."
    return ""

print(check("e", {"e"}))
```

```tests
# A good letter
assert check("a", {"e"}) == "" and check(" B ", {"e"}) == "", "a and ' B ' are both fine."
# Not one letter
for _t in ["", "ab", "7", "?", "  "]:
    assert check(_t, set()) == "Type one letter.", f"For {_t!r} I got {check(_t, set())!r}."
# Already tried
assert check("e", {"e"}) == "You've already tried e.", f"I got {check('e', {'e'})!r}."
assert check("E ", {"e"}) == "You've already tried e.", f"A capital E is the same letter. I got {check('E ', {'e'})!r}."
```
```wrong
def check(text, tried):
    if len(text) != 1:
        return "Type one letter."
    if text in tried:
        return f"You've already tried {text}."
    return ""
```
:::

## The whole program

```python "Pick the right letters"
import random

WORDS = "pepper bicycle umbrella T-shirt library jazz oxygen sandwich".split()
PETALS = 6


def needed(word):
    """The letters that the player has to find."""
    return {letter for letter in word.lower() if letter.isalpha()}


def mask(word, tried):
    return " ".join(letter if letter.lower() in tried or not letter.isalpha() else "_" for letter in word)


def wrong_letters(word, tried):
    return sorted(tried - needed(word))


def state(word, tried, petals):
    if needed(word) <= tried:
        return "won"
    if len(wrong_letters(word, tried)) >= petals:
        return "lost"
    return "go on"


def check(text, tried):
    """What's wrong with this guess? An empty text if it's fine."""
    letter = text.strip().lower()
    if len(letter) != 1 or not letter.isalpha():
        return "Type one letter."
    if letter in tried:
        return f"You've already tried {letter}."
    return ""


def show(word, tried):
    wrong = wrong_letters(word, tried)
    flower = " ".join("@" * (PETALS - len(wrong)))
    line = f"{flower:14} {mask(word, tried)}"
    print(line + (f"    wrong: {' '.join(wrong)}" if wrong else ""))


def play(word):
    tried = set()
    while state(word, tried, PETALS) == "go on":
        show(word, tried)
        text = input("A letter: ")
        problem = check(text, tried)
        if problem:
            print(problem)
        else:
            tried.add(text.strip().lower())
    if state(word, tried, PETALS) == "won":
        print(f"{mask(word, tried)}   You found it!")
    else:
        print(f"The flower is bare. The word was {word}.")


random.seed(2)          # always the same word. Take this line away for a real game
play(random.choice(WORDS))
```
```output
@ @ @ @ @ @    _ _ _ _ _ _
A letter: e
@ @ @ @ @ @    _ e _ _ e _
A letter: a
@ @ @ @ @      _ e _ _ e _    wrong: a
A letter: E
You've already tried e.
@ @ @ @ @      _ e _ _ e _    wrong: a
A letter: r
@ @ @ @ @      _ e _ _ e r    wrong: a
A letter: i
@ @ @ @        _ e _ _ e r    wrong: a i
A letter: p
p e p p e r   You found it!
```
```input
e
a
E
r
i
p
```

`flower:14` keeps the word in the same place, however many petals there are.

## Go further

- Draw a real flower, or a snowman that melts.
- Read the words from a file ([[4.3|lesson 4.3]]), and let the player choose how long the word is.
- Let the player guess the whole word at once. If it's wrong, it costs two petals.
- Which letters should you try first? Count how often each letter is in your list of words, with a dictionary ([[3.5|lesson 3.5]]).
