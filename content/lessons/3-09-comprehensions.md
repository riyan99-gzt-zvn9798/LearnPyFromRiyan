---
id: 3.9
title: Comprehensions
summary: Build a list, dictionary or set from another collection in one readable line.
before: loops over lists and dictionaries (lessons 3.3, 3.5 and 3.7)
related: 3.3, 3.5, 3.7, 3.10, 6.2, how-to/filter-a-list, syntax/collections
source: GE109 | Python Like You Mean It | Ryan Soklaski | Generators & Comprehension Expressions | https://www.pythonlikeyoumeanit.com/Module2_EssentialsOfPython/Generators_and_Comprehensions.html
source: GE093 | Python documentation | Python Software Foundation | tutorial, sections 5.1.3 to 5.1.5 | https://docs.python.org/3/tutorial/datastructures.html#list-comprehensions
---

## What it is and when to use it

You've written this pattern many times now: make an empty list, go through another one, and append something in every round. Python has a short form for it, the **comprehension**.

```python "Four lines, or one"
prices = [4, 10, 7]

doubled = []
for price in prices:
    doubled.append(price * 2)

also_doubled = [price * 2 for price in prices]
print(doubled, also_doubled)
```
```output
[8, 20, 14] [8, 20, 14]
```

Use it to make a **new collection from an old one**: change every item, keep only some of them, or both. If you want to **do** something for each item, such as print it, keep the normal loop.

## The syntax

```syntax
big = [price * 2 for price in prices if price > 5]
---
price * 2 :: What goes into the new list, for each item. It comes first, although it's worked out last.
for price in prices :: Where the items come from.
if price > 5 :: Which items take part. You can leave this out.
```

Read it like this: "the double of each price, for the prices above 5".

### Dictionaries and sets too

```values "The brackets decide what you get"
words = ["tea", "cake", "pie"]
---
[len(w) for w in words] :: [3, 4, 3] :: square brackets: a list
{len(w) for w in words} :: {3, 4} :: curly brackets: a set, so no doubles
{w: len(w) for w in words} :: {'tea': 3, 'cake': 4, 'pie': 3} :: with a colon: a dictionary
[w for w in words if "e" in w] :: ['tea', 'cake', 'pie'] :: only a filter
[w.upper() for w in words if len(w) == 3] :: ['TEA', 'PIE'] :: a filter and a change
sum(len(w) for w in words) :: 10 :: inside a function you don't need the square brackets
```

### Choosing between two values

An `if` at the end says which items take part. If you want **every** item, but a different result for some, put `if ... else` at the front:

```values "At the front or at the end"
n = [5, -2, 8]
---
[x for x in n if x > 0] :: [5, 8] :: some items are left out
[x if x > 0 else 0 for x in n] :: [5, 0, 8] :: all items stay, some change
```

## See it happen

```visual "The same as a loop"
n = [1, 2, 3]
out = []
for x in n:
    if x != 2:
        out.append(x * 10)
short = [x * 10 for x in n if x != 2]
---
- The numbers to start from.
- The long way starts with an empty list. A comprehension makes that list itself.
- The first item. In the short form, this is the part `for x in n`.
- 1 isn't 2, so it may take part. That's `if x != 2` in the short form.
- 10 is added. That's `x * 10`, at the front of the short form.
- The second item.
- It's 2, so nothing is added.
- The third item.
- It may take part.
- 30 is added.
- The loop is done.
- The comprehension does all of this in one line, and gives an equal list.
```

## Examples

### Change every item

```python "Clean up what people typed"
typed = ["  ana", "BO ", " cleo  "]
names = [name.strip().title() for name in typed]
print(names)
```
```output
['Ana', 'Bo', 'Cleo']
```

### Keep only some

```python "Long words"
text = "a comprehension is a short way to build a list"
long_words = [word for word in text.split() if len(word) > 4]
print(long_words)
print(len(long_words), "of", len(text.split()))
```
```output
['comprehension', 'short', 'build']
3 of 10
```

