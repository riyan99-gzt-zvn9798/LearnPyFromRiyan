---
id: 3.11
title: Flexible arguments
summary: Functions that take any number of arguments, and the trap with a list as a default value.
before: default and keyword arguments, tuples and dictionaries (lessons 2.9, 3.4 and 3.5)
related: 2.9, 3.4, 3.6, 6.5, syntax/functions
source: GE013 | Beyond the Basic Stuff with Python | Al Sweigart | chapter 10, Writing Effective Functions (the section on * and **) | https://inventwithpython.com/beyond/chapter10.html
source: GE013 | Beyond the Basic Stuff with Python | Al Sweigart | chapter 8, Common Python Gotchas | https://inventwithpython.com/beyond/chapter8.html
source: GE093 | Python documentation | Python Software Foundation | tutorial, sections 4.9.1 and 4.9.4 to 4.9.5 | https://docs.python.org/3/tutorial/controlflow.html#arbitrary-argument-lists
source: GE142 | Think Python, 3rd edition | Allen B. Downey | chapter 11, Tuples (the section on argument packing) | https://allendowney.github.io/ThinkPython/chap11.html
---

## What it is and when to use it

`print` takes one thing, or five, or none. How does it do that? With a star in its list of parameters, and you can do the same.

There are two sides to it:

- **In a definition**, a star collects: `def f(*args)` takes any number of arguments and puts them in one tuple.
- **In a call**, a star spreads out: `f(*items)` takes a list apart and gives each item as a separate argument.

Two stars do the same for arguments with a name. They work with a dictionary.

Use it in your own functions when "any number" makes sense, as in `total(3, 5, 8)`. You'll need it more often to pass arguments on to another function, and to call a function with values that are in a list or a dictionary already.

## The syntax

### Collect

```syntax
def note(title, *lines, **details):
    print(title, lines, details)
---
title :: A normal parameter. Every call has to give it.
*lines :: All other arguments without a name, as a tuple. People often call it `args`.
**details :: All other arguments with a name, as a dictionary. Often called `kwargs`, for "keyword arguments".
```

### Spread out

```syntax
sides = [3, 4]
box = {"width": 3, "height": 4}
area(*sides)
area(**box)
---
area(*sides) :: The same as `area(3, 4)`.
area(**box) :: The same as `area(width=3, height=4)`. The keys must be names of parameters.
```

### A default that can change

```syntax
def add_item(item, basket=None):
    if basket is None:
        basket = []
    basket.append(item)
    return basket
---
basket=None :: Never use `[]` or `{}` as a default. Use `None`...
basket = [] :: ...and make a new list inside the function, for every call that needs one.
```

The next part shows why.

## See it happen

```visual "The default list that remembers"
def add(x, box=[]):
    box.append(x)
    return box

a = add(1)
b = add(2)
---
- Python makes the function, and the default list with it.
- The first call doesn't give a `box`, so the name leads to that default list.
- 1 goes into the list.
- The function hands back the list itself, not a copy.
- `a` leads to the default list.
- The second call gets the same list, and the 1 is still in it.
- 2 is added. `a` changes too, because it's the same list.
- The same list is handed back again.
- `a` and `b` are two names for one list. That's not what anyone wanted.
```

A default value is made **once**, when Python reads the `def`. It isn't made again for each call. A number or a string can't change, so there it doesn't matter. A list can.

## Examples

### Any number of arguments

```python "An average of whatever you give it"
def average(*numbers):
    if not numbers:
        return 0
    return sum(numbers) / len(numbers)

print(average(4, 8))
print(average(1, 2, 3, 4, 5))
print(average())
```
```output
6.0
3.0
0
```

Inside the function, `numbers` is a normal tuple. If the caller gives nothing, it's an empty one.

### Spread out a list

```python "One line, with commas"
names = ["Ana", "Bo", "Cleo"]

print(names)
print(*names)
print(*names, sep=", ")

first = [1, 2]
second = [3, 4]
print([*first, 99, *second])
```
```output
['Ana', 'Bo', 'Cleo']
Ana Bo Cleo
Ana, Bo, Cleo
[1, 2, 99, 3, 4]
```

