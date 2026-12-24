---
id: 3.10
title: Functions as values
summary: Hand a function to another function, sort by anything you like, and use lambda, any and all.
before: functions, lists, tuples and comprehensions (module 2 and lessons 3.1 to 3.9)
related: 2.7, 3.2, 3.9, 6.4, 6.5, how-to/sort-a-list-of-dictionaries, syntax/functions
source: GE023 | Composing Programs, 3rd edition | John DeNero | section 1.6, Higher-Order Functions (the first two parts) | https://composingprograms.com/3ed/higher-order-functions
source: GE093 | Python documentation | Python Software Foundation | Sorting techniques | https://docs.python.org/3/howto/sorting.html
source: GE093 | Python documentation | Python Software Foundation | the built-in functions any, all, map, filter, max and sorted | https://docs.python.org/3/library/functions.html
---

## What it is and when to use it

A function is a value, just like a number or a list. You can give it a second name, put it in a dictionary, and hand it to another function.

The last one is the most useful. Think of asking someone to sort a pile of photos. They know how to sort. What they need from you is the rule: by date, by size, or by place. In Python you give that rule as a function.

You'll meet it whenever you:

- sort or find the best by something other than the value itself
- want to choose what to do from a menu or a table
- use a library that asks "what should I call when this happens?", such as a button in a window

## The syntax

### With or without brackets

```syntax
rule = len
size = len("tea")
---
rule = len :: Without brackets: the function itself. Now `rule` is a second name for it, and nothing has run.
len("tea") :: With brackets: run it, and use the answer.
```

### Give a rule to sort by

```syntax
def last_letter(word):
    return word[-1]

result = sorted(words, key=last_letter)
---
key=last_letter :: Python calls this function once for every item, and sorts by the answers. The items themselves don't change.
```

### A small function without a name

```syntax
result = sorted(words, key=lambda word: word[-1])
---
lambda word: word[-1] :: The same function, written on the spot. Before the colon are the parameters, and after it the answer. There's no `return`.
```

Use `lambda` for one short expression that you need in only one place. If it needs a name or an explanation, write a `def`.

### Functions that take a rule, or a row of answers

```values "On a whole collection"
words = ["pear", "fig", "banana"]
n = [3, -1, 8]
---
sorted(words, key=len) :: ['fig', 'pear', 'banana'] :: from short to long
max(words, key=len) :: 'banana' :: the longest word
min(n, key=abs) :: -1 :: the one closest to zero
any(x < 0 for x in n) :: True :: is at least one negative?
all(x < 0 for x in n) :: False :: are they all negative?
all([]) :: True :: nothing in here says no
list(map(abs, n)) :: [3, 1, 8] :: the function, applied to every item
list(filter(str.isalpha, "a1b")) :: ['a', 'b'] :: only the items that get a yes
```

`map` and `filter` do the same as a comprehension. Most people find `[abs(x) for x in n]` easier to read, but you'll see both.

## Examples

### Sort by the second part

```python "The best score first"
scores = [("Ana", 12), ("Bo", 30), ("Cleo", 21)]

ranking = sorted(scores, key=lambda pair: pair[1], reverse=True)
for place, (name, score) in enumerate(ranking, start=1):
    print(place, name, score)
```
```output
1 Bo 30
2 Cleo 21
3 Ana 12
```

### Functions in a dictionary

```python "A small calculator"
def add(a, b):
    return a + b

def times(a, b):
    return a * b

actions = {"+": add, "x": times}

for line in ["3 + 4", "6 x 7"]:
    left, sign, right = line.split()
    action = actions[sign]
    print(line, "=", action(int(left), int(right)))
```
```output
3 + 4 = 7
6 x 7 = 42
```

`actions[sign]` gives a function, and the brackets after `action` run it. To add a sign, you add one line to the dictionary. There's no row of `if`s to extend.

### Your own function that takes a rule

```python "Do something with every item"
def show_all(items, make_text):
    for item in items:
        print("-", make_text(item))

show_all([1.5, 20], lambda n: f"{n:.2f} euro")
show_all(["tea", "cake"], str.upper)
```
```output
- 1.50 euro
- 20.00 euro
- TEA
- CAKE
```

`show_all` doesn't know what the text will look like. It only knows that it can call `make_text` with one item and gets a string back.

### A realistic one: sort by two things

```python "By team, and then by age"
players = [
    {"name": "Ana", "team": "red", "age": 31},
    {"name": "Bo", "team": "blue", "age": 24},
    {"name": "Cleo", "team": "red", "age": 19},
    {"name": "Dee", "team": "blue", "age": 40},
]

players.sort(key=lambda p: (p["team"], p["age"]))
for p in players:
    print(f"{p['team']:<6}{p['age']:>3} {p['name']}")

oldest = max(players, key=lambda p: p["age"])
print("Oldest:", oldest["name"])
print("Any under 18?", any(p["age"] < 18 for p in players))
```
```output
blue   24 Bo
blue   40 Dee
red    19 Cleo
red    31 Ana
Oldest: Dee
Any under 18? False
```

The rule returns a tuple. Tuples are compared from left to right, so the team comes first, and the age decides within a team.

> **Try this:** within a team, put the oldest first. A minus sign in front of the age is enough.

## Common mistakes

### Brackets where they don't belong

```python wrong "This runs the function too early"
def by_length(word):
    return len(word)

print(sorted(["pear", "fig"], key=by_length()))
```
```output
Traceback (most recent call last):
  File "main.py", line 4, in <module>
    print(sorted(["pear", "fig"], key=by_length()))
                                      ~~~~~~~~~^^
TypeError: by_length() missing 1 required positional argument: 'word'
```

With brackets, you call `by_length` yourself, without a word. Give the function, and let `sorted` call it:

