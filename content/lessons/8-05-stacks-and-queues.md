---
id: 8.5
title: Stacks and queues
summary: Last in, first out, or first in, first out. Two simple ideas that are everywhere.
before: lists, classes (lesson 5.1) and `deque` (lesson 7.3)
related: 2.10, 5.7, 7.3, 8.8, 8.11
source: GE083 | Problem Solving with Algorithms and Data Structures using Python | Brad Miller and David Ranum | chapter 3, Basic Data Structures | https://runestone.academy/ns/books/published/pythonds3/BasicDS/BalancedSymbolsAGeneralCase.html
source: GE093 | Python documentation | Python Software Foundation | tutorial, sections 5.1.1 and 5.1.2 | https://docs.python.org/3/tutorial/datastructures.html#using-lists-as-stacks
---

## What it is and when to use it

A **stack** is like a pile of plates. You put one on top, and you take one from the top. The last one in is the first one out. The Undo button works like that, and the Back button of your browser. Python itself keeps the functions that are running on a stack ([[2.10|lesson 2.10]]).

A **queue** is a line at the bakery. Whoever comes first, is served first. Print jobs, messages and tasks that have to wait go in a queue.

They're both just lists on which you do fewer things. That's their strength: everybody who reads your code knows in which order things come out.

## The syntax

### A stack: use a list

```syntax
stack = []
stack.append("red")
top = stack[-1]
last = stack.pop()
---
stack.append("red") :: Put it on top.
stack[-1] :: Look at the top one, without taking it.
stack.pop() :: Take the top one. On an empty stack, you get an `IndexError`.
```

### A queue: use a deque

```syntax
from collections import deque

queue = deque()
queue.append("Ana")
first = queue.popleft()
---
queue.append("Ana") :: Join the line at the end.
queue.popleft() :: Whoever is first leaves the line.
```

Don't use `a_list.pop(0)` for a queue. All the others then have to move up one place, and with a long list that's slow: `O(n)` against `O(1)`.

## See it happen

Are the brackets right? An opening bracket goes on the stack. A closing one must fit the top of the stack.

