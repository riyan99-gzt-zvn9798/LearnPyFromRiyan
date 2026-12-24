---
id: 6.1
title: Iterators
summary: What a `for` loop really does, and how to make your own objects work in one.
before: `for` loops (lesson 2.5), classes (lesson 5.1) and special methods (lesson 5.8)
related: 2.5, 3.3, 5.8, 6.2, 6.3
source: GE093 | Python documentation | Python Software Foundation | Functional programming guide, Iterators | https://docs.python.org/3/howto/functional.html#iterators
source: GE023 | Composing Programs | John DeNero | 2.8 Lazy Evaluation | https://composingprograms.com/3ed/pages/28-lazy-evaluation.html
source: GE093 | Python documentation | Python Software Foundation | tutorial, section 9.8, Iterators | https://docs.python.org/3/tutorial/classes.html#iterators
---

## What it is and when to use it

A `for` loop works with lists, strings, dictionaries, files, `range` and much more. How can one loop handle all of them? Because they all keep to the same agreement. The loop asks: "give me something I can walk through you with." It gets an **iterator**. Then it keeps asking: "next, please", until there's nothing left.

- An **iterable** is something you can loop over: a list, a file, a string.
- An **iterator** is the thing that does the walking. It remembers where it is. It's like a bookmark, and the iterable is the book.

You'll rarely write an iterator by hand. [[6.2|The next lesson]] shows an easier way. But once you know how it works, you understand why some things can be looped over only once, and why a file with a billion lines doesn't fill your memory.

## The syntax

```syntax
letters = ["a", "b"]
it = iter(letters)
first = next(it)
last = next(it, "end")
---
iter(letters) :: Asks the list for an iterator.
next(it) :: The next item. If there isn't one, you get the error `StopIteration`.
next(it, "end") :: With a second argument, you get that instead of an error.
```

A `for` loop is short for this:

```still "What for letter in letters: really does"
it = iter(letters)
while True:
    try:
        letter = next(it)
    except StopIteration:
        break
    print(letter)
```

### Your own iterator

```syntax
class Countdown:
    def __init__(self, start):
        self.left = start

    def __iter__(self):
        return self

    def __next__(self):
        if self.left == 0:
            raise StopIteration
        self.left -= 1
        return self.left + 1
---
def __iter__(self): :: Called by `iter(x)`, and at the start of a loop. An iterator gives itself.
def __next__(self): :: Called by `next(x)`, and for every round of a loop.
raise StopIteration :: Says: that was all. The loop then stops quietly.
```

## See it happen

```visual "A bookmark in a list"
letters = ["a", "b"]
it = iter(letters)
x = next(it)
y = next(it)
z = next(it, "end")
---
- The book: a list.
- The bookmark: an iterator. It knows its list, and the position of the next item.
- `next` gives the item at that position, and moves the bookmark.
- And again. The list itself hasn't changed.
- There's nothing left, so you get `"end"`. The iterator is finished for good.
```

## Examples

### By hand

```python "Next, please"
steps = iter(["wake up", "coffee", "work"])

print(next(steps))
print(next(steps))
for step in steps:
    print("The loop gets the rest:", step)
print(next(steps, "nothing left"))
```
```output
wake up
coffee
The loop gets the rest: work
nothing left
```

An iterator only goes forward. The loop starts where you were, and after it there's nothing left.

### Skip the first line

```python "One next before the loop"
lines = iter(["name,age", "Ana,31", "Bo,28"])

header = next(lines)
print("Columns:", header.split(","))
for line in lines:
    print(line.split(","))
```
```output
Columns: ['name', 'age']
['Ana', '31']
['Bo', '28']
```

This is a common trick for files too, because an open file is an iterator.

### Countdown

```python "An iterator of your own"
class Countdown:
    def __init__(self, start):
        self.left = start

    def __iter__(self):
        return self

    def __next__(self):
        if self.left == 0:
            raise StopIteration
        self.left -= 1
        return self.left + 1

print(list(Countdown(3)))
print(sum(Countdown(4)), max(Countdown(5)))
for number in Countdown(2):
    print(number)
```
```output
[3, 2, 1]
10 5
2
1
```

