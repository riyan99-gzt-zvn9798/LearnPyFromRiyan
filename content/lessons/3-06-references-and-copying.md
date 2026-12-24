---
id: 3.6
title: References and copying
summary: Why changing one list can change another, and how to make a copy that is really separate.
before: lists, dictionaries and functions
related: how-to/copy-a-list-or-dictionary, 1.4, 3.1, 3.5, 3.8, 3.11
source: GE142 | Think Python, 3rd edition | Allen B. Downey | chapter 9, Lists | https://allendowney.github.io/ThinkPython/chap09.html
source: GE109 | Python Like You Mean It | Ryan Soklaski | Variables & Assignment | https://www.pythonlikeyoumeanit.com/Module2_EssentialsOfPython/Variables_and_Assignment.html
source: GE013 | Beyond the Basic Stuff with Python | Al Sweigart | chapter 8, Common Python Gotchas | https://inventwithpython.com/beyond/chapter8.html
source: GE011 | Automate the Boring Stuff with Python, 3rd edition | Al Sweigart | chapter 6, the section on references | https://automatetheboringstuff.com/3e/chapter6.html
source: GE093 | Python documentation | Python Software Foundation | the copy module | https://docs.python.org/3/library/copy.html
source: GE093 | Python documentation | Python Software Foundation | Objects, values and types | https://docs.python.org/3/reference/datamodel.html#objects-values-and-types
source: GE093 | Python documentation | Python Software Foundation | Programming FAQ | https://docs.python.org/3/faq/programming.html#why-did-changing-list-y-also-change-list-x
---

## What it is and when to use it

A Python variable doesn't have a list inside it. The list is an **object** that lives in memory, and the variable is a name that leads to it. The connection from a name to an object is called a **reference**.

Think of a document you keep online. If you send a friend the link, there's still one document, and you both see every edit. If you send them a copy of the file, there are two documents, and each of you edits your own. In Python, `b = a` shares the link. `b = a.copy()` makes a second file.

You'll need to know which one you're doing when you want to:

- change a list or dictionary but keep the original as well
- pass a list to a function without it being changed behind your back
- work with lists inside lists, such as grids and tables
- find out why your data changed when you never touched it

## See it happen

Step through these four lines. Each line in the drawing is a reference.

```visual "One list, two names"
a = [1, 2]
b = a
b.append(3)
b = [9]
---
- Python makes a list, and the name `a` leads to it.
- `b = a` doesn't make a second list. It gives the same list a second name.
- `append` changes the list itself. There's only one list, so `a` shows the change too.
- This line doesn't touch the old list. It makes a new one and moves the name `b` over to it. `a` stays where it was.
```

The last two lines both seem to "change `b`", but they do very different things:

- `b.append(3)` **changes the object**. Every name that leads to it sees the change.
- `b = [9]` **moves the name**. No other name is affected.

Most surprises with lists come from mixing these two up. This table shows which is which:

| Changes the object itself | Makes a new object |
|---|---|
| `items[0] = "tea"` | `items[1:]`, or any other slice |
| `items.append("tea")` | `items + ["tea"]` |
| `items.sort()` | `sorted(items)` |
| `items += ["tea"]` | `items = items + ["tea"]` |
| `prices["tea"] = 3` | `prices.copy()` |

Look at the fourth row. For a list, `+=` changes the list in place, while `items = items + [...]` builds a new one and moves the name. They look alike, but another name for the same list only sees the first.

### Things that can't change

Lists, dictionaries and [[3.7|sets]] can be changed after they're made. The word for this is **mutable**. Numbers, strings and tuples can't, so they are **immutable**. Anything that seems to change one really makes a new object and moves the name. That's why sharing a number or a string is never a problem.

One catch: a tuple can't be changed, but a list inside a tuple still can.

## The syntax

### Make a separate copy

```syntax
backup = items.copy()
---
backup :: The new name. It leads to the new object.
items :: The list or dictionary you want to copy.
.copy() :: Makes a new list or dictionary with the same things in it. Keep the brackets: without them you get the method itself, not a copy.
```

### Copy everything inside as well

```syntax
import copy

backup = copy.deepcopy(items)
---
import copy :: Loads Python's `copy` module. You need it once, at the top of the file.
copy.deepcopy :: Copies the object, then every list or dictionary inside it, all the way down.
items :: The object to copy. It isn't changed.
```

