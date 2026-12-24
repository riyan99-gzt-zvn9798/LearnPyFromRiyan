---
id: 12.4
title: Quiz game
summary: Questions in random order, answers that don't have to be spelled perfectly, and a score at the end.
before: lists, dictionaries and nested data (module 3)
related: 3.5, 3.8, 4.7, 5.10, 11.1, 12.3
source: GE081 | Practice Python Projects | Sundeep Agarwal | Multiple choice questions | https://learnbyexample.github.io/practice_python_projects/mcq/multiple_choice_questions.html
---

## What you'll make

```still "This is how it goes"
1. Which planet is the largest?
   a) Mars   b) Jupiter   c) Venus
   > b
   Right!
2. What is the capital of Portugal?
   > lisbon.
   Right!
...
You had 5 of 6 right.
space      2 of 2
geography  3 of 4   practise: Which river flows through Cairo?
```

There are two kinds of questions: with choices, and with an answer that you type yourself. All the questions are in a list of dictionaries. If you want a quiz about something else, you only change that list, and not the program. That's the most important idea of this project: **keep data and code apart**.

## Step by step

### Step 1: a fair judge

Is `lisbon.` right? For a person, of course it is. For Python, `"lisbon." == "Lisbon"` is `False`.

One new string method will help you: `text.removeprefix("the ")` takes off those letters if the text begins with them, and otherwise does nothing.

::: exercise quiz-same "Almost the same is good enough"
Write `is_right(typed, answers)`. `answers` is a list of all the good answers. Capitals, spaces around it or doubled, and the signs `. , ! ? ' -` don't matter. And `the` at the beginning may be left out, or added.

```starter
def is_right(typed, answers):
    return typed in answers

print(is_right("lisbon.", ["Lisbon", "Lisboa"]))
```
hint: Write a function `simple(text)` that makes the simplest form of a text. Use it on both sides.
hint: Leave out the signs with a comprehension and `join`. `" ".join(text.split())` makes single spaces of all spaces.
```solution
def simple(text):
    text = "".join(sign for sign in text.lower() if sign not in ".,!?'-")
    return " ".join(text.split()).removeprefix("the ")

def is_right(typed, answers):
    return simple(typed) in [simple(answer) for answer in answers]

print(is_right("lisbon.", ["Lisbon", "Lisboa"]))
```

```tests
# Exactly the same, and another good answer
assert is_right("Lisbon", ["Lisbon", "Lisboa"]) and is_right("Lisboa", ["Lisbon", "Lisboa"])
# Capitals, spaces and signs
assert is_right("  lisbon. ", ["Lisbon"]) and is_right("NEW   york", ["New York"]) and is_right("coca cola", ["Coca Cola!"]), "Capitals, spaces and signs shouldn't matter."
# With or without "the"
assert is_right("The Nile", ["Nile"]) and is_right("nile", ["the Nile"]), "'the' at the beginning may be there or not."
assert is_right("theatre", ["Theatre"]) and not is_right("atre", ["theatre"]), "Only take off the word 'the', and not the first letters of 'theatre'."
# Wrong
assert not is_right("Madrid", ["Lisbon", "Lisboa"]) and not is_right("", ["Lisbon"]), "Madrid and an empty answer are wrong."
assert is_right("dont know", ["don't know"])
# The answer is always True or False
assert is_right("x", ["y"]) is False
```
```wrong
def is_right(typed, answers):
    return typed.strip().lower().strip(".,!?") in [answer.lower() for answer in answers]
```
:::

### Step 2: mix up the choices

If the right answer always came first, the quiz would be easy. So the choices are shuffled. But then you have to know which letter belongs to the right one.

The function gets its chance from outside, as `rng`. That's a `random.Random(1)`: it can do all that the module `random` can, but with the same number it always makes the same choices. So you can test it.

::: exercise quiz-choices "Letters for the choices"
Write `choices(question, rng)`. A question has `"answer"` and a list `"wrong"`. Put them all in one list, shuffle it with `rng.shuffle(...)`, and return two things: a dictionary with the letters and texts, such as `{"a": "Mars", "b": "Jupiter"}`, and the letter of the right answer. The question itself doesn't change.