### Make a dictionary

```python "Pairs from two lists"
names = ["Ana", "Bo", "Cleo"]
scores = [7, 9, 4]

results = {name: score for name, score in zip(names, scores)}
passed = {name: score for name, score in results.items() if score >= 6}
print(results)
print(passed)
```
```output
{'Ana': 7, 'Bo': 9, 'Cleo': 4}
{'Ana': 7, 'Bo': 9}
```

To make a dictionary from pairs without changing anything, `dict(zip(names, scores))` is shorter still.

### A realistic one: from raw lines to data

```python "Read a small table"
lines = """apple,0.40,120
bread,2.80,15
honey,6.50,0""".splitlines()

rows = [line.split(",") for line in lines]
products = [
    {"name": name, "price": float(price), "stock": int(stock)}
    for name, price, stock in rows
]
available = [p["name"] for p in products if p["stock"] > 0]
value = sum(p["price"] * p["stock"] for p in products)

print(available)
print(f"In stock: {value:.2f}")
```
```output
['apple', 'bread']
In stock: 90.00
```

Three small steps with clear names. You may spread a comprehension over several lines, as in the second one.

> **Try this:** make a dictionary that gives the price for each name.

## Common mistakes

### Using it to do something

```python wrong "A list of Nones"
result = [print(n) for n in [1, 2]]
print(result)
```
```output
1
2
[None, None]
```

It works, but it builds a list that nobody wants. For doing things, write a loop:

```python fixed "A normal loop"
for n in [1, 2]:
    print(n)
```
```output
1
2
```

### `else` in the wrong place

```python wrong "An if at the end has no else"
numbers = [4, -1, 6]
print([n for n in numbers if n > 0 else 0])
```
```output
  File "main.py", line 2
    print([n for n in numbers if n > 0 else 0])
                                       ^^^^
SyntaxError: invalid syntax
```

With `else`, it's about which value to use, and that belongs at the front:

```python fixed "To the front with it"
numbers = [4, -1, 6]
print([n if n > 0 else 0 for n in numbers])
```
```output
[4, 0, 6]
```

### Too much in one line

```python wrong "Can you read this?"
orders = [{"items": [("tea", 2), ("cake", 1)]}, {"items": [("tea", 1)]}]
print({n: sum(a for o in orders for m, a in o["items"] if m == n) for n in {m for o in orders for m, a in o["items"]} if n != "cake"})
```
```output
{'tea': 3}
```

If you have to read it twice, write a loop. Nobody will think less of you:

```python fixed "Longer, and clearer"
orders = [{"items": [("tea", 2), ("cake", 1)]}, {"items": [("tea", 1)]}]
totals = {}
for order in orders:
    for name, amount in order["items"]:
        if name != "cake":
            totals[name] = totals.get(name, 0) + amount
print(totals)
```
```output
{'tea': 3}
```

## Exercises

::: exercise squares "Rewrite the loop"
Make the same list with **one** comprehension: the squares of the even numbers from 1 to 10.

```starter
squares = []
for n in range(1, 11):
    if n % 2 == 0:
        squares.append(n * n)

print(squares)
```
hint: What was in `append(...)` comes first.
hint: Then the `for` line, and then the `if` line, both without a colon.
```solution
squares = [n * n for n in range(1, 11) if n % 2 == 0]
print(squares)
```

```tests
# The same five squares
assert squares == [4, 16, 36, 64, 100], f"I got {squares}."
# It's a comprehension
assert "append" not in _source, "Do it without `append`."
```
```wrong
squares = [n * n for n in range(1, 11)]
print(squares)
```
:::

::: exercise initials "Usernames"
Write `usernames(people)`. `people` is a list of tuples with a first and a last name. Make a list of usernames: the first letter of the first name, and the whole last name, all in small letters. Use a comprehension.