### Ask whether two names share one object

```syntax
a is b
a == b
---
a is b :: `True` if both names lead to the same object.
a == b :: `True` if the contents are equal, even in two separate objects.
```

### All the ways to copy

| You write | You get | Lists inside it are |
|---|---|---|
| `b = a` | no copy, only a second name | shared |
| `b = a.copy()` | a new list or dictionary | shared |
| `b = a[:]` or `b = list(a)` | a new list | shared |
| `b = dict(a)` | a new dictionary | shared |
| `b = copy.copy(a)` | a new object of the same type | shared |
| `b = copy.deepcopy(a)` | a new object | copied too |

A copy that still shares what's inside is called a **shallow copy**. One that copies everything is a **deep copy**.

## Examples

Change the code and run it again. You can't break anything, and "Undo my changes" brings the original back.

### Two names for one list

```python "Adding to lunch also changes breakfast"
breakfast = ["eggs", "toast"]
lunch = breakfast
lunch.append("soup")

print(breakfast)
print(lunch)
print(lunch is breakfast)
```
```output
['eggs', 'toast', 'soup']
['eggs', 'toast', 'soup']
True
```

`lunch = breakfast` gave the list a second name. `is` confirms that there's only one list.

### A real copy

```python "Now lunch is a list of its own"
breakfast = ["eggs", "toast"]
lunch = breakfast.copy()

print(lunch == breakfast)
print(lunch is breakfast)

lunch.append("soup")
print(breakfast)
print(lunch)
```
```output
True
False
['eggs', 'toast']
['eggs', 'toast', 'soup']
```

Right after the copy, the lists are equal but they're not the same object. That's why the next change reaches only one of them.

### Numbers don't have this problem

```python "Moving a name leaves the other name alone"
score = 10
best = score
score += 5

print("score:", score)
print("best:", best)
```
```output
score: 15
best: 10
```

A number can't change, so `score += 5` makes a new number, 15, and moves `score` to it. `best` still leads to 10.

### Functions get the same object

Calling a function gives its parameter a reference to the object you pass in. Nothing is copied.

```visual "A function changes the list it was given"
def add_delivery(prices):
    prices.append(5)

basket = [20, 30]
add_delivery(basket)
---
- Python stores the function under its name. Nothing inside it has run yet.
- `basket` leads to a new list.
- The call starts. Inside the function, `prices` leads to the same list as `basket`.
- `append` changes that one list, so `basket` sees the 5 as well.
- The function ends and the name `prices` is gone. The change to the list stays.
```

Sometimes that's what you want. When it isn't, build a new list and return it:

```python "One function changes the list, the other makes a new one"
def add_delivery(prices):
    prices.append(5)

def with_delivery(prices):
    return prices + [5]

basket = [20, 30]
total = with_delivery(basket)
print(basket, total)

add_delivery(basket)
print(basket)
```
```output
[20, 30] [20, 30, 5]
[20, 30, 5]
```

### Lists inside lists

A shallow copy makes a new outer list, but its slots lead to the same inner lists as before.

```visual "What a shallow copy shares"
old = [["run"], ["rest"]]
new = old.copy()
new.append(["swim"])
new[0].append("lift")
---
- `old` leads to a list with two slots. Each slot leads to a small list of its own, so there are three lists.
- `.copy()` makes a new outer list. Its slots lead to the same two inner lists.
- Adding a third day changes only the new outer list. `old` still has two days.
- `new[0]` is one of the shared lists, so `old` shows "lift" as well.
```

`copy.deepcopy` copies the inner lists too, so nothing is shared:

```python "A shallow copy and a deep copy, side by side"
import copy

week = [["run"], ["rest"]]
shallow = week.copy()
deep = copy.deepcopy(week)

week[0].append("lift")

print("week:   ", week)
print("shallow:", shallow)
print("deep:   ", deep)
```
```output
week:    [['run', 'lift'], ['rest']]
shallow: [['run', 'lift'], ['rest']]
deep:    [['run'], ['rest']]
```

### A realistic one: settings for each account

Many programs start every new user with the same settings. Each account needs its own set, or one person's changes would reach everyone.