```starter
import random

def choices(question, rng):
    return {"a": question["answer"]}, "a"

question = {"text": "Which planet is the largest?", "answer": "Jupiter", "wrong": ["Mars", "Venus"]}
print(choices(question, random.Random(1)))
```
hint: `[question["answer"], *question["wrong"]]` makes a new list.
hint: `dict(zip("abcdefgh", texts))` gives each text a letter.
```solution
import random

def choices(question, rng):
    texts = [question["answer"], *question["wrong"]]
    rng.shuffle(texts)
    letters = dict(zip("abcdefgh", texts))
    right = [letter for letter, text in letters.items() if text == question["answer"]][0]
    return letters, right

question = {"text": "Which planet is the largest?", "answer": "Jupiter", "wrong": ["Mars", "Venus"]}
print(choices(question, random.Random(1)))
```

```tests
_q = {"text": "?", "answer": "Jupiter", "wrong": ["Mars", "Venus", "Earth"]}
_results = [choices(_q, random.Random(_n)) for _n in range(40)]
# All the choices are there, with a, b, c, d
for _letters, _right in _results:
    assert list(_letters) == ["a", "b", "c", "d"] and sorted(_letters.values()) == ["Earth", "Jupiter", "Mars", "Venus"], f"I got {_letters}."
# The letter is right
assert all(_letters[_right] == "Jupiter" for _letters, _right in _results), "The letter doesn't belong to the right answer."
# It's really shuffled
assert {_right for _, _right in _results} == set("abcd"), "The right answer should be in a different place each time."
# The question stays the same
assert _q == {"text": "?", "answer": "Jupiter", "wrong": ["Mars", "Venus", "Earth"]}, "Your function changed the question."
# With the same rng, the same order
assert choices(_q, random.Random(3)) == choices(_q, random.Random(3)), "Use rng.shuffle, and not random.shuffle."
```
```wrong
import random

def choices(question, rng):
    texts = question["wrong"]
    texts.append(question["answer"])
    rng.shuffle(texts)
    letters = dict(zip("abcdefgh", texts))
    return letters, "abcdefgh"[texts.index(question["answer"])]
```
:::

### Step 3: the report

::: exercise quiz-report "What do you have to practise?"
During the quiz, you keep a list of `(topic, text, right)`: the topic, the question, and `True` or `False`. Write `report(results)`, which returns a list of lines. The first is `You had 2 of 3 right.` Then there's a line for each topic, in the order in which they first came: `space: 1 of 2, practise: Which planet is the largest?`. With more wrong questions, they're separated by ` / `. Without wrong ones, the line ends after the numbers.

```starter
def report(results):
    return [f"You had {len(results)} of {len(results)} right."]

results = [("space", "Which planet is the largest?", False), ("rivers", "Which river flows through Cairo?", True), ("space", "What's the closest star?", True)]
for line in report(results):
    print(line)
```
hint: First make a dictionary with a list of `(text, right)` for each topic. `topics.setdefault(topic, [])` gives you the list of that topic, and makes an empty one first if there isn't any.
hint: `True` counts as 1, so `sum(right for text, right in answers)` counts the right ones.
```solution
def report(results):
    topics = {}
    for topic, text, right in results:
        topics.setdefault(topic, []).append((text, right))
    lines = [f"You had {sum(right for topic, text, right in results)} of {len(results)} right."]
    for topic, answers in topics.items():
        line = f"{topic}: {sum(right for text, right in answers)} of {len(answers)}"
        wrong = [text for text, right in answers if not right]
        if wrong:
            line += ", practise: " + " / ".join(wrong)
        lines.append(line)
    return lines

results = [("space", "Which planet is the largest?", False), ("rivers", "Which river flows through Cairo?", True), ("space", "What's the closest star?", True)]
for line in report(results):
    print(line)
```

```tests
_r = [("space", "A?", False), ("rivers", "B?", True), ("space", "C?", True), ("space", "D?", False)]
_l = report(_r)
# The total
assert _l[0] == "You had 2 of 4 right.", f"The first line is {_l[0]!r}."
# Per topic, in order
assert len(_l) == 3 and _l[1].startswith("space: 1 of 3") and _l[2].startswith("rivers: 1 of 1"), f"The lines are {_l}."
# What to practise
assert _l[1] == "space: 1 of 3, practise: A? / D?", f"The line for space is {_l[1]!r}."
assert _l[2] == "rivers: 1 of 1", f"If all is right, there's nothing to practise. I got {_l[2]!r}."
# Nothing asked
assert report([]) == ["You had 0 of 0 right."]
```
```wrong
def report(results):
    lines = [f"You had {sum(r for t, q, r in results)} of {len(results)} right."]
    for topic in sorted({t for t, q, r in results}):
        answers = [(q, r) for t, q, r in results if t == topic]
        wrong = [q for q, r in answers if not r]
        lines.append(f"{topic}: {len(answers) - len(wrong)} of {len(answers)}, practise: {' / '.join(wrong)}")
    return lines
```
:::