As soon as it works in a `for` loop, it also works with `list`, `sum`, `max`, `sorted`, unpacking and `in`. They all use the same agreement.

### A realistic one: read something large in pages

```python "A page at a time"
class Pages:
    """Goes through a service that gives a few results at a time."""

    def __init__(self, fetch):
        self.fetch = fetch

    def __iter__(self):
        return PageIterator(self.fetch)

class PageIterator:
    def __init__(self, fetch):
        self.fetch, self.page, self.waiting = fetch, 0, []

    def __iter__(self):
        return self

    def __next__(self):
        if not self.waiting:
            self.waiting = list(self.fetch(self.page))
            self.page += 1
            if not self.waiting:
                raise StopIteration
        return self.waiting.pop(0)

def fake_service(page):
    print(f"(getting page {page})")
    return ["ant", "bee", "cat", "dog", "eel"][page * 2:page * 2 + 2]

animals = Pages(fake_service)
for animal in animals:
    print(animal)
    if animal == "cat":
        break
print("Again from the start:", next(iter(animals)))
```
```output
(getting page 0)
ant
bee
(getting page 1)
cat
(getting page 0)
Again from the start: ant
```

Page 2 was never fetched, because the loop stopped at the cat. That's the strength of iterators: they only do the work you ask for.

There are two classes here. `Pages` is the book, and `PageIterator` is a bookmark. Every loop gets a new bookmark, so you can go through the same pages twice.

> **Try this:** remove the `break`. How many times is a page fetched, and why one more than you'd think?

## Common mistakes

### An iterator is used up

```python wrong "The second time there's nothing"
squares = map(lambda n: n * n, [1, 2, 3])
print(sum(squares))
print(max(squares, default="nothing"))
```
```output
14
nothing
```

`map`, `filter`, `zip`, `enumerate`, `reversed` and open files are iterators. After one round, they're empty. Make a list if you need it twice:

```python fixed "A list can be read again"
squares = list(map(lambda n: n * n, [1, 2, 3]))
print(sum(squares))
print(max(squares))
```
```output
14
9
```

### Asking a list for the next one

```python wrong "A list is no iterator"
letters = ["a", "b"]
print(next(letters))
```
```output
Traceback (most recent call last):
  File "main.py", line 2, in <module>
    print(next(letters))
          ~~~~^^^^^^^^^
TypeError: 'list' object is not an iterator
```

The list is the book. You need a bookmark first: `next(iter(letters))`.

### Never stopping

If `__next__` never raises `StopIteration`, the loop goes on for ever, and `list(...)` fills the memory. That can be on purpose, but then the loop needs a `break`.

### One bookmark for two loops

```python wrong "They eat from the same plate"
numbers = iter([1, 2, 3, 4])
print(list(zip(numbers, numbers)))
```
```output
[(1, 2), (3, 4)]
```

This gives pairs, because both arguments are the same iterator. Sometimes that's just what you want: it's a well-known trick. If not, make two: `zip(items, items)` with a list, instead of an iterator.

## Exercises

::: exercise every-other "Every other item"
Write `every_other(items)`. It returns a list with the first, third, fifth item, and so on. It must work for any iterable, also one without `len` or `[...]`, such as a file or a `map`. Use `iter` and `next`.

```starter
def every_other(items):
    return items[::2]

print(every_other(["a", "b", "c", "d", "e"]))
```
hint: Make an iterator, and loop over it. Inside the loop, use `next(it, None)` to throw one away.
hint: The loop and the `next` must use the same iterator: `it = iter(items)`.
```solution
def every_other(items):
    result = []
    it = iter(items)
    for item in it:
        result.append(item)
        next(it, None)
    return result

print(every_other(["a", "b", "c", "d", "e"]))
```

```tests
# With a list
assert every_other(["a", "b", "c", "d", "e"]) == ["a", "c", "e"], f"I got {every_other(['a', 'b', 'c', 'd', 'e'])}."
assert every_other([1, 2]) == [1] and every_other([]) == []
# With something that has no positions
try:
    _got = every_other(map(str, [1, 2, 3]))
except TypeError as _problem:
    raise AssertionError(f"With a map object it stops: {_problem}.") from None
assert _got == ["1", "3"], f"With a map object I got {_got}."
```
```wrong
def every_other(items):
    result = []
    for item in items:
        result.append(item)
        next(iter(items), None)
    return result
```
:::

