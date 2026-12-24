---
id: 3.5
title: Dictionaries
summary: Look things up by name instead of by position, and count and group with them.
before: lists, tuples and loops (lessons 3.1 to 3.4)
related: 3.1, 3.4, 3.7, 3.8, 3.9, 7.1, how-to/copy-a-list-or-dictionary, syntax/collections
source: GE142 | Think Python, 3rd edition | Allen B. Downey | chapter 10, Dictionaries | https://allendowney.github.io/ThinkPython/chap10.html
source: GE093 | Python documentation | Python Software Foundation | tutorial, section 5.5, Dictionaries | https://docs.python.org/3/tutorial/datastructures.html#dictionaries
source: GE109 | Python Like You Mean It | Ryan Soklaski | Data Structures (Part II): Dictionaries | https://www.pythonlikeyoumeanit.com/Module2_EssentialsOfPython/DataStructures_II_Dictionaries.html
source: GE013 | Beyond the Basic Stuff with Python | Al Sweigart | chapter 6, the section on get() and setdefault() | https://inventwithpython.com/beyond/chapter6.html
---

## What it is and when to use it

In a list you find things by position. That's fine for "the third stop", but not for "the phone number of Ana". You don't want to remember that Ana is number 17.

A **dictionary** holds pairs: a **key** to look something up with, and the **value** that belongs to it. A phone book is one: the names are the keys, and the numbers are the values. So is a price list, and a form with fields such as name, age and city.

Use a dictionary when:

- you have a name, a code or a word, and want what belongs to it
- you want to count things ("how often does each word occur?")
- you want to group things ("who's in which team?")
- you want to describe one thing with several properties

Looking up a key is fast. It takes about the same time with ten pairs as with a million.

## The syntax

### Make one, read it, change it

```syntax
prices = {"tea": 2, "cake": 4}
cost = prices["tea"]
prices["soup"] = 5
prices["tea"] = 3
del prices["cake"]
---
{"tea": 2, "cake": 4} :: Curly brackets, with a colon between each key and its value.
prices["tea"] :: The value that belongs to this key.
prices["soup"] = 5 :: A new key, so a pair is added.
prices["tea"] = 3 :: This key exists, so its value is replaced. Every key occurs only once.
del prices["cake"] :: Removes the pair.
```

### Look something up safely

```values "What a dictionary can tell you"
ages = {"Ana": 30, "Bo": 8}
---
ages["Bo"] :: 8 :: the value for this key
ages["Cleo"] :: KeyError :: this key isn't there
ages.get("Cleo") :: None :: `get` doesn't mind
ages.get("Cleo", 0) :: 0 :: and you can say what to answer instead
"Ana" in ages :: True :: is this a key?
30 in ages :: False :: `in` looks at the keys only
30 in ages.values() :: True :: but you can ask for the values
len(ages) :: 2 :: how many pairs
list(ages) :: ['Ana', 'Bo'] :: the keys, in the order you added them
max(ages.values()) :: 30 :: the highest value
```

### Go through all of them

```syntax
for name, age in ages.items():
    print(name, age)
---
ages.items() :: All pairs. Each one is a tuple, so you can unpack it.
name, age :: The key and its value.
```

`for name in ages:` gives only the keys, and `for age in ages.values():` only the values.

### What can be a key?

Strings, numbers and tuples: values that can't change. A list can't be a key. The values can be anything at all, also lists and other dictionaries.

## See it happen

```visual "Counting letters"
word = "noon"
seen = {}
for c in word:
    seen[c] = seen.get(c, 0) + 1
---
- A word with two different letters in it.
- An empty dictionary, to count in.
- The first letter is an `n`.
- `get` finds no `n`, so it answers 0. With 1 added, the count is 1.
- Then an `o`.
- That's a new key as well, so a second pair arrives.
- Another `o`.
- Now `get` finds a 1. The pair is already there, so only its value changes.
- And another `n`.
- Its count goes to 2.
- No letters are left. The dictionary knows how often each one came by.
```

## Examples

### A price list

```python "What does it cost?"
prices = {"tea": 2.00, "coffee": 2.50, "cake": 4.00}

print(prices["cake"])
prices["soup"] = 5.50
prices["tea"] = 2.20

for product, price in prices.items():
    print(f"{product:<8}{price:.2f}")
```
```output
4.0
tea     2.20
coffee  2.50
cake    4.00
soup    5.50
```

### Count

```python "How often does each word occur?"
text = "the cat and the dog and the bird"

counts = {}
for word in text.split():
    counts[word] = counts.get(word, 0) + 1

print(counts)
print("the:", counts["the"])
```
```output
{'the': 3, 'cat': 1, 'and': 2, 'dog': 1, 'bird': 1}
the: 3
```

The line in the loop does it all. `get` gives the count so far, or 0 if the word is new. Then 1 is added, and the result is stored.

### Group

