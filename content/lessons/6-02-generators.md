---
id: 6.2
title: Generators
summary: Functions that give their results one at a time, with `yield`.
before: iterators (lesson 6.1) and functions
related: 6.1, 6.3, 6.7, 8.10
source: GE093 | Python documentation | Python Software Foundation | Functional programming guide, Generators | https://docs.python.org/3/howto/functional.html#generators
source: GE050 | Intermediate Python | Muhammad Yasoob Ullah Khalid | chapter 3, Generators | https://book.pythontips.com/en/latest/generators.html
source: GE023 | Composing Programs | John DeNero | 2.8 Lazy Evaluation | https://composingprograms.com/3ed/pages/28-lazy-evaluation.html
source: GE109 | Python Like You Mean It | Ryan Soklaski | Generators & Comprehension Expressions | https://www.pythonlikeyoumeanit.com/Module2_EssentialsOfPython/Generators_and_Comprehensions.html
---

## What it is and when to use it

A normal function works until it's done, and returns one result. A **generator** hands out a result with `yield`, and then *pauses*. It keeps all its variables. When you ask for the next one, it goes on from that very line.

So you get an iterator, as in the previous lesson, without writing a class.

You'd use one when:

- there's a lot of data, and you only need one piece at a time: the lines of a huge file, millions of records
- you might not need everything: "find the first that fits"
- there's no end: a stream of measurements, or all the prime numbers
- you have several steps after each other: read, clean, filter, count

The word for this is **lazy**: nothing happens until someone asks.

## The syntax

```syntax
def count_up(limit):
    n = 1
    while n <= limit:
        yield n
        n += 1

numbers = count_up(3)
for number in numbers:
    print(number)
---
yield n :: Gives `n` to whoever asks, and pauses here. The next time, it goes on with the line below.
numbers = count_up(3) :: Makes a generator. **Nothing in the function has run yet.**
for number in numbers: :: Asks for the next one, again and again, until the function ends.
```

One `yield` anywhere in a function makes it a generator function.

### Pass on another one

```syntax
def all_pages(books):
    for book in books:
        yield from book
---
yield from book :: The same as `for page in book: yield page`.
```

## See it happen

```visual "Pause and go on"
def pair():
    n = 1
    yield n
    n += 10
    yield n

g = pair()
a = next(g)
b = next(g)
---
- The function is defined.
- Calling it makes a generator. Not a single line in it has run.
- `next(g)` starts it.
- It runs like any function.
- `yield` hands out 1, and pauses. The variable `n` is kept.
- So `a` is 1. The generator is waiting.
- The second `next(g)` goes on, and `n` is still there.
- It continues below the first `yield`.
- The second `yield` hands out 11.
- And that's `b`.
```

## Examples

### It really waits

```python "Who works when?"
def cook():
    print("(making soup)")
    yield "soup"
    print("(making pasta)")
    yield "pasta"
    print("(kitchen closed)")

menu = cook()
print("Nothing cooked yet")
print("Served:", next(menu))
print("Served:", next(menu))
print("Anything else?", next(menu, "no"))
```
```output
Nothing cooked yet
(making soup)
Served: soup
(making pasta)
Served: pasta
(kitchen closed)
Anything else? no
```

### No end

```python "All the powers of two"
def powers_of_two():
    value = 1
    while True:
        yield value
        value *= 2

for value in powers_of_two():
    if value > 1000:
        print("The first one above 1000 is", value)
        break
```
```output
The first one above 1000 is 1024
```

An endless loop is fine here, because the function pauses at every `yield`. The caller decides when it's enough.

### Steps after each other

```python "A pipeline"
def read(lines):
    for line in lines:
        yield line.strip()

def only_errors(lines):
    for line in lines:
        if line.startswith("ERROR"):
            yield line

def messages(lines):
    for line in lines:
        yield line.split(": ", 1)[1]

log = ["INFO: started\n", "ERROR: no paper\n", "INFO: waiting\n", "ERROR: paper jam\n"]
for message in messages(only_errors(read(log))):
    print(message)
```
```output
no paper
paper jam
```

Each step is a small function that you can test by itself. And there's never more than one line on its way through the pipeline, so the log may be as large as you like. Replace `log` with an open file, and it works too.

### A realistic one: look through folders

```given notes/2026/dec.txt "A few files in folders"
Buy a tree.
Call Bo about the tree house.
```

```given notes/2026/nov.txt "Another one"
Rain, rain, rain.
```

```given notes/ideas.txt "And one more"
A tree of all my books?
```

```python "Search in all of them"
from pathlib import Path

def lines_in(folder, pattern="*.txt"):
    """Give (file, line number, line) for every line in every file."""
    for path in sorted(Path(folder).rglob(pattern)):
        with open(path, encoding="utf-8") as file:
            for number, line in enumerate(file, start=1):
                yield path.name, number, line.strip()

def search(folder, word):
    for name, number, line in lines_in(folder):
        if word in line.lower():
            yield f"{name}:{number}: {line}"

for hit in search("notes", "tree"):
    print(hit)

print("First hit only:", next(search("notes", "rain"), "none"))
```
```output
dec.txt:1: Buy a tree.
dec.txt:2: Call Bo about the tree house.
ideas.txt:1: A tree of all my books?
First hit only: nov.txt:1: Rain, rain, rain.
```

For the last line, Python stops reading as soon as it has found something. The file stays open while the generator pauses, and is closed when it ends or is thrown away.

> **Try this:** add a third function that only gives every file once, however many hits it has.

## Common mistakes

### Calling it and expecting something to happen