::: exercise my-range "Even numbers"
Write an iterator class `Evens(limit)`, which gives 0, 2, 4 and so on, up to but not including `limit`.

```starter
class Evens:
    def __init__(self, limit):
        self.limit = limit

print(Evens(7).limit)
```
hint: Keep the next number in `self.number`, starting at 0.
hint: In `__next__`: if the number is at the limit, raise `StopIteration`. Otherwise add 2, and return the old one.
```solution
class Evens:
    def __init__(self, limit):
        self.limit = limit
        self.number = 0

    def __iter__(self):
        return self

    def __next__(self):
        if self.number >= self.limit:
            raise StopIteration
        self.number += 2
        return self.number - 2

print(list(Evens(7)))
```

```tests
# Up to 7
assert hasattr(Evens, "__iter__") and hasattr(Evens, "__next__"), "The class needs __iter__ and __next__."
from itertools import islice as _islice
_got = list(_islice(Evens(7), 10))
assert _got == [0, 2, 4, 6], f"For Evens(7) I got {_got}."
# The limit itself isn't included
assert list(_islice(Evens(6), 10)) == [0, 2, 4], f"For Evens(6) I got {list(_islice(Evens(6), 10))}."
# Nothing for 0
assert list(_islice(Evens(0), 10)) == []
```
```wrong
class Evens:
    def __init__(self, limit):
        self.limit = limit
        self.number = 0

    def __iter__(self):
        return self

    def __next__(self):
        if self.number > self.limit:
            raise StopIteration
        self.number += 2
        return self.number - 2
```
:::

::: exercise loop-twice "Twice in a row"
You can loop over a `Team` once, and the second time it's empty. Repair it, so that every loop starts at the first name.

```starter
class Team:
    def __init__(self, *names):
        self.names = iter(names)

    def __iter__(self):
        return self.names

team = Team("Ana", "Bo")
print(list(team))
print(list(team))
```
hint: Keep the names themselves, not an iterator.
hint: `__iter__` may return a new iterator each time: `return iter(self.names)`.
```solution
class Team:
    def __init__(self, *names):
        self.names = names

    def __iter__(self):
        return iter(self.names)

team = Team("Ana", "Bo")
print(list(team))
print(list(team))
```
`return iter(self.names)` is the shortest way to make a class work in a loop, if there's a list or a tuple inside.

```tests
# Both loops give everyone
_t = Team("Ana", "Bo")
assert list(_t) == ["Ana", "Bo"], "The first loop should give both names."
assert list(_t) == ["Ana", "Bo"], "The second loop doesn't give both names."
# Two loops at the same time
assert [(_a, _b) for _a in _t for _b in _t] == [("Ana", "Ana"), ("Ana", "Bo"), ("Bo", "Ana"), ("Bo", "Bo")], "A loop inside a loop should work too."
```
```wrong
class Team:
    def __init__(self, *names):
        self.names = names
        self.position = 0

    def __iter__(self):
        self.position = 0
        return self

    def __next__(self):
        if self.position == len(self.names):
            raise StopIteration
        self.position += 1
        return self.names[self.position - 1]
```
:::

## Quiz

```quiz
? What does this print?
| it = iter([1, 2, 3])
| next(it)
| print(list(it))
- `[1, 2, 3]` :: The iterator had already moved one step.
+ `[2, 3]` :: `list` takes what's left.
- `[1]` :: That one was thrown away.

? What does `__next__` do when there's nothing left?
- It returns `None` :: Then the loop would go on with `None`.
+ It raises `StopIteration` :: The loop catches that, and ends.
- It starts again :: An iterator only goes forward.

? What's the difference between an iterable and an iterator?
+ You can ask an iterable for a new iterator, again and again. The iterator is what moves :: The book and the bookmark.
- They're two words for the same thing :: A list is an iterable, but `next(a_list)` gives an error.
- An iterator is always a list :: It often has no list behind it at all.
```