## The whole program

```python "Six questions"
import random

QUESTIONS = [
    {"topic": "space", "text": "Which planet is the largest?", "answer": "Jupiter", "wrong": ["Mars", "Venus"]},
    {"topic": "space", "text": "Which star is closest to us?", "answer": "the Sun", "wrong": ["Sirius", "the Pole Star"]},
    {"topic": "geography", "text": "What is the capital of Portugal?", "answers": ["Lisbon", "Lisboa"]},
    {"topic": "geography", "text": "Which river flows through Cairo?", "answers": ["Nile"]},
    {"topic": "geography", "text": "On which continent is Chile?", "answer": "South America", "wrong": ["Africa", "Asia"]},
    {"topic": "geography", "text": "Which country has the most people?", "answers": ["India"]},
]


def simple(text):
    """The simplest form of an answer, to compare with."""
    text = "".join(sign for sign in text.lower() if sign not in ".,!?'-")
    return " ".join(text.split()).removeprefix("the ")


def is_right(typed, answers):
    return simple(typed) in [simple(answer) for answer in answers]


def choices(question, rng):
    """The choices with a letter each, and the letter of the right one."""
    texts = [question["answer"], *question["wrong"]]
    rng.shuffle(texts)
    letters = dict(zip("abcdefgh", texts))
    right = [letter for letter, text in letters.items() if text == question["answer"]][0]
    return letters, right


def ask(question, rng):
    """Asks one question. Returns True if the answer is right."""
    if "wrong" in question:
        letters, right = choices(question, rng)
        print("   " + "   ".join(f"{letter}) {text}" for letter, text in letters.items()))
        good, answers = letters[right], [right, letters[right]]      # typing the word is fine, too
    else:
        good, answers = question["answers"][0], question["answers"]
    if is_right(input("   > "), answers):
        print("   Right!")
        return True
    print(f"   No, it's {good}.")
    return False


def report(results):
    topics = {}
    for topic, text, right in results:
        topics.setdefault(topic, []).append((text, right))
    lines = [f"You had {sum(right for topic, text, right in results)} of {len(results)} right."]
    for topic, answers in topics.items():
        line = f"{topic}: {sum(right for text, right in answers)} of {len(answers)}"
        wrong = [text for text, right in answers if not right]
        if wrong:
            line += ", practise: " + " / ".join(wrong)
        lines.append(line)
    return lines


rng = random.Random(4)          # take the 4 away for another order each time
results = []
for number, question in enumerate(rng.sample(QUESTIONS, len(QUESTIONS)), start=1):
    print(f"{number}. {question['text']}")
    results.append((question["topic"], question["text"], ask(question, rng)))
print()
print("\n".join(report(results)))
```
```output
1. Which star is closest to us?
   a) Sirius   b) the Pole Star   c) the Sun
   > c
   Right!
2. What is the capital of Portugal?
   > lisbon.
   Right!
3. Which planet is the largest?
   a) Mars   b) Venus   c) Jupiter
   > Jupiter
   Right!
4. On which continent is Chile?
   a) South America   b) Asia   c) Africa
   > a
   Right!
5. Which country has the most people?
   > china
   No, it's India.
6. Which river flows through Cairo?
   > The Nile
   Right!

You had 5 of 6 right.
space: 2 of 2
geography: 3 of 4, practise: Which country has the most people?
```
```input
c
lisbon.
Jupiter
a
china
The Nile
```

## Go further

- Put the questions in a JSON file ([[4.7|lesson 4.7]]). Then a friend can write a quiz without knowing Python.
- At the end, ask the wrong ones once more, until all of them are right.
- Accept a small typing mistake, such as `Lisbonn`. [[how-to/find-similar-words|This page]] shows how.
- Make classes of the two kinds of questions, with a method `ask` each ([[5.13|lesson 5.13]]). Then you don't need the `if "wrong" in question` any more.
- Give it a window with [[11.1|Tkinter]].