A star works in a new list too, as in the last line. In the same way, `{**a, **b}` joins two dictionaries.

### Named extras

```python "Details of any kind"
def describe(name, **details):
    print(name)
    for key, value in details.items():
        print(f"  {key}: {value}")

describe("Lamp", colour="red", height=40)
describe("Pen")

settings = {"colour": "blue", "price": 2}
describe("Cup", **settings)
```
```output
Lamp
  colour: red
  height: 40
Pen
Cup
  colour: blue
  price: 2
```

### A realistic one: a function around another function

```python "Pass everything on"
import time

def timed(function, *args, **kwargs):
    """Call a function, and return its answer and whether it was quick."""
    start = time.perf_counter()
    answer = function(*args, **kwargs)
    seconds = time.perf_counter() - start
    return answer, seconds < 1

print(timed(max, 3, 9, 5))
print(timed(sorted, ["b", "c", "a"], reverse=True))
```
```output
(9, True)
(['c', 'b', 'a'], True)
```

`timed` doesn't need to know which arguments the other function takes. It collects them all with stars, and spreads them out again in the call. You'll see this pattern in [[6.5|decorators]].

> **Try this:** let `timed` print the name of the function as well. Every function has it: `function.__name__`.

## Common mistakes

### A list as a default value

```python wrong "Bo gets Ana's shopping"
def add_item(item, basket=[]):
    basket.append(item)
    return basket

ana = add_item("tea")
bo = add_item("soap")
print(ana)
print(bo)
```
```output
['tea', 'soap']
['tea', 'soap']
```

Both calls use the one list that was made with the function. Use `None`, and make a new list inside:

```python fixed "Everyone their own basket"
def add_item(item, basket=None):
    if basket is None:
        basket = []
    basket.append(item)
    return basket

ana = add_item("tea")
bo = add_item("soap")
print(ana)
print(bo)
```
```output
['tea']
['soap']
```

### Forgetting the star in the call

```python wrong "One argument instead of two"
def area(width, height):
    return width * height

sides = [3, 4]
print(area(sides))
```
```output
Traceback (most recent call last):
  File "main.py", line 5, in <module>
    print(area(sides))
          ~~~~^^^^^^^
TypeError: area() missing 1 required positional argument: 'height'
```

```python fixed "Take the list apart"
def area(width, height):
    return width * height

sides = [3, 4]
print(area(*sides))
```
```output
12
```

### Hiding what a function needs

```python wrong "Which names does it want?"
def book_room(**details):
    print(details["name"], "books room", details["room"])

book_room(name="Ana", rom=12)
```
```output
Traceback (most recent call last):
  File "main.py", line 4, in <module>
    book_room(name="Ana", rom=12)
    ~~~~~~~~~^^^^^^^^^^^^^^^^^^^^
  File "main.py", line 2, in book_room
    print(details["name"], "books room", details["room"])
                                         ~~~~~~~^^^^^^^^
KeyError: 'room'
```

The spelling mistake is found late, or never. If you know which arguments there are, name them. Then Python checks them for you, and it even helps with the spelling:

```python wrong "A much better message"
def book_room(name, room):
    print(name, "books room", room)

book_room(name="Ana", rom=12)
```
```output
Traceback (most recent call last):
  File "main.py", line 4, in <module>
    book_room(name="Ana", rom=12)
    ~~~~~~~~~^^^^^^^^^^^^^^^^^^^^
TypeError: book_room() got an unexpected keyword argument 'rom'. Did you mean 'room'?
```

## Exercises

::: exercise longest-word "The longest one"
Write `longest(*words)`. It takes any number of words and returns the longest. Without any words, it returns an empty string.

```starter
def longest(*words):
    return words

print(longest("pie", "chocolate", "tea"))
print(longest())
```
hint: `words` is a tuple. `max(words, key=len)` finds the longest.
hint: `max` of an empty tuple is an error, unless you add `default=""`.
```solution
def longest(*words):
    return max(words, key=len, default="")

print(longest("pie", "chocolate", "tea"))
print(longest())
```