```picture "([]) and ([)]"
pairs = {")": "(", "]": "["}
stack = []
for sign in "([)]":
    if sign in "([":
        stack.append(sign)
    elif not stack or stack.pop() != pairs[sign]:
        print("wrong at", sign)
        break
---
def draw(line, v, stack_):
    s = "([)]"
    if line not in (2, 5, 7):
        return None
    at = {2: 0}.get(line, None)
    draw.at = getattr(draw, "at", -1) + (line != 2)
    pic = row(list(s), "text", spots=False, now=[draw.at] if line == 5 else [], bad=[draw.at] if line == 7 else [])
    return pic + row(v["stack"], "stack (the top is on the right)", spots=False, good=[len(v["stack"]) - 1] if v["stack"] else [])
---
- The stack is empty.
- An opening bracket goes on the stack.
- Another one on top of it.
- Now a `)`. It should close the one on top, but that's a `[`. So these brackets are wrong.
```

## Examples

### Undo

```python "A text with an Undo button"
class Editor:
    def __init__(self):
        self.text = ""
        self.undo_stack, self.redo_stack = [], []

    def write(self, more):
        self.undo_stack.append(self.text)
        self.redo_stack.clear()
        self.text += more

    def undo(self):
        if self.undo_stack:
            self.redo_stack.append(self.text)
            self.text = self.undo_stack.pop()

    def redo(self):
        if self.redo_stack:
            self.undo_stack.append(self.text)
            self.text = self.redo_stack.pop()

page = Editor()
page.write("tea ")
page.write("and cake")
page.undo()
print(repr(page.text))
page.redo()
print(repr(page.text))
```
```output
'tea '
'tea and cake'
```

Two stacks: what goes off one goes on the other.

### Check the brackets

```python "Do they all fit?"
PAIRS = {")": "(", "]": "[", "}": "{"}

def balanced(text):
    stack = []
    for sign in text:
        if sign in PAIRS.values():
            stack.append(sign)
        elif sign in PAIRS:
            if not stack or stack.pop() != PAIRS[sign]:
                return False
    return not stack                  # nothing may be left open

for text in ["print(items[0])", "([)]", "((a)", "a)"]:
    print(f"{text:16} {balanced(text)}")
```
```output
print(items[0])  True
([)]             False
((a)             False
a)               False
```

Three things can be wrong: a closing bracket that doesn't fit, one too many, and one that's never closed. Python does this when it reads your program.

### A queue with turns

```python "Round and round"
from collections import deque

jobs = deque([("report", 3), ("photo", 1), ("backup", 2)])
turn = 0
while jobs:
    name, left = jobs.popleft()
    turn += 1
    if left == 1:
        print(f"turn {turn}: {name} is done")
    else:
        jobs.append((name, left - 1))        # back to the end of the line
```
```output
turn 2: photo is done
turn 5: backup is done
turn 6: report is done
```

Everyone gets a little time, and then goes to the back of the line. In this way a computer runs many programs on one processor. Small jobs are done early, and nobody waits for ever.

### A realistic one: a calculator

```python "Without eval"
import operator

STEPS = {"+": operator.add, "-": operator.sub, "*": operator.mul, "/": operator.truediv}
RANK = {"+": 1, "-": 1, "*": 2, "/": 2}

def calculate(text):
    """Works for numbers, + - * / and round brackets, with spaces in between."""
    numbers, signs = [], []

    def apply():
        right, left = numbers.pop(), numbers.pop()
        numbers.append(STEPS[signs.pop()](left, right))

    for part in text.split():
        if part in STEPS:
            while signs and signs[-1] != "(" and RANK[signs[-1]] >= RANK[part]:
                apply()
            signs.append(part)
        elif part == "(":
            signs.append(part)
        elif part == ")":
            while signs[-1] != "(":
                apply()
            signs.pop()
        else:
            numbers.append(float(part))
    while signs:
        apply()
    return numbers.pop()

for text in ["2 + 3 * 4", "( 2 + 3 ) * 4", "20 / 2 / 5 - 1"]:
    print(text, "=", calculate(text))
```
```output
2 + 3 * 4 = 14.0
( 2 + 3 ) * 4 = 20.0
20 / 2 / 5 - 1 = 1.0
```

There's a stack for the numbers and one for the signs. A `+` has to wait while there's a `*` on top of the stack, because that goes first. This is how many real calculators work.

> **Try this:** add `^` for powers, with rank 3.

## Common mistakes

### Taking from an empty stack

```python wrong "Nothing on it"
stack = []
print(stack.pop())
```
```output
Traceback (most recent call last):
  File "main.py", line 2, in <module>
    print(stack.pop())
          ~~~~~~~~~^^
IndexError: pop from empty list
```

Check first: `if stack:`.

### `pop(0)` in a loop

It works, and you won't notice anything with a hundred items. With a hundred thousand, your program stands still. Use a `deque`.

### Mixing up the two

Take from the wrong side, and a queue becomes a stack. If your program handles the newest message first, look at which end you're taking from.

## Exercises

::: exercise reverse-words "Backwards, with a stack"
Write `backwards(items)`, which returns the items in reverse order. Use only `append` and `pop`, with two lists.

```starter
def backwards(items):
    return items[::-1]

print(backwards(["a", "b", "c"]))
```
hint: First put everything on a stack. Then take things off, until it's empty.
```solution
def backwards(items):
    stack = []
    for item in items:
        stack.append(item)
    result = []
    while stack:
        result.append(stack.pop())
    return result

print(backwards(["a", "b", "c"]))
```

```tests
# Backwards
assert backwards(["a", "b", "c"]) == ["c", "b", "a"] and backwards([]) == []
# The list itself stays as it was
_l = [1, 2, 3]
backwards(_l)
assert _l == [1, 2, 3], f"The list of the caller became {_l}. Make a stack of your own."
# With a stack
assert ".pop()" in _source and "[::-1]" not in _source and "reverse" not in _source, "Use append and pop."
```
```wrong
def backwards(items):
    result = []
    while items:
        result.append(items.pop())
    return result
```
:::

::: exercise back-button "The Back button"
Write a class `Browser`. `visit(page)` opens a page, `back()` goes to the one before it, and `page` is the page you're on. At the beginning that's `"home"`. If there's nothing to go back to, `back()` does nothing.

```starter
class Browser:
    def __init__(self):
        self.page = "home"

    def visit(self, page):
        self.page = page

    def back(self):
        pass

b = Browser()
b.visit("news")
b.back()
print(b.page)
```
hint: Before you go to a new page, put the old one on a stack.
```solution
class Browser:
    def __init__(self):
        self.page = "home"
        self.earlier = []

    def visit(self, page):
        self.earlier.append(self.page)
        self.page = page

    def back(self):
        if self.earlier:
            self.page = self.earlier.pop()

b = Browser()
b.visit("news")
b.back()
print(b.page)
```

```tests
_b = Browser()
# Two pages on, two pages back
_b.visit("news")
_b.visit("sport")
_b.back()
assert _b.page == "news", f"After home, news, sport and back, I'm on {_b.page!r}."
_b.back()
assert _b.page == "home", f"After going back twice, I'm on {_b.page!r}."
# No further than the beginning
_b.back()
assert _b.page == "home"
# Going on from the middle
_b.visit("a"); _b.back(); _b.visit("b"); _b.visit("c"); _b.back()
assert _b.page == "b", f"I'm on {_b.page!r}, and it should be 'b'."
```
```wrong
class Browser:
    def __init__(self):
        self.page = "home"
        self.last = "home"

    def visit(self, page):
        self.last = self.page
        self.page = page

    def back(self):
        self.page = self.last
```
:::

::: exercise hot-seat "Every third one leaves"
Children stand in a circle. Someone counts to `n`, and the last one counted leaves the circle. Then the counting starts again with the next child. Write `last_one(names, n)`, which tells who's left at the end.

```starter
def last_one(names, n):
    return names[0]

print(last_one(["Ana", "Bo", "Cleo", "Dee"], 3))
```
hint: Use a `deque`. Whoever is counted but may stay goes to the back: `circle.append(circle.popleft())`.
hint: Do that `n - 1` times. Then the first one leaves.
```solution
from collections import deque

def last_one(names, n):
    circle = deque(names)
    while len(circle) > 1:
        for _ in range(n - 1):
            circle.append(circle.popleft())
        circle.popleft()
    return circle[0]

print(last_one(["Ana", "Bo", "Cleo", "Dee"], 3))
```
`circle.rotate(-(n - 1))` does the inner loop in one go.

```tests
# Four children, counting to 3: Cleo, Bo and Dee leave
assert last_one(["Ana", "Bo", "Cleo", "Dee"], 3) == "Ana", f"I got {last_one(['Ana', 'Bo', 'Cleo', 'Dee'], 3)}."
# Counting to 2, with five
assert last_one(["a", "b", "c", "d", "e"], 2) == "c", f"For five children, counting to 2, I got {last_one(['a', 'b', 'c', 'd', 'e'], 2)}."
# Only one child, and counting further than the circle is large
assert last_one(["x"], 5) == "x" and last_one(["a", "b"], 5) == "b"
# The list of the caller doesn't change
_l = ["a", "b", "c"]
last_one(_l, 2)
assert _l == ["a", "b", "c"], "The list of the caller changed."
```
```wrong
from collections import deque

def last_one(names, n):
    circle = deque(names)
    while len(circle) > 1:
        for _ in range(n):
            circle.append(circle.popleft())
        circle.popleft()
    return circle[0]
```
:::

## Quiz

```quiz
? You put 1, 2 and 3 on a stack, and take two off. What's left?
+ `1` :: The last ones in went out first: 3, and then 2.
- `3` :: That's what a queue would leave.
- Nothing :: Three went in, and two came out.

? Which one do you use for the Undo button?
- A queue :: Then the *oldest* change would be undone first.
+ A stack :: You undo the last thing you did.
- A set :: That has no order at all.

? Why `deque.popleft()`, and not `list.pop(0)`?
- `pop(0)` gives another item :: They give the same one.
+ In a list, everything behind it has to move up :: So it gets slower with a longer queue.
- A list can't be empty :: It can.
```
