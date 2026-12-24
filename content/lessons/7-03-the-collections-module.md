---
id: 7.3
title: The collections module
summary: Four special containers that save you work: Counter, defaultdict, deque and namedtuple.
before: lists, tuples and dictionaries (module 3)
related: 3.4, 3.5, 5.10, 8.5, how-to/find-the-most-common-item
source: GE093 | Python documentation | Python Software Foundation | library, collections | https://docs.python.org/3/library/collections.html
source: GE111 | Python 3 Module of the Week | Doug Hellmann | collections, Container Data Types | https://pymotw.com/3/collections/index.html
source: GE109 | Python Like You Mean It | Ryan Soklaski | Data Structures (Part III): Sets & the Collections Module | https://www.pythonlikeyoumeanit.com/Module2_EssentialsOfPython/DataStructures_III_Sets_and_More.html
---

## What it is and when to use it

Lists, tuples, sets and dictionaries are enough for nearly everything. But some small jobs come back so often that Python has a special container for them. They're in the module `collections`:

| Container | For |
|---|---|
| `Counter` | counting things |
| `defaultdict` | grouping things |
| `deque` | adding and removing at both ends |
| `namedtuple` | a tuple whose positions have names |

You can do all of it with an ordinary dictionary or list too. These are shorter, faster, and they tell the reader what you're up to.

## The syntax

```syntax
from collections import Counter, defaultdict, deque, namedtuple

counts = Counter(words)
groups = defaultdict(list)
queue = deque([1, 2, 3], maxlen=5)
Point = namedtuple("Point", "x y")
---
Counter(words) :: A dictionary with each item and how often it occurs.
defaultdict(list) :: A dictionary that makes an empty list for every new key.
deque([1, 2, 3], maxlen=5) :: Quick at both ends. With `maxlen`, the oldest falls off when it's full.
namedtuple("Point", "x y") :: Makes a small class: `Point(3, 4).x` is 3.
```

```values "Counter"
from collections import Counter
c = Counter("banana")
---
c["a"] :: 3 :: how often
c["z"] :: 0 :: no error for something that isn't there
c.most_common(2) :: [('a', 3), ('n', 2)] :: the top two
c.total() :: 6 :: everything together
c + Counter("ab") :: Counter({'a': 4, 'b': 2, 'n': 2}) :: added up
c - Counter("nan") :: Counter({'a': 2, 'b': 1}) :: what's left over
```

```values "deque"
from collections import deque
d = deque([1, 2, 3])
---
(d.append(4), d.appendleft(0), list(d))[-1] :: [0, 1, 2, 3, 4] :: add at the right, or at the left
(d.pop(), d.popleft()) :: (4, 0) :: take from the right, or from the left
(d.rotate(1), list(d))[-1] :: [3, 1, 2] :: turn it round
```

## Examples

### Count

```python "The most used words"
from collections import Counter

text = "the cat and the dog and the bird"
counts = Counter(text.split())

for word, times in counts.most_common(2):
    print(f"{word}: {times}")

counts.update(["cat", "cat"])
print(counts["cat"], counts["fish"])
```
```output
the: 3
and: 2
3 0
```

### Group

```python "Who's in which team?"
from collections import defaultdict

players = [("Ana", "red"), ("Bo", "blue"), ("Cleo", "red"), ("Dee", "green")]

teams = defaultdict(list)
for name, team in players:
    teams[team].append(name)

print(dict(teams))
```
```output
{'red': ['Ana', 'Cleo'], 'blue': ['Bo'], 'green': ['Dee']}
```

With an ordinary dictionary, `teams[team]` gives a `KeyError` for the first player of a team. You'd have to check for that each time, or write `teams.setdefault(team, []).append(name)`.

The thing between the brackets is a function that makes the first value. `defaultdict(int)` starts at 0, and `defaultdict(set)` with an empty set.

### The last few

