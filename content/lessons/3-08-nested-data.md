---
id: 3.8
title: Nested data
summary: Lists of dictionaries, tables and other data inside data, and how to get to what you need.
before: lists, dictionaries and copying (lessons 3.1, 3.5 and 3.6)
related: 3.5, 3.6, 3.9, 3.12, 4.9, how-to/sort-a-list-of-dictionaries, syntax/collections
source: GE142 | Think Python, 3rd edition | Allen B. Downey | chapter 10, Dictionaries, and chapter 11, Tuples | https://allendowney.github.io/ThinkPython/chap11.html
source: GE011 | Automate the Boring Stuff with Python, 3rd edition | Al Sweigart | chapter 7, the sections on nested dictionaries and lists | https://automatetheboringstuff.com/3e/chapter7.html
source: GE093 | Python documentation | Python Software Foundation | tutorial, section 5.1.4, Nested list comprehensions | https://docs.python.org/3/tutorial/datastructures.html#nested-list-comprehensions
---

## What it is and when to use it

Real data is rarely one flat list. A web shop has customers, every customer has orders, and every order has products. In Python you build that from what you know: lists and dictionaries, inside each other. That's called **nested** data.

The most common shapes are:

- a **list of dictionaries**: many things with the same properties, like the rows of a table
- a **list of lists**: a grid, such as a chessboard or a seating plan
- a **dictionary of dictionaries** or of lists: look something up, and find a whole record or a group

Data from the internet and from files usually has one of these shapes, so you'll see them everywhere.

## The syntax

### Go in step by step

```syntax
people = [{"name": "Ana", "pets": ["cat", "dog"]}, {"name": "Bo", "pets": []}]
pet = people[0]["pets"][1]
---
people :: A list with two dictionaries.
people[0] :: The first one: Ana's dictionary.
people[0]["pets"] :: The value of `"pets"` in it: a list.
people[0]["pets"][1] :: The second item of that list: `"dog"`.
```

Read it from left to right. After every step, ask what you have now: a list needs a position, a dictionary needs a key.

### A grid

```syntax
grid = [[1, 2, 3], [4, 5, 6]]
value = grid[1][2]
grid[0][0] = 9
---
grid[1] :: The second row, `[4, 5, 6]`.
grid[1][2] :: The third item in that row: 6. First the row, then the column.
grid[0][0] = 9 :: Changes the item in the first row and first column.
```

## Examples

### A table

```python "Rows with the same keys"
books = [
    {"title": "Dune", "pages": 612, "read": True},
    {"title": "Emma", "pages": 474, "read": False},
    {"title": "Ulysses", "pages": 730, "read": False},
]

for book in books:
    if not book["read"]:
        print(f"{book['title']:<10}{book['pages']:>5} pages")

books[1]["read"] = True
print(books[1])
```
```output
Emma        474 pages
Ulysses     730 pages
{'title': 'Emma', 'pages': 474, 'read': True}
```

You can spread it over lines as you like, because Python knows it isn't finished until the brackets close. Note the quotes in `book['title']`: single ones, inside an f-string with double ones. Since Python 3.12 you may use the same kind, but this also works in older versions.

### A dictionary of dictionaries

```python "Look up a whole record"
staff = {
    "ana": {"room": 12, "languages": ["Spanish", "English"]},
    "bo": {"room": 7, "languages": ["Danish"]},
}

print(staff["ana"]["room"])
staff["bo"]["languages"].append("German")

for name, info in staff.items():
    print(name, "speaks", " and ".join(info["languages"]))
```
```output
12
ana speaks Spanish and English
bo speaks Danish and German
```

### Print a grid

```python "Seats in a small theatre"
seats = [
    [".", ".", "X", "."],
    ["X", "X", ".", "."],
    [".", ".", ".", "."],
]

seats[2][1] = "X"

for number, row in enumerate(seats, start=1):
    print(number, " ".join(row), "free:", row.count("."))
```
```output
1 . . X . free: 3
2 X X . . free: 2
3 . X . . free: 3
```

### A realistic one: data with gaps

```python "Not everyone filled in everything"
answers = [
    {"name": "Ana", "address": {"city": "Lima", "street": "Main St 1"}},
    {"name": "Bo", "address": {}},
    {"name": "Cleo"},
]

for person in answers:
    city = person.get("address", {}).get("city", "unknown")
    print(person["name"], "-", city)
```
```output
Ana - Lima
Bo - unknown
Cleo - unknown
```

`get("address", {})` gives an empty dictionary if there's no address, and then the second `get` still works. That's a handy way to walk through data that isn't complete.

> **Try this:** count how many people live in each city, with `"unknown"` as one of the cities.

## Common mistakes

### A step in the wrong order

```python wrong "A list doesn't have a key"
people = [{"name": "Ana"}, {"name": "Bo"}]
print(people["name"])
```
```output
Traceback (most recent call last):
  File "main.py", line 2, in <module>
    print(people["name"])
          ~~~~~~^^^^^^^^
TypeError: list indices must be integers or slices, not str
```

`people` is a list, so first choose which person. If you're lost, print one step at a time, or `type(...)` of it.

```python fixed "First the position, then the key"
people = [{"name": "Ana"}, {"name": "Bo"}]
print(people[0]["name"])
for person in people:
    print(person["name"])
```
```output
Ana
Ana
Bo
```

### A grid with the same row three times