```python "Every account gets its own settings"
import copy

defaults = {
    "theme": "light",
    "alerts": ["email"],
}

def new_account(name):
    return {"name": name, "settings": copy.deepcopy(defaults)}

ana = new_account("Ana")
ben = new_account("Ben")

ana["settings"]["theme"] = "dark"
ana["settings"]["alerts"].append("phone")

print("Ana:     ", ana["settings"])
print("Ben:     ", ben["settings"])
print("Defaults:", defaults)
```
```output
Ana:      {'theme': 'dark', 'alerts': ['email', 'phone']}
Ben:      {'theme': 'light', 'alerts': ['email']}
Defaults: {'theme': 'light', 'alerts': ['email']}
```

> **Try this:** change `copy.deepcopy(defaults)` to `defaults.copy()` and run it again. Ben keeps the light theme, but now gets phone alerts too. Can you say why only one of Ana's two changes leaks?

## Which copy do you need?

- **No copy** when you only read the data, or when you want everyone to see the change. Sharing is quick and uses no extra memory.
- **A shallow copy** when the items are numbers, strings or anything else that can't change.
- **A deep copy** when there are lists or dictionaries inside, and you'll change those too.

Some books suggest deep copying every time, to be safe. The official documentation points out the downside: a deep copy can copy too much, including things you meant to share. Choose by what's inside.

## Common mistakes

### Expecting = to make a copy

```python wrong "The original loses an item too"
original = ["tent", "map", "torch"]
packed = original
packed.remove("map")

print("original:", original)
```
```output
original: ['tent', 'torch']
```

`packed` is only a second name for the same list. Copy it first:

```python fixed "Copy, then change"
original = ["tent", "map", "torch"]
packed = original.copy()
packed.remove("map")

print("original:", original)
```
```output
original: ['tent', 'map', 'torch']
```

### Building a grid by multiplying a list

```python wrong "One X shows up in every row"
grid = [["."] * 3] * 3
grid[0][0] = "X"

for row in grid:
    print(row)
```
```output
['X', '.', '.']
['X', '.', '.']
['X', '.', '.']
```

`* 3` on the outside repeats the reference, so all three rows are the same list. Make a new row each time round a loop:

```python fixed "Three separate rows"
grid = []
for _ in range(3):
    grid.append(["."] * 3)
grid[0][0] = "X"

for row in grid:
    print(row)
```
```output
['X', '.', '.']
['.', '.', '.']
['.', '.', '.']
```

The inner `["."] * 3` is fine, because strings can't change.

### Changing a list that belongs to someone else

```python wrong "Finding the middle price reorders the shop"
def middle(prices):
    prices.sort()
    return prices[len(prices) // 2]

shelf = [9, 2, 5]
print(middle(shelf))
print(shelf)
```
```output
5
[2, 5, 9]
```

`sort()` changes the list the function was given. `sorted()` returns a new one and leaves the original alone:

```python fixed "The shelf keeps its order"
def middle(prices):
    ordered = sorted(prices)
    return ordered[len(ordered) // 2]

shelf = [9, 2, 5]
print(middle(shelf))
print(shelf)
```
```output
5
[9, 2, 5]
```

### Keeping the result of a method that returns None

```python wrong "The list disappears"
scores = [40, 10, 30]
scores = scores.sort()
print(scores[0])
```
```output
Traceback (most recent call last):
  File "main.py", line 3, in <module>
    print(scores[0])
          ~~~~~~^^^
TypeError: 'NoneType' object is not subscriptable
```

Methods that change a list, such as `sort`, `append` and `reverse`, return `None`. The second line sorts the list and then moves the name `scores` to `None`. Call the method on a line of its own:

```python fixed "Sort first, then use the list"
scores = [40, 10, 30]
scores.sort()
print(scores[0])
```
```output
10
```

### Using is to compare contents

```python wrong "Equal lists, but is says no"
answer = [1, 2, 3]
print(answer is [1, 2, 3])
```
```output
False
```

`is` asks whether they're the same object, and these are two separate lists. Use `==` to compare contents. Keep `is` for `None`, as in `if result is None`.

```python fixed "Compare contents with =="
answer = [1, 2, 3]
print(answer == [1, 2, 3])
```
```output
True
```

## Exercises

Write your answer in the box and press "Check my answer". Your code is saved in this browser.