```python "Who's in which team?"
players = [("Ana", "red"), ("Bo", "blue"), ("Cleo", "red"), ("Dee", "blue")]

teams = {}
for name, team in players:
    if team not in teams:
        teams[team] = []
    teams[team].append(name)

for team, names in teams.items():
    print(team, "->", ", ".join(names))
```
```output
red -> Ana, Cleo
blue -> Bo, Dee
```

Every value is a list. The first time a team comes by, it gets an empty list. After that, there's always a list to append to. `", ".join(names)` makes one text of the names, with a comma in between.

### A realistic one: a shopping basket

```python "Check the order, and add it up"
prices = {"apple": 0.40, "bread": 2.80, "milk": 1.30}
order = {"apple": 6, "milk": 2, "honey": 1}

total = 0
missing = []
for product, amount in order.items():
    price = prices.get(product)
    if price is None:
        missing.append(product)
        continue
    total += price * amount
    print(f"{amount} x {product:<8}{price * amount:6.2f}")

print(f"Total{total:15.2f}")
if missing:
    print("We don't have:", ", ".join(missing))
```
```output
6 x apple     2.40
2 x milk      2.60
Total           5.00
We don't have: honey
```

> **Try this:** add a dictionary `stock` that says how many there are of each product, and don't sell more than that.

## Common mistakes

### Asking for a key that isn't there

```python wrong "Nobody called Dee"
phones = {"Ana": "0123", "Bo": "0456"}
print(phones["Dee"])
```
```output
Traceback (most recent call last):
  File "main.py", line 2, in <module>
    print(phones["Dee"])
          ~~~~~~^^^^^^^
KeyError: 'Dee'
```

If it's normal that a key is missing, use `get` or test with `in`. If it means that something is wrong, let the error happen: it tells you where to look.

```python fixed "Say what to do without one"
phones = {"Ana": "0123", "Bo": "0456"}
print(phones.get("Dee", "unknown"))
```
```output
unknown
```

### Adding to a key that doesn't exist yet

```python wrong "Zero plus one, but there's no zero"
counts = {}
counts["tea"] += 1
```
```output
Traceback (most recent call last):
  File "main.py", line 2, in <module>
    counts["tea"] += 1
    ~~~~~~^^^^^^^
KeyError: 'tea'
```

`+=` first has to read the old value. `get` with a 0 solves it:

```python fixed "Start from 0"
counts = {}
counts["tea"] = counts.get("tea", 0) + 1
print(counts)
```
```output
{'tea': 1}
```

### Looking for a value with `in`

```python wrong "It's in there, isn't it?"
capitals = {"France": "Paris", "Peru": "Lima"}
print("Lima" in capitals)
```
```output
False
```

```python fixed "Ask for the values"
capitals = {"France": "Paris", "Peru": "Lima"}
print("Lima" in capitals.values())
```
```output
True
```

If you do this often, you may have the dictionary the wrong way around.

### Removing pairs while you go through them

```python wrong "The dictionary moves under your feet"
stock = {"tea": 0, "cake": 4, "soup": 0}
for product in stock:
    if stock[product] == 0:
        del stock[product]
```
```output
Traceback (most recent call last):
  File "main.py", line 2, in <module>
    for product in stock:
                   ^^^^^
RuntimeError: dictionary changed size during iteration
```

Go through a separate list of the keys:

```python fixed "A list of the keys first"
stock = {"tea": 0, "cake": 4, "soup": 0}
for product in list(stock):
    if stock[product] == 0:
        del stock[product]
print(stock)
```
```output
{'cake': 4}
```

## Exercises

::: exercise phone-book "A phone book"
Write `find_number(book, name)`. It returns the number that belongs to the name, and the text `"not found"` if the name isn't there.

```starter
def find_number(book, name):
    return book[name]

book = {"Ana": "0123", "Bo": "0456"}
print(find_number(book, "Bo"))
print(find_number(book, "Cleo"))
```
hint: `get` takes a second argument: the answer if the key is missing.
```solution
def find_number(book, name):
    return book.get(name, "not found")

book = {"Ana": "0123", "Bo": "0456"}
print(find_number(book, "Bo"))
print(find_number(book, "Cleo"))
```

```tests
# It finds Bo
assert find_number({"Bo": "0456"}, "Bo") == "0456", "For Bo it should return `0456`."
# It doesn't stop when someone is missing
assert find_number({"Bo": "0456"}, "Cleo") == "not found", f"For Cleo I got {find_number({'Bo': '0456'}, 'Cleo')!r}."
```
```wrong
def find_number(book, name):
    return book.get(name)
```
:::

::: exercise count-letters "Which letters are in it?"
Write `letter_counts(text)`. It returns a dictionary with every **letter** in the text and how often it occurs. Capitals count as small letters, and everything that isn't a letter is left out.