```python wrong "Nothing is printed"
def greet_all(names):
    for name in names:
        print("Hello,", name)
        yield

greet_all(["Ana", "Bo"])
print("Done")
```
```output
Done
```

Calling the function only makes the generator. Something has to go through it: a `for` loop, `list(...)` or `next(...)`. If you don't hand anything out, use an ordinary function, without `yield`.

### Using it twice

```python wrong "Empty the second time"
def evens(numbers):
    for n in numbers:
        if n % 2 == 0:
            yield n

result = evens([1, 2, 3, 4])
print(sum(result))
print(list(result))
```
```output
6
[]
```

A generator is an iterator, so it's used up after one round. Call the function again, or keep the results in a list.

### `return` with a value

```python wrong "Where's the list?"
def squares(numbers):
    result = []
    for n in numbers:
        result.append(n * n)
        yield n * n
    return result

print(list(squares([1, 2, 3])))
print(len(squares([1, 2, 3])))
```
```output
[1, 4, 9]
Traceback (most recent call last):
  File "main.py", line 9, in <module>
    print(len(squares([1, 2, 3])))
          ~~~^^^^^^^^^^^^^^^^^^^^
TypeError: object of type 'generator' has no len()
```

In a generator, `return` only means "stop". And a generator has no length, because nobody knows yet how many there will be. If you want a list, write an ordinary function that returns one.

## Exercises

::: exercise fizz-generator "Only the long ones"
Write a generator `long_words(text, size)`. It yields every word of the text with at least `size` letters.

```starter
def long_words(text, size):
    return []

print(list(long_words("we make tea and coffee", 4)))
```
hint: Loop over `text.split()`, and `yield` the word if it's long enough.
```solution
def long_words(text, size):
    for word in text.split():
        if len(word) >= size:
            yield word

print(list(long_words("we make tea and coffee", 4)))
```

```tests
# Words of 4 letters or more
assert list(long_words("we make tea and coffee", 4)) == ["make", "coffee"], f"I got {list(long_words('we make tea and coffee', 4))}."
# It's a generator
import types as _types
assert isinstance(long_words("a", 1), _types.GeneratorType), "Use yield, instead of returning a list."
```
```wrong
def long_words(text, size):
    for word in text.split():
        if len(word) > size:
            yield word
```
:::

::: exercise running-total "The balance so far"
Write a generator `running_total(numbers)`. It yields the total after each number. For `[10, -3, 5]`, that's 10, 7 and 12.

```starter
def running_total(numbers):
    yield sum(numbers)

print(list(running_total([10, -3, 5])))
```
hint: Keep a `total`. Add each number to it, and then yield it.
```solution
def running_total(numbers):
    total = 0
    for number in numbers:
        total += number
        yield total

print(list(running_total([10, -3, 5])))
```
Python has this too: `itertools.accumulate`.

```tests
# 10, 7, 12
assert list(running_total([10, -3, 5])) == [10, 7, 12], f"I got {list(running_total([10, -3, 5]))}."
# Nothing in, nothing out
assert list(running_total([])) == []
# It works with an endless stream
from itertools import count as _count, islice as _islice
class _Limited:
    def __init__(self): self.n = 0
    def __iter__(self): return self
    def __next__(self):
        self.n += 1
        if self.n > 50:
            raise AssertionError("Your function first reads everything. Yield after every number.")
        return self.n
assert list(_islice(running_total(_Limited()), 3)) == [1, 3, 6]
```
```wrong
def running_total(numbers):
    numbers = list(numbers)
    for i in range(len(numbers)):
        yield sum(numbers[:i + 1])
```
:::

::: exercise flatten "A list in a list in a list"
Write a generator `flatten(items)`. If an item is a list, it goes into it, however deep. `list(flatten([1, [2, [3, 4]], 5]))` gives `[1, 2, 3, 4, 5]`.

```starter
def flatten(items):
    for item in items:
        yield item

print(list(flatten([1, [2, [3, 4]], 5])))
```
hint: `isinstance(item, list)` tells you if you have to go deeper.
hint: Then the function uses itself: `yield from flatten(item)`.
```solution
def flatten(items):
    for item in items:
        if isinstance(item, list):
            yield from flatten(item)
        else:
            yield item

print(list(flatten([1, [2, [3, 4]], 5])))
```

```tests
# Three deep
assert list(flatten([1, [2, [3, 4]], 5])) == [1, 2, 3, 4, 5], f"I got {list(flatten([1, [2, [3, 4]], 5]))}."
# Texts stay whole, and empty lists disappear
assert list(flatten(["ab", [], ["cd"]])) == ["ab", "cd"], f"I got {list(flatten(['ab', [], ['cd']]))}."
```
```wrong
def flatten(items):
    for item in items:
        if isinstance(item, list):
            yield from item
        else:
            yield item
```
:::

## Quiz

```quiz
? What does this print?
| def f():
|     print("start")
|     yield 1
|
| x = f()
| print("made")
- `start` and then `made` :: Making the generator doesn't run it.
+ `made` :: Nobody asked for a value, so `start` is never printed.
- `made` and then `start` :: There's no `next` or loop after it.

? What does this print?
| def f():
|     yield 1
|     yield 2
|     return
|     yield 3
|
| print(list(f()))
- `[1, 2, 3]` :: `return` stops the generator.
+ `[1, 2]` :: After the `return`, nothing is handed out any more.
- `[]` :: The first two were already given.

? When is a list better than a generator?
- If there's a lot of data :: Then a generator is better.
+ If you need the results several times, or their number :: A generator can only be read once, and has no `len`.
- If you may stop early :: Then a generator saves work.
```