```python wrong "One change, three rows"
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

`* 3` on the outside doesn't make three rows. It puts the same row in the list three times. Make a new row in every round of a loop:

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

[[3.6|Lesson 3.6]] shows what's going on here.

### Everything on one line

```python wrong "Hard to read and hard to repair"
data = {"shops": [{"name": "North", "sales": [3, 5]}, {"name": "South", "sales": [8, 1]}]}
print(data["shops"][0]["name"], sum(data["shops"][0]["sales"]))
print(data["shops"][1]["name"], sum(data["shops"][1]["sales"]))
```
```output
North 8
South 9
```

Give the parts a name on the way in:

```python fixed "One step at a time"
data = {"shops": [{"name": "North", "sales": [3, 5]}, {"name": "South", "sales": [8, 1]}]}
for shop in data["shops"]:
    print(shop["name"], sum(shop["sales"]))
```
```output
North 8
South 9
```

## Exercises

::: exercise deep "Find the way in"
Use **one** expression for each `print`, and print from `trip`: the name of the second stop, the number of nights at the first, and the last food of the second.

```starter
trip = {
    "who": "Ana",
    "stops": [
        {"city": "Rome", "nights": 3, "food": ["pizza", "gelato"]},
        {"city": "Naples", "nights": 2, "food": ["pasta", "fish", "coffee"]},
    ],
}

print(trip["who"])
```
hint: `trip["stops"]` is a list, and `trip["stops"][1]` is the second stop.
hint: The last item of a list is at position -1.
```solution
trip = {
    "who": "Ana",
    "stops": [
        {"city": "Rome", "nights": 3, "food": ["pizza", "gelato"]},
        {"city": "Naples", "nights": 2, "food": ["pasta", "fish", "coffee"]},
    ],
}

print(trip["stops"][1]["city"])
print(trip["stops"][0]["nights"])
print(trip["stops"][1]["food"][-1])
```

```tests
# Naples, 3 and coffee
assert _output.split() == ["Naples", "3", "coffee"], f"I got {_output.split()}."
# You looked them up
_o = _with('"Naples"', '"Pisa"', '"nights": 3', '"nights": 5', '"coffee"', '"tea"')["_output"]
assert _o.split() == ["Pisa", "5", "tea"], "Get the answers out of `trip`, so they change when the data changes."
```
```wrong
print("Naples")
print(3)
print("coffee")
```
:::

::: exercise unpaid "Who still has to pay?"
Write `unpaid_total(orders)`. `orders` is a list of dictionaries with `"amount"` and `"paid"`. Return the total of the orders that aren't paid. In some orders, `"paid"` is missing: those aren't paid either.

```starter
def unpaid_total(orders):
    return 0

orders = [
    {"amount": 20, "paid": True},
    {"amount": 35, "paid": False},
    {"amount": 10},
]
print(unpaid_total(orders))
```
hint: `order.get("paid", False)` gives `False` if the key is missing.
```solution
def unpaid_total(orders):
    total = 0
    for order in orders:
        if not order.get("paid", False):
            total += order["amount"]
    return total

orders = [
    {"amount": 20, "paid": True},
    {"amount": 35, "paid": False},
    {"amount": 10},
]
print(unpaid_total(orders))
```

```tests
# 35 and 10 make 45
assert unpaid_total([{"amount": 20, "paid": True}, {"amount": 35, "paid": False}, {"amount": 10}]) == 45, "35 isn't paid, and 10 doesn't say. Together that's 45."
# Everything paid is 0
assert unpaid_total([{"amount": 5, "paid": True}]) == 0 and unpaid_total([]) == 0, "If nothing is open, return 0."
```
```wrong
def unpaid_total(orders):
    total = 0
    for order in orders:
        if order.get("paid") == False:
            total += order["amount"]
    return total
```
:::

::: exercise columns "Add up the columns"
Write `column_totals(table)`. `table` is a list of rows that are all equally long. Return a list with the total of each column.

```starter
def column_totals(table):
    return table[0]

print(column_totals([[1, 2, 3], [10, 20, 30]]))
```
hint: Start with a list of zeros, one for each column: `[0] * len(table[0])`.
hint: Go through every row with `enumerate`, and add each number to the total at the same position.
```solution
def column_totals(table):
    totals = [0] * len(table[0])
    for row in table:
        for column, number in enumerate(row):
            totals[column] += number
    return totals

print(column_totals([[1, 2, 3], [10, 20, 30]]))
```

```tests
# 11, 22 and 33
assert column_totals([[1, 2, 3], [10, 20, 30]]) == [11, 22, 33], f"I got {column_totals([[1, 2, 3], [10, 20, 30]])}."
# It works for three rows of two
assert column_totals([[1, 0], [1, 5], [1, 1]]) == [3, 6], f"I got {column_totals([[1, 0], [1, 5], [1, 1]])}."
# The table isn't changed
_t = [[1, 2], [3, 4]]
column_totals(_t)
assert _t == [[1, 2], [3, 4]], "Your function changed the table."
```
```wrong
def column_totals(table):
    totals = []
    for row in table:
        totals.append(sum(row))
    return totals
```
:::

## Quiz

```quiz
? What does this print?
| a = [[1, 2], [3, 4], [5, 6]]
| print(a[1][0])
- `2` :: That's row 0, column 1.
+ `3` :: Row 1 is `[3, 4]`, and its first item is 3.
- `4` :: That's `a[1][1]`.

? What does this print?
| d = {"a": {"b": [7, 8]}}
| print(d["a"]["b"][-1])
- `7` :: Position -1 is the last item.
+ `8` :: First `"a"`, then `"b"`, then the last of the list.
- `[7, 8]` :: There's one more step.

? `info` is a list of dictionaries. How do you get all the names?
- `info["name"]` :: A list needs a position, not a key.
+ Go through it: `for row in info: print(row["name"])` :: Each round gives you one dictionary.
- `info.name` :: That isn't how dictionaries or lists work.
```