::: exercise backup "Keep a backup"
One guest can't come. The program removes the name, but the backup loses it too. Fix it so that `backup` still has all three names at the end.

```starter
guests = ["Ana", "Ben", "Cy"]
backup = guests

guests.remove("Ben")

print("Guests:", guests)
print("Backup:", backup)
```
hint: Run it first. How many lists does this program make?
hint: The second line only adds a name. Which method makes a new list?
```solution
guests = ["Ana", "Ben", "Cy"]
backup = guests.copy()

guests.remove("Ben")

print("Guests:", guests)
print("Backup:", backup)
```
The copy is made before the change, so `backup` keeps the list as it was. `guests[:]` and `list(guests)` work just as well.

```tests
# `guests` has lost Ben
assert guests == ["Ana", "Cy"], "Keep the line that removes Ben."
# `backup` still has all three names
assert backup == ["Ana", "Ben", "Cy"], f"`backup` is {backup}."
# They are two separate lists
assert backup is not guests, "Both names still lead to the same list."
```
```wrong
guests = ["Ana", "Ben", "Cy"]
guests.remove("Ben")
backup = guests.copy()
```
:::

::: exercise with-item "Leave the input alone"
Write `with_item(items, extra)`. It returns a new list with `extra` added at the end, and the list you pass in must stay as it was.

```starter
def with_item(items, extra):
    # Replace this line with your code.
    return items

packed = ["tent", "map"]
bigger = with_item(packed, "torch")

print("packed:", packed)
print("bigger:", bigger)
```
hint: Which operations in the table near the top make a new object?
hint: You can copy the list and append to the copy, or use `+` with a one-item list.
```solution
def with_item(items, extra):
    return items + [extra]

packed = ["tent", "map"]
bigger = with_item(packed, "torch")

print("packed:", packed)
print("bigger:", bigger)
```
`items + [extra]` builds a new list. This does the same in more steps: `result = items.copy()`, then `result.append(extra)`, then `return result`.

```tests
# The new list ends with the extra item
assert with_item(["a", "b"], "c") == ["a", "b", "c"], f'with_item(["a", "b"], "c") gave {with_item(["a", "b"], "c")}.'
# It works on an empty list
assert with_item([], 1) == [1], f"with_item([], 1) gave {with_item([], 1)}."
# The list you pass in doesn't change
_given = ["a", "b"]
with_item(_given, "c")
assert _given == ["a", "b"], f"It became {_given}."
```
```wrong
def with_item(items, extra):
    items.append(extra)
    return items
```
```wrong
def with_item(items, extra):
    result = items.copy()
    return result.append(extra)
```
:::

::: exercise grid "A grid with separate rows"
`make_grid(rows, columns)` should return a list of rows, each filled with `"."`. Right now, putting an X in one row puts it in all of them. Fix the function.

```starter
def make_grid(rows, columns):
    return [["."] * columns] * rows

grid = make_grid(3, 4)
grid[0][1] = "X"

for row in grid:
    print(row)
```
hint: How many different rows does the program make? The second `*` only repeats a reference.
hint: Start with an empty list. Go round a loop `rows` times and append a new row each time.
```solution
def make_grid(rows, columns):
    grid = []
    for _ in range(rows):
        grid.append(["."] * columns)
    return grid

grid = make_grid(3, 4)
grid[0][1] = "X"

for row in grid:
    print(row)
```
`["."] * columns` runs again on every trip round the loop, so each row is a new list.

```tests
# The grid has the right size
assert make_grid(2, 3) == [[".", ".", "."], [".", ".", "."]], f"make_grid(2, 3) gave {make_grid(2, 3)}."
# Other sizes work too
assert make_grid(4, 1) == [["."], ["."], ["."], ["."]], f"make_grid(4, 1) gave {make_grid(4, 1)}."
# Changing one cell leaves the other rows alone
_grid = make_grid(3, 2)
_grid[1][0] = "X"
assert _grid == [[".", "."], ["X", "."], [".", "."]], f"After one change the grid was {_grid}."
```
```wrong
def make_grid(rows, columns):
    grid = []
    row = ["."] * columns
    for _ in range(rows):
        grid.append(row)
    return grid
```
:::

::: exercise undo "An undo button"
A drawing program keeps old versions in a list called `history`. Write two functions:

- `save(history, drawing)` adds a snapshot of the drawing to the end of `history`
- `undo(history)` takes the newest snapshot out of `history` and returns it

A drawing is a dictionary with a list inside. Later changes to the drawing must never reach a snapshot.

```starter
def save(history, drawing):
    # Your code here
    return None

def undo(history):
    # Your code here
    return None

history = []
drawing = {"title": "Cat", "lines": ["head"]}

save(history, drawing)
drawing["title"] = "Dog"
drawing["lines"].append("tail")

print("Now: ", drawing)
print("Undo:", undo(history))
```
hint: A list has one method that adds to the end and another that takes the last item off and returns it.
hint: `drawing.copy()` isn't enough here. What's inside the dictionary?
hint: Add `import copy` at the top, then store `copy.deepcopy(drawing)`.
```solution
import copy

def save(history, drawing):
    history.append(copy.deepcopy(drawing))

def undo(history):
    return history.pop()

history = []
drawing = {"title": "Cat", "lines": ["head"]}

save(history, drawing)
drawing["title"] = "Dog"
drawing["lines"].append("tail")

print("Now: ", drawing)
print("Undo:", undo(history))
```
`save` changes `history` on purpose, so that list is shared. The drawing is copied all the way down, because its `"lines"` list will change later.

```tests
# `save` adds one snapshot
_history, _drawing = [], {"title": "Cat", "lines": ["head"]}
save(_history, _drawing)
assert _history == [{"title": "Cat", "lines": ["head"]}], f"After one save, history was {_history}."
# A new title doesn't reach the snapshot
_drawing["title"] = "Dog"
assert _history[0]["title"] == "Cat", "The snapshot's title changed too."
# A new line doesn't reach the snapshot
_drawing["lines"].append("tail")
assert _history[0]["lines"] == ["head"], "The snapshot's list of lines changed too. The list inside is still shared."
# `undo` returns the newest snapshot and removes it
_history = [{"title": "one", "lines": []}, {"title": "two", "lines": []}]
_undone = undo(_history)
assert _undone == {"title": "two", "lines": []}, f"undo returned {_undone}."
assert len(_history) == 1, "The snapshot is still in history."
```
```wrong
def save(history, drawing):
    history.append(drawing.copy())

def undo(history):
    return history.pop()
```
```wrong
import copy

def save(history, drawing):
    history.append(copy.deepcopy(drawing))

def undo(history):
    return history[-1]
```
:::

## Quiz

```quiz
? What does this print?
| a = [1, 2]
| b = a
| b.append(3)
| print(a)
+ `[1, 2, 3]` :: There's one list with two names, so a change made through `b` shows up in `a`.
- `[1, 2]` :: That would need a copy. `b = a` only adds a second name.
- `[3]` :: `append` adds to the list. It doesn't replace what's there.

? And this one?
| a = [1, 2]
| b = a
| b = b + [3]
| print(a)
- `[1, 2, 3]` :: `b + [3]` builds a new list and moves `b` to it. The first list isn't changed.
+ `[1, 2]` :: `+` makes a new list, and only the name `b` moves to it.
- `[3]` :: `a` never moved, so it still leads to the first list.

? `b` is a copy made with a slice. What does this print?
| a = ["x", "y"]
| b = a[:]
| print(a == b, a is b)
- `True True` :: The slice made a second list, so `is` can't be true.
- `False False` :: The contents are the same, so `==` is true.
+ `True False` :: The contents are equal, but they're two separate lists.

? What does this print?
| a = [[1], [2]]
| b = a.copy()
| b[0].append(9)
| print(a)
+ `[[1, 9], [2]]` :: `.copy()` is shallow. Both outer lists lead to the same inner list, so the 9 shows up in both.
- `[[1], [2]]` :: Only a deep copy would give this. The inner lists are still shared.
- `[[1], [2], 9]` :: The 9 goes into the first inner list, not the outer one.

? A dictionary holds a list of scores for each player. You want a version you can change freely without touching the original. What do you use?
- `scores.copy()` :: This makes a new dictionary, but the lists of scores inside it are still shared.
- `dict(scores)` :: This is a shallow copy too, so the lists inside are shared.
+ `copy.deepcopy(scores)` :: It copies the dictionary and every list inside it.
```