```python "A short memory"
from collections import deque

recent = deque(maxlen=3)
for page in ["home", "news", "sport", "weather", "contact"]:
    recent.append(page)
print(list(recent))

line = deque(["Ana", "Bo"])
line.append("Cleo")
print("Next:", line.popleft(), "- then:", list(line))
```
```output
['sport', 'weather', 'contact']
Next: Ana - then: ['Bo', 'Cleo']
```

Taking something from the *front* of a list is slow, because everything behind it has to move up. For a waiting line, a `deque` is the right thing ([[8.5|lesson 8.5]]).

### A realistic one: a report from a list of sales

```python "All four together"
from collections import Counter, defaultdict, deque, namedtuple

Sale = namedtuple("Sale", "day product amount")

sales = [
    Sale("mon", "tea", 5), Sale("mon", "cake", 2), Sale("tue", "tea", 7),
    Sale("wed", "pie", 1), Sale("wed", "tea", 4), Sale("wed", "cake", 3),
]

per_product = Counter()
per_day = defaultdict(set)
for sale in sales:
    per_product[sale.product] += sale.amount
    per_day[sale.day].add(sale.product)

print("Best:", per_product.most_common(1)[0])
print("Different products:", {day: len(products) for day, products in per_day.items()})

window = deque(maxlen=2)
for sale in sales:
    if sale.product == "tea":
        window.append(sale.amount)
print("Last two for tea:", list(window), "average", sum(window) / len(window))
print(sales[0])
```
```output
Best: ('tea', 16)
Different products: {'mon': 2, 'tue': 1, 'wed': 3}
Last two for tea: [7, 4] average 5.5
Sale(day='mon', product='tea', amount=5)
```

> **Try this:** add the price to `Sale`, and find the product with the highest turnover.

## Common mistakes

### Looking makes a key

```python wrong "Where does cola come from?"
from collections import defaultdict

stock = defaultdict(int)
stock["tea"] = 5
if stock["cola"] == 0:
    print("no cola")
print(dict(stock))
```
```output
no cola
{'tea': 5, 'cola': 0}
```

A `defaultdict` makes the key as soon as you ask for it. To look without making it, use `stock.get("cola", 0)` or `"cola" in stock`. A `Counter` doesn't have this problem.

### Calling the function

```python wrong "It wants the function itself"
from collections import defaultdict

groups = defaultdict([])
```
```output
Traceback (most recent call last):
  File "main.py", line 3, in <module>
    groups = defaultdict([])
TypeError: first argument must be callable or None
```

Write `defaultdict(list)`, without brackets behind `list`. It's called again for each new key.

### Changing a namedtuple

```python wrong "It's still a tuple"
from collections import namedtuple

Point = namedtuple("Point", "x y")
p = Point(3, 4)
p.x = 10
```
```output
Traceback (most recent call last):
  File "main.py", line 5, in <module>
    p.x = 10
    ^^^
AttributeError: can't set attribute
```

Make a new one: `p._replace(x=10)`. If you want to change things, or add methods and types, a data class is the better choice ([[5.10|lesson 5.10]]). A namedtuple is handy for something small that still has to work as a tuple.

## Exercises

::: exercise letters-in-common "Can you make the word?"
Write `can_make(word, letters)`. It returns `True` if you can make the word with those letters, and use each letter only as often as you have it. `can_make("noon", "nono")` is true, and `can_make("noon", "nope")` isn't.

```starter
def can_make(word, letters):
    return set(word) <= set(letters)

print(can_make("noon", "nono"), can_make("noon", "nope"))
```
hint: Make a `Counter` of both.
hint: `Counter(word) - Counter(letters)` is what you're missing. An empty Counter counts as false.
```solution
from collections import Counter

def can_make(word, letters):
    return not Counter(word) - Counter(letters)

print(can_make("noon", "nono"), can_make("noon", "nope"))
```
`Counter(word) <= Counter(letters)` works as well.