```tests
# chocolate is the longest
assert longest("pie", "chocolate", "tea") == "chocolate", f"I got {longest('pie', 'chocolate', 'tea')!r}."
# One word, or none
assert (longest("hi"), longest()) == ("hi", ""), f"I got {longest('hi')!r} and {longest()!r}."
```
```wrong
def longest(*words):
    return max(words, default="")
```
:::

::: exercise make-tag "Make a piece of HTML"
Web pages are made of pieces like `<a href="home" class="big">Go</a>`. Write `tag(name, text, **options)`, so that `tag("a", "Go", href="home")` returns `<a href="home">Go</a>`. Without options, `tag("b", "Hi")` returns `<b>Hi</b>`.

```starter
def tag(name, text, **options):
    return f"<{name}>{text}</{name}>"

print(tag("b", "Hi"))
print(tag("a", "Go", href="home"))
```
hint: `options` is a dictionary. Go through its `items()`.
hint: For each pair, add ` key="value"` to a string, with a space in front.
```solution
def tag(name, text, **options):
    extra = ""
    for key, value in options.items():
        extra += f' {key}="{value}"'
    return f"<{name}{extra}>{text}</{name}>"

print(tag("b", "Hi"))
print(tag("a", "Go", href="home"))
```

```tests
# Without options
assert tag("b", "Hi") == "<b>Hi</b>", f"I got {tag('b', 'Hi')}."
# With one option
assert tag("a", "Go", href="home") == '<a href="home">Go</a>', f"I got {tag('a', 'Go', href='home')}."
# With two options, in the order you gave them
assert tag("img", "", src="x.png", alt="A cat") == '<img src="x.png" alt="A cat"></img>', f"I got {tag('img', '', src='x.png', alt='A cat')}."
```
```wrong
def tag(name, text, **options):
    extra = ""
    for key, value in options.items():
        extra += f'{key}="{value}"'
    return f"<{name}{extra}>{text}</{name}>"
```
:::

::: exercise repair-default "Repair the memory"
`log` should make a new list for each call that doesn't bring one. Repair it.

```starter
def log(message, entries=[]):
    entries.append(message)
    return entries

print(log("start"))
print(log("other"))
```
hint: Make the default `None`.
hint: In the function: if `entries is None`, make an empty list.
```solution
def log(message, entries=None):
    if entries is None:
        entries = []
    entries.append(message)
    return entries

print(log("start"))
print(log("other"))
```
Use `is None`, and not `if not entries`. An empty list that the caller gave you is a list that should be used.

```tests
# Every call without a list starts empty
assert log("a") == ["a"] and log("b") == ["b"], "The second call still remembers the first."
# A list that you give is used
_mine = ["x"]
assert log("y", _mine) == ["x", "y"], "If the caller gives a list, add to that one."
# An empty list that you give is used too
_empty = []
log("z", _empty)
assert _empty == ["z"], "Test with `is None`. An empty list counts as false as well."
```
```wrong
def log(message, entries=None):
    if not entries:
        entries = []
    entries.append(message)
    return entries
```
:::

## Quiz

```quiz
? What does this print?
| def f(*args):
|     print(args)
| f(1, 2)
- `[1, 2]` :: The star collects in a tuple here.
+ `(1, 2)` :: All arguments, in one tuple.
- `1 2` :: That would be `print(*args)`.

? What does this print?
| def f(a, b=2, *args):
|     return a + b + len(args)
| print(f(1, 1, 5, 5))
- `12` :: `len(args)` is the number of extras, not their sum.
+ `4` :: `a` and `b` are 1, and two arguments are left.
- `5` :: `b` gets the second argument, so the default isn't used.

? What does this print?
| def f(x, seen=[]):
|     seen.append(x)
|     return len(seen)
| f("a")
| print(f("b"))
- `1` :: The default list was made only once, so it still has the `"a"` in it.
+ `2` :: Both calls use the same list.
- `0` :: Each call adds something.

? What does `f(**{"a": 1})` mean?
+ The same as `f(a=1)` :: Two stars turn a dictionary into named arguments.
- The same as `f({"a": 1})` :: That would give the dictionary as one argument.
- The same as `f("a", 1)` :: The keys become names, not values.
```