```starter
def letter_counts(text):
    counts = {}
    return counts

print(letter_counts("Hello, Leo!"))
```
hint: Go through `text.lower()`, and use `isalpha()` to see if something is a letter.
hint: The counting line is `counts[letter] = counts.get(letter, 0) + 1`.
```solution
def letter_counts(text):
    counts = {}
    for letter in text.lower():
        if letter.isalpha():
            counts[letter] = counts.get(letter, 0) + 1
    return counts

print(letter_counts("Hello, Leo!"))
```

```tests
# Hello, Leo!
assert letter_counts("Hello, Leo!") == {"h": 1, "e": 2, "l": 3, "o": 2}, f"I got {letter_counts('Hello, Leo!')}."
# Nothing to count
assert letter_counts("123 !") == {}, "Digits, spaces and signs aren't letters."
```
```wrong
def letter_counts(text):
    counts = {}
    for letter in text.lower():
        counts[letter] = counts.get(letter, 0) + 1
    return counts
```
:::

::: exercise turn-around "Turn it around"
`rooms` says which room each person is in. Write `people_by_room(rooms)`, which returns a dictionary with each room, and a list of the people in it.

```starter
def people_by_room(rooms):
    result = {}
    return result

print(people_by_room({"Ana": 12, "Bo": 7, "Cleo": 12}))
```
hint: Go through `rooms.items()` to get each person and room.
hint: If the room isn't in `result` yet, give it an empty list. Then append the person.
```solution
def people_by_room(rooms):
    result = {}
    for person, room in rooms.items():
        if room not in result:
            result[room] = []
        result[room].append(person)
    return result

print(people_by_room({"Ana": 12, "Bo": 7, "Cleo": 12}))
```
You can shorten the middle to `result.setdefault(room, []).append(person)`. `setdefault` gives back the value for a key, and stores the second argument first if the key is new.

```tests
# Ana and Cleo share room 12
assert people_by_room({"Ana": 12, "Bo": 7, "Cleo": 12}) == {12: ["Ana", "Cleo"], 7: ["Bo"]}, f"I got {people_by_room({'Ana': 12, 'Bo': 7, 'Cleo': 12})}."
# No people, no rooms
assert people_by_room({}) == {}, "For an empty dictionary, return an empty one."
```
```wrong
def people_by_room(rooms):
    result = {}
    for person, room in rooms.items():
        result[room] = [person]
    return result
```
:::

::: exercise most-common "The favourite"
Write `favourite(votes)`. `votes` is a list of names. Return the name with the most votes. If two have the same number, return the one that got its first vote earlier.

```starter
def favourite(votes):
    return votes[0]

print(favourite(["tea", "soup", "cake", "soup"]))
```
hint: Count the votes in a dictionary first.
hint: Then go through the pairs, and remember the name with the highest count so far.
```solution
def favourite(votes):
    counts = {}
    for name in votes:
        counts[name] = counts.get(name, 0) + 1
    best = None
    for name, count in counts.items():
        if best is None or count > counts[best]:
            best = name
    return best

print(favourite(["tea", "soup", "cake", "soup"]))
```
A dictionary keeps the order in which the keys were added. So with `>`, the earlier one stays when the counts are equal.

```tests
# soup has two votes
assert favourite(["tea", "soup", "cake", "soup"]) == "soup", f"I got {favourite(['tea', 'soup', 'cake', 'soup'])!r}."
# With equal votes, the first one wins
assert favourite(["b", "a", "a", "b"]) == "b", f"For b, a, a, b I got {favourite(['b', 'a', 'a', 'b'])!r}."
# One vote is enough
assert favourite(["x"]) == "x", "With one vote, that's the winner."
```
```wrong
def favourite(votes):
    counts = {}
    for name in votes:
        counts[name] = counts.get(name, 0) + 1
    best = None
    for name, count in counts.items():
        if best is None or count >= counts[best]:
            best = name
    return best
```
:::

## Quiz

```quiz
? What does this print?
| d = {"a": 1, "b": 2}
| d["a"] = 5
| print(len(d))
- `3` :: The key `"a"` exists already, so its value is replaced.
+ `2` :: Still two keys.
- `5` :: That's the new value of `"a"`.

? What does this print?
| d = {"x": 3}
| print(d.get("y", 0) + d.get("x", 0))
+ `3` :: `"y"` is missing, so that's 0. `"x"` is there, so that's 3.
- `0` :: The second argument is only used if the key is missing.
- A `KeyError` :: That's what `d["y"]` would give. `get` never does.

? Which of these can be a key?
- `[1, 2]` :: A list can change, so it can't be a key.
+ `(1, 2)` :: A tuple can't change.
- `{"a": 1}` :: A dictionary can change too.

? What does this print?
| d = {"a": 1}
| for x in d:
|     print(x)
- `1` :: That's the value. For the values, use `d.values()`.
+ `a` :: A plain loop goes through the keys.
- `('a', 1)` :: That's what `d.items()` gives.
```
