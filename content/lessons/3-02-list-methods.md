---
id: 3.2
title: List methods
summary: Add, remove, find and sort, and know which methods change the list and which give you a new one.
before: lists (lesson 3.1)
related: 3.1, 3.3, 3.6, 3.10, how-to/sort-a-list, syntax/collections
source: GE093 | Python documentation | Python Software Foundation | tutorial, section 5.1, More on lists | https://docs.python.org/3/tutorial/datastructures.html#more-on-lists
source: GE093 | Python documentation | Python Software Foundation | Sorting techniques | https://docs.python.org/3/howto/sorting.html
source: GE142 | Think Python, 3rd edition | Allen B. Downey | chapter 9, Lists | https://allendowney.github.io/ThinkPython/chap09.html
---

## What it is and when to use it

A list comes with about a dozen methods. They add items, take them away, find them, or put them in order. You'll use five of them all the time and look up the rest.

One idea makes them easy to remember. String methods give you a **new** string, because a string can't change. List methods mostly change the **list itself**, and give you `None`. Many beginners' bugs come from forgetting this.

## The syntax

| You want to | Write | What it gives back |
|---|---|---|
| add one item at the end | `a.append(x)` | `None` |
| add all items of another list | `a.extend(b)` | `None` |
| put an item at position 2 | `a.insert(2, x)` | `None` |
| remove the first `x` | `a.remove(x)` | `None` |
| take out the last item | `a.pop()` | the item |
| take out the item at position 2 | `a.pop(2)` | the item |
| remove everything | `a.clear()` | `None` |
| find the position of `x` | `a.index(x)` | a number |
| count how often `x` occurs | `a.count(x)` | a number |
| sort the list | `a.sort()` | `None` |
| turn the order around | `a.reverse()` | `None` |
| copy the list | `a.copy()` | a new list |

### Two ways to sort

```syntax
points.sort()
ranked = sorted(points, reverse=True)
---
points.sort() :: Changes the order in the list itself. Gives back `None`.
sorted(points, reverse=True) :: Makes a new list and leaves `points` alone. Works for strings and other collections too.
reverse=True :: From high to low. Works in both.
```

## Examples

### Put in and take out

```python "A pile of plates"
plates = ["blue", "white"]
plates.append("green")
plates.insert(0, "red")
print(plates)

top = plates.pop()
print("Took", top)
plates.remove("blue")
print(plates)
```
```output
['red', 'blue', 'white', 'green']
Took green
['red', 'white']
```

`pop` is the only one here that hands you something. The item leaves the list, and you can give it a name.

### append or extend?

```python "One item, or all of them"
basket = ["bread"]
basket.append(["milk", "eggs"])
print(basket, len(basket))

basket = ["bread"]
basket.extend(["milk", "eggs"])
print(basket, len(basket))
```
```output
['bread', ['milk', 'eggs']] 2
['bread', 'milk', 'eggs'] 3
```

`append` adds what you give it as **one** item, even when it's a list. `extend` takes the list apart and adds each item.

### Sort

```python "In order"
ages = [31, 7, 45, 12]
names = ["Cleo", "ana", "Bo"]

print(sorted(ages))
print(sorted(ages, reverse=True))
print(sorted(names))
print(sorted(names, key=str.lower))
print(ages)
```
```output
[7, 12, 31, 45]
[45, 31, 12, 7]
['Bo', 'Cleo', 'ana']
['ana', 'Bo', 'Cleo']
[31, 7, 45, 12]
```

Capitals come before small letters, so `"ana"` ends up last. With `key=str.lower`, Python compares the lower-case versions, but the list keeps the originals. [[3.10|Lesson 3.10]] shows what else `key` can do. The last line shows that `sorted` didn't change `ages`.

### A realistic one: a waiting room

```python "First come, first served, mostly"
waiting = []

def arrive(name, urgent=False):
    if urgent:
        waiting.insert(0, name)
    else:
        waiting.append(name)

def call_next():
    if waiting:
        print("Next:", waiting.pop(0))
    else:
        print("Nobody is waiting.")

arrive("Ana")
arrive("Bo")
arrive("Cleo", urgent=True)
print(waiting)
call_next()
call_next()
print(waiting.index("Bo") + 1, "is Bo's place now")
```
```output
['Cleo', 'Ana', 'Bo']
Next: Cleo
Next: Ana
1 is Bo's place now
```

> **Try this:** Bo gives up and goes home. Add a function `leave(name)`. What should it do if the name isn't in the list?

## Common mistakes

### Keeping the answer of `sort`

```python wrong "The list is gone"
scores = [30, 10, 20]
scores = scores.sort()
print(scores)
```
```output
None
```

`sort` changes the list and returns `None`, and then `scores` leads to that `None`. The same happens with `append`, `reverse` and the others. Don't assign, or use `sorted`:

```python fixed "Two right ways"
scores = [30, 10, 20]
scores.sort()
print(scores)

best_first = sorted(scores, reverse=True)
print(best_first)
```
```output
[10, 20, 30]
[30, 20, 10]
```

### Removing something that isn't there

```python wrong "No Dee in this list"
names = ["Ana", "Bo"]
names.remove("Dee")
```
```output
Traceback (most recent call last):
  File "main.py", line 2, in <module>
    names.remove("Dee")
    ~~~~~~~~~~~~^^^^^^^
ValueError: list.remove(x): x not in list
```

`index` does the same. Check first:

```python fixed "Look before you remove"
names = ["Ana", "Bo"]
if "Dee" in names:
    names.remove("Dee")
print(names)
```
```output
['Ana', 'Bo']
```

### Expecting `remove` to remove them all

```python wrong "One zero is still there"
readings = [0, 4, 0, 7]
readings.remove(0)
print(readings)
```
```output
[4, 0, 7]
```