```tests
# Enough letters
assert can_make("noon", "nono") is True and can_make("tea", "xaetz") is True
# Not enough of one letter
assert can_make("noon", "nope") is False, "There's only one n and one o in nope."
# No letters needed
assert can_make("", "abc") is True
```
```wrong
def can_make(word, letters):
    return all(letter in letters for letter in word) and len(word) <= len(letters)
```
:::

::: exercise index-words "On which page?"
Write `make_index(pages)`. `pages` is a list of texts, and the first one is page 1. Return an ordinary dictionary with each word in small letters, and a sorted list of the pages it's on, without doubles.

```starter
def make_index(pages):
    return {}

print(make_index(["Tea and cake", "tea tea", "Cake"]))
```
hint: `defaultdict(set)` with page numbers in the sets, so there are no doubles.
hint: At the end: `{word: sorted(numbers) for word, numbers in index.items()}`.
```solution
from collections import defaultdict

def make_index(pages):
    index = defaultdict(set)
    for number, text in enumerate(pages, start=1):
        for word in text.lower().split():
            index[word].add(number)
    return {word: sorted(numbers) for word, numbers in index.items()}

print(make_index(["Tea and cake", "tea tea", "Cake"]))
```

```tests
# Three pages
_got = make_index(["Tea and cake", "tea tea", "Cake"])
assert _got == {"tea": [1, 2], "and": [1], "cake": [1, 3]}, f"I got {_got}."
# An ordinary dictionary
assert type(_got) is dict, "Return an ordinary dictionary, not a defaultdict."
assert make_index([]) == {}
```
```wrong
from collections import defaultdict

def make_index(pages):
    index = defaultdict(list)
    for number, text in enumerate(pages, start=1):
        for word in text.lower().split():
            index[word].append(number)
    return dict(index)
```
:::

::: exercise moving-average "A moving average"
Write a generator `moving_average(numbers, size)`. After each number, it yields the average of the last `size` numbers. At the beginning, there are fewer. For `[2, 4, 6, 8]` and size 2, that's 2, 3, 5 and 7.

```starter
def moving_average(numbers, size):
    for number in numbers:
        yield number

print(list(moving_average([2, 4, 6, 8], 2)))
```
hint: `deque(maxlen=size)` remembers the last ones by itself.
```solution
from collections import deque

def moving_average(numbers, size):
    window = deque(maxlen=size)
    for number in numbers:
        window.append(number)
        yield sum(window) / len(window)

print(list(moving_average([2, 4, 6, 8], 2)))
```

```tests
# Size 2
assert list(moving_average([2, 4, 6, 8], 2)) == [2, 3, 5, 7], f"I got {list(moving_average([2, 4, 6, 8], 2))}."
# Size 3
assert list(moving_average([3, 3, 9, 0], 3)) == [3, 3, 5, 4], f"For [3, 3, 9, 0] with size 3 I got {list(moving_average([3, 3, 9, 0], 3))}."
# Size 1 changes nothing
assert list(moving_average([1, 5], 1)) == [1, 5]
```
```wrong
def moving_average(numbers, size):
    for i in range(len(numbers)):
        yield sum(numbers[i:i + size]) / len(numbers[i:i + size])
```
:::

## Quiz

```quiz
? What does this print?
| from collections import Counter
| c = Counter([1, 1, 2])
| print(c[1], c[9])
- `2` and an error :: A `Counter` gives 0 for what isn't there.
+ `2 0` :: Two ones, and no nines.
- `1 9` :: Between the square brackets is the item, and you get how often.

? You want to group names by their first letter. Which one fits best?
+ `defaultdict(list)` :: A new list for each new letter.
- `Counter` :: That only tells how many there are.
- `deque` :: That's for a line, not for groups.

? What does a `deque(maxlen=2)` do if you add a third item?
- It gives an error :: Nothing goes wrong.
- It refuses the new item :: The new one does get in.
+ The oldest one falls off :: So it always holds the last two.
```