```python fixed "Only the name"
def by_length(word):
    return len(word)

print(sorted(["pear", "fig"], key=by_length))
```
```output
['fig', 'pear']
```

### Expecting `max` with `key` to give the key

```python wrong "Where's the number?"
words = ["pear", "banana"]
longest = max(words, key=len)
print(longest + 1)
```
```output
Traceback (most recent call last):
  File "main.py", line 3, in <module>
    print(longest + 1)
          ~~~~~~~~^~~
TypeError: can only concatenate str (not "int") to str
```

`key` only decides who wins. You get the item, not the value it was compared by:

```python fixed "Ask for the length separately"
words = ["pear", "banana"]
longest = max(words, key=len)
print(longest, len(longest))
```
```output
banana 6
```

### Printing a `map`

```python wrong "Not a list yet"
numbers = map(int, ["1", "2"])
print(len(numbers))
```
```output
Traceback (most recent call last):
  File "main.py", line 2, in <module>
    print(len(numbers))
          ~~~^^^^^^^^^
TypeError: object of type 'map' has no len()
```

`map` and `filter` hand out their items one at a time, when someone asks. Turn them into a list if you need the length, or want to go through them twice:

```python fixed "Now it's a list"
numbers = list(map(int, ["1", "2"]))
print(len(numbers), numbers)
```
```output
2 [1, 2]
```

## Exercises

::: exercise sort-by-price "From cheap to expensive"
Write `by_price(products)`. `products` is a list of dictionaries with `"name"` and `"price"`. Return a new list, from the lowest price to the highest.

```starter
def by_price(products):
    return products

shop = [{"name": "lamp", "price": 40}, {"name": "pen", "price": 2}, {"name": "cup", "price": 8}]
print(by_price(shop))
```
hint: `sorted` takes a `key`: a function that gets one product and returns its price.
hint: `lambda product: product["price"]`
```solution
def by_price(products):
    return sorted(products, key=lambda product: product["price"])

shop = [{"name": "lamp", "price": 40}, {"name": "pen", "price": 2}, {"name": "cup", "price": 8}]
print(by_price(shop))
```

```tests
# The pen comes first and the lamp last
_s = [{"name": "lamp", "price": 40}, {"name": "pen", "price": 2}, {"name": "cup", "price": 8}]
assert [p["name"] for p in by_price(_s)] == ["pen", "cup", "lamp"], f"I got {[p['name'] for p in by_price(_s)]}."
# The original list keeps its order
assert [p["name"] for p in _s] == ["lamp", "pen", "cup"], "Return a new list, and leave the original as it was."
```
```wrong
def by_price(products):
    return sorted(products, key=lambda product: product["name"])
```
:::

::: exercise apply-twice "Do it twice"
Write `twice(function, value)`. It calls `function` with `value`, calls it again with the result, and returns that.

```starter
def twice(function, value):
    return value

print(twice(lambda n: n + 3, 10))
print(twice(str.title, "hello"))
```
hint: `function(value)` is the first result.
hint: Give that to the function again: `function(function(value))`.
```solution
def twice(function, value):
    return function(function(value))

print(twice(lambda n: n + 3, 10))
print(twice(str.title, "hello"))
```

```tests
# 10 + 3 + 3
assert twice(lambda n: n + 3, 10) == 16, f"I got {twice(lambda n: n + 3, 10)}."
# It works for any function
assert twice(lambda s: s + "!", "hi") == "hi!!", f"I got {twice(lambda s: s + '!', 'hi')!r}."
```
```wrong
def twice(function, value):
    return function(value) * 2
```
:::

::: exercise password-rules "Password rules"
Write `is_ok(password)` that returns `True` if the password has at least 8 characters, at least one digit, and no spaces. Use `any` or `all` instead of a loop.

```starter
def is_ok(password):
    return len(password) >= 8

print(is_ok("sunflower7"))
print(is_ok("sun flower7"))
```
hint: `any(c.isdecimal() for c in password)` says if there's a digit in it.
hint: For the spaces, `" " not in password` is enough. Connect the three with `and`.
```solution
def is_ok(password):
    return (len(password) >= 8
            and any(c.isdecimal() for c in password)
            and " " not in password)

print(is_ok("sunflower7"))
print(is_ok("sun flower7"))
```

```tests
# This one is fine
assert is_ok("sunflower7") is True, f"For `sunflower7` I got {is_ok('sunflower7')}."
# Too short, no digit, or a space
assert (is_ok("sun7"), is_ok("sunflowers"), is_ok("sun flower7")) == (False, False, False), f"I got {is_ok('sun7')}, {is_ok('sunflowers')} and {is_ok('sun flower7')}."
```
```wrong
def is_ok(password):
    return len(password) >= 8 and all(c.isdecimal() for c in password) and " " not in password
```
:::

## Quiz

```quiz
? What does this print?
| f = max
| print(f(3, 8))
- `3` :: `f` is another name for `max`.
+ `8` :: `f` leads to the same function as `max`.
- An error, because `f` isn't a function :: A name can lead to a function.

? What does this print?
| print(sorted([-3, 1, 2], key=abs))
- `[-3, 1, 2]` :: The order is decided by 3, 1 and 2.
+ `[1, 2, -3]` :: Sorted by distance from zero. The items keep their minus sign.
- `[1, 2, 3]` :: `key` never changes the items.

? What does this print?
| print(any([0, "", 5]))
+ `True` :: 5 counts as true, and one is enough.
- `False` :: That's what `all` would say.
- `5` :: `any` answers with True or False.

? When do you write a `def` instead of a `lambda`?
- When the function has two parameters :: A lambda can have several: `lambda a, b: a + b`.
+ When it needs more than one expression, or a name that explains it :: A lambda is for something small that's used once.
- When you use it as a `key` :: Both work.
```