`remove` stops after the first one. To drop all of them, build a new list with the ones you want to keep:

```python fixed "Keep the rest"
readings = [0, 4, 0, 7]
kept = []
for reading in readings:
    if reading != 0:
        kept.append(reading)
print(kept)
```
```output
[4, 7]
```

### Sorting numbers that are text

```python wrong "9 is bigger than 10?"
print(sorted(["10", "9", "100"]))
```
```output
['10', '100', '9']
```

These are strings, so they're compared letter by letter. Turn them into numbers first, or let `key` do it for the comparison:

```python fixed "Compare them as numbers"
print(sorted(["10", "9", "100"], key=int))
```
```output
['9', '10', '100']
```

## Exercises

::: exercise top-three "The top three"
Write `top_three(scores)`. It returns a list with the three highest scores, the highest first. It must not change the list it's given.

```starter
def top_three(scores):
    return scores

print(top_three([40, 90, 70, 60, 80]))
```
hint: `sorted(..., reverse=True)` gives a new list, with the highest first.
hint: Take the first three with a slice.
```solution
def top_three(scores):
    return sorted(scores, reverse=True)[:3]

print(top_three([40, 90, 70, 60, 80]))
```
If there are only two scores, the slice simply gives two.

```tests
# The three highest, from high to low
assert top_three([40, 90, 70, 60, 80]) == [90, 80, 70], f"I got {top_three([40, 90, 70, 60, 80])}."
# It works for a short list
assert top_three([1, 5]) == [5, 1], f"For [1, 5] I got {top_three([1, 5])}."
# The list you gave it isn't changed
_s = [1, 3, 2]
top_three(_s)
assert _s == [1, 3, 2], "The original list changed. Use `sorted` instead of `sort`."
```
```wrong
def top_three(scores):
    scores.sort(reverse=True)
    return scores[:3]
```
:::

::: exercise undo "An undo button"
`do(action)` adds an action to the list `history`. Write `undo()`. It takes the last action out of the list and returns it. If the list is empty, it returns `None`.

```starter
history = []

def do(action):
    history.append(action)

def undo():
    return None

do("type")
do("delete")
print(undo())
print(undo())
print(undo())
```
hint: `pop()` removes the last item and gives it to you.
hint: `pop()` on an empty list is an error, so first look if there's anything in it.
```solution
history = []

def do(action):
    history.append(action)

def undo():
    if history:
        return history.pop()
    return None

do("type")
do("delete")
print(undo())
print(undo())
print(undo())
```
Last in, first out: this is called a stack. You'll see more of it in lesson 8.6.

```tests
# The last action comes back first
history.clear(); do("a"); do("b")
assert undo() == "b", "After `a` and `b`, undo should give `b`."
# The action has left the list
assert history == ["a"], f"After one undo, the list is {history}."
# An empty list gives None
history.clear()
assert undo() is None, "With nothing left to undo, return `None`."
```
```wrong
history = []
def do(action):
    history.append(action)
def undo():
    if history:
        return history[-1]
    return None
```
:::

::: exercise merge-lists "Two guest lists"
Write `all_guests(first, second)`. It returns one new list with everyone from both lists, sorted, and without doubles. Don't change the lists it's given.

```starter
def all_guests(first, second):
    return first

print(all_guests(["Bo", "Ana"], ["Cleo", "Bo"]))
```
hint: Start with an empty list, and go through `first + second`.
hint: Append a name only if it's `not in` the new list. Sort at the end.
```solution
def all_guests(first, second):
    guests = []
    for name in first + second:
        if name not in guests:
            guests.append(name)
    guests.sort()
    return guests

print(all_guests(["Bo", "Ana"], ["Cleo", "Bo"]))
```
In lesson 3.7 you'll meet sets, which do this in one line.

```tests
# Three guests, sorted
assert all_guests(["Bo", "Ana"], ["Cleo", "Bo"]) == ["Ana", "Bo", "Cleo"], f"I got {all_guests(['Bo', 'Ana'], ['Cleo', 'Bo'])}."
# Doubles within one list go too
assert all_guests(["Dee", "Dee"], []) == ["Dee"], f"For Dee twice I got {all_guests(['Dee', 'Dee'], [])}."
# The two lists aren't changed
_a, _b = ["Bo", "Ana"], ["Cleo"]
all_guests(_a, _b)
assert (_a, _b) == (["Bo", "Ana"], ["Cleo"]), "Your function changed one of the lists."
```
```wrong
def all_guests(first, second):
    first.extend(second)
    first.sort()
    return first
```
:::

## Quiz

```quiz
? What does this print?
| a = [3, 1, 2]
| b = a.sort()
| print(b)
- `[1, 2, 3]` :: That's what `a` is now, but `sort` doesn't return the list.
+ `None` :: `sort` changes the list itself.
- `[3, 1, 2]` :: `b` never gets a list.

? What does this print?
| a = [1, 2]
| a.append([3, 4])
| print(len(a))
- `4` :: That would be right for `extend`.
+ `3` :: The whole list `[3, 4]` was added as one item.
- `2` :: One item was added.

? Which one gives you the item that was removed?
- `a.remove(x)` :: This removes `x` and returns `None`.
+ `a.pop()` :: This removes the last item and returns it.
- `del a[0]` :: This removes an item, but you can't assign it to a name.

? What does this print?
| a = [5, 1]
| b = sorted(a)
| print(a, b)
- `[1, 5] [1, 5]` :: `sorted` leaves the original alone.
+ `[5, 1] [1, 5]` :: `b` is a new list, and `a` is as it was.
- `[5, 1] None` :: That would happen with `b = a.sort()`, and then `a` would be sorted.
```