```starter
def usernames(people):
    return []

print(usernames([("Ana", "Lopez"), ("Bo", "Smith")]))
```
hint: You can unpack in a comprehension: `for first, last in people`.
hint: One username is `(first[0] + last).lower()`.
```solution
def usernames(people):
    return [(first[0] + last).lower() for first, last in people]

print(usernames([("Ana", "Lopez"), ("Bo", "Smith")]))
```

```tests
# alopez and bsmith
assert usernames([("Ana", "Lopez"), ("Bo", "Smith")]) == ["alopez", "bsmith"], f"I got {usernames([('Ana', 'Lopez'), ('Bo', 'Smith')])}."
# No people, no names
assert usernames([]) == [], "For an empty list, return an empty list."
```
```wrong
def usernames(people):
    return [first[0] + last.lower() for first, last in people]
```
:::

::: exercise cheap "A smaller price list"
Write `sale(prices, limit)`. It returns a new dictionary with only the products that cost less than `limit`, at half the price. Use a dictionary comprehension.

```starter
def sale(prices, limit):
    return prices

print(sale({"cup": 8, "lamp": 40, "pen": 2}, 10))
```
hint: Go through `prices.items()` and unpack the name and the price.
hint: Between curly brackets: `name: price / 2`, then the `for`, then the `if`.
```solution
def sale(prices, limit):
    return {name: price / 2 for name, price in prices.items() if price < limit}

print(sale({"cup": 8, "lamp": 40, "pen": 2}, 10))
```

```tests
# A cup for 4 and a pen for 1
assert sale({"cup": 8, "lamp": 40, "pen": 2}, 10) == {"cup": 4, "pen": 1}, f"I got {sale({'cup': 8, 'lamp': 40, 'pen': 2}, 10)}."
# A price equal to the limit isn't below it
assert sale({"cup": 10}, 10) == {}, "10 isn't less than 10."
# The original prices stay the same
_p = {"cup": 8}
sale(_p, 10)
assert _p == {"cup": 8}, "Your function changed the original dictionary."
```
```wrong
def sale(prices, limit):
    return {name: price / 2 for name, price in prices.items() if price / 2 < limit}
```
:::

::: exercise flatten "From rows to one list"
Write `flatten(rows)`, which turns a list of lists into one long list. You can use a comprehension with two `for`s, or a loop.

```starter
def flatten(rows):
    return rows

print(flatten([[1, 2], [3], [], [4, 5]]))
```
hint: As a loop: for every row, for every item in that row, append the item.
hint: As a comprehension, the two `for`s are in the same order as in the loop: `[item for row in rows for item in row]`.
```solution
def flatten(rows):
    return [item for row in rows for item in row]

print(flatten([[1, 2], [3], [], [4, 5]]))
```

```tests
# One list with 1 to 5
assert flatten([[1, 2], [3], [], [4, 5]]) == [1, 2, 3, 4, 5], f"I got {flatten([[1, 2], [3], [], [4, 5]])}."
# It works for words too
assert flatten([["a"], ["b", "c"]]) == ["a", "b", "c"], f"I got {flatten([['a'], ['b', 'c']])}."
```
```wrong
def flatten(rows):
    return [row[0] for row in rows if row]
```
:::

## Quiz

```quiz
? What does this print?
| print([n + 1 for n in [1, 2, 3] if n != 2])
- `[2, 3, 4]` :: The 2 is left out.
+ `[2, 4]` :: 1 and 3 take part, and each gets 1 added.
- `[1, 3]` :: The `+ 1` is still done.

? What does this print?
| print({c for c in "eye"} == {"e", "y"})
+ `True` :: It's a set, so the second `e` changes nothing.
- `False` :: Order and doubles don't matter in a set.
- `{'e', 'y'}` :: The `==` makes it a question with yes or no as the answer.

? When is a normal loop better than a comprehension?
- When you want to keep only some of the items :: That's what the `if` is for.
+ When you want to print something for each item :: A comprehension is for building a collection.
- When you want to make a dictionary :: There's a comprehension for that as well.
```
