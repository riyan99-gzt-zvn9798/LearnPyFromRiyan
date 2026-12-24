---
id: 2.7
title: Writing functions
summary: Give a few lines of code a name with `def`, and run them whenever you like.
before: `if`, loops and calling functions like `print` and `len`
related: 2.8, 2.9, 2.10, 2.11, syntax/functions
source: GE011 | Automate the Boring Stuff with Python, 3rd edition | Al Sweigart | chapter 4, Functions | https://automatetheboringstuff.com/3e/chapter4.html
source: GE142 | Think Python, 3rd edition | Allen B. Downey | chapter 3, Functions | https://allendowney.github.io/ThinkPython/chap03.html
source: GE093 | Python documentation | Python Software Foundation | tutorial, section 4.8, Defining functions | https://docs.python.org/3/tutorial/controlflow.html#defining-functions
---

## What it is and when to use it

A **function** is a piece of code with a name. You write it once, and from then on you can run it by typing its name. You've been using other people's functions all along: `print`, `len`, `round`. Now you'll make your own.

Functions help you in three ways:

- **No copies.** If the same five lines appear in three places, a change has to be made three times, and you'll forget one.
- **A name says what happens.** `print_receipt(order)` is quicker to understand than the twelve lines it stands for.
- **Small parts are easier to test.** You can try one function on its own before you use it in a big program.

A good moment to write one is when you're about to copy and paste some code.

## The syntax

### Make a function

```syntax
def greet(name):
    print("Hello,", name)
    print("Nice to see you.")
---
def :: Short for "define": here comes a function.
greet :: The name you choose. The rules are the same as for variables. A verb works well, because a function does something.
(name) :: The **parameter**: a name for what the function will be given. There can be none, one or several.
: :: The block comes next, as with `if` and `for`.
    print("Hello,", name) :: The **body**: the lines that run when you call the function.
```

### Call it

```syntax
greet("Mina")
---
greet :: The name of the function.
("Mina") :: The **argument**: the value for this call. Inside the function, `name` is now `"Mina"`.
```

Two words that are easy to mix up: the **parameter** is the name in the `def` line, and the **argument** is the value you give when you call.

Python reads the `def` block and remembers it, but **doesn't run it**. The body only runs when you call the function, and it runs again for every call.

## Examples

### The same lines, three times

```python "Say it again"
def cheer():
    print("Hip hip...")
    print("Hooray!")

cheer()
cheer()
print("And the last one:")
cheer()
```
```output
Hip hip...
Hooray!
Hip hip...
Hooray!
And the last one:
Hip hip...
Hooray!
```

The brackets are empty, because this function doesn't need any information. They must be there anyway, in the `def` line and in the call.

### Give it something to work with

```python "One parameter"
def greet(name):
    print(f"Hello, {name}!")
    print(f"Your name has {len(name)} letters.")

greet("Mina")
greet("Bartholomew")
```
```output
Hello, Mina!
Your name has 4 letters.
Hello, Bartholomew!
Your name has 11 letters.
```

### More than one parameter

```python "A line of any length"
def draw_line(sign, length):
    print(sign * length)

draw_line("-", 20)
print("Autumn menu")
draw_line("=", 11)
```
```output
--------------------
Autumn menu
===========
```

The first argument goes to the first parameter, and the second to the second.

### A function that calls another

```python "Build a big step out of small ones"
def draw_line(sign, length):
    print(sign * length)

def print_title(title):
    draw_line("*", len(title) + 4)
    print("*", title, "*")
    draw_line("*", len(title) + 4)

print_title("News")
print_title("Weather and traffic")
```
```output
********
* News *
********
***********************
* Weather and traffic *
***********************
```

`print_title` doesn't know how a line is drawn. It only knows who can do it.

### A realistic one: a receipt

```python "Lines that line up"
def print_item(name, price, amount):
    total = price * amount
    print(f"{amount:3} x {name:<12}{total:8.2f}")

def print_receipt(customer):
    print(f"Receipt for {customer}")
    print_item("Coffee", 2.8, 2)
    print_item("Apple pie", 4.25, 1)
    print_item("Tea", 2.4, 3)

print_receipt("Mina Okafor")
```
```output
Receipt for Mina Okafor
  2 x Coffee          5.60
  1 x Apple pie       4.25
  3 x Tea             7.20
```

If you want another column, there's only one line to change.

> **Try this:** add a parameter `currency` to `print_item` that is printed after the price. How many calls do you have to change?

## Common mistakes

### Nothing happens

```python wrong "Made, but never used"
def greet(name):
    print("Hello,", name)
```
```output

```

The function is there, but nobody called it.

```python fixed "Call it"
def greet(name):
    print("Hello,", name)

greet("Ana")
```
```output
Hello, Ana
```

### Calling it before it exists

```python wrong "Python hasn't got that far yet"
greet("Ana")

def greet(name):
    print("Hello,", name)
```
```output
Traceback (most recent call last):
  File "main.py", line 1, in <module>
    greet("Ana")
    ^^^^^
NameError: name 'greet' is not defined
```

Python works from top to bottom. When it gets to the first line, there's no `greet` yet. Put the functions at the top of the file and the calls below them:

```python fixed "First define, then call"
def greet(name):
    print("Hello,", name)

greet("Ana")
```
```output
Hello, Ana
```

### Too few arguments

```python wrong "Where's the length?"
def draw_line(sign, length):
    print(sign * length)

draw_line("-")
```
```output
Traceback (most recent call last):
  File "main.py", line 4, in <module>
    draw_line("-")
    ~~~~~~~~~^^^^^
TypeError: draw_line() missing 1 required positional argument: 'length'
```

Every parameter needs a value. The message even gives you the name of the one that's missing.

```python fixed "One for each"
def draw_line(sign, length):
    print(sign * length)

draw_line("-", 10)
```
```output
----------
```

### Arguments in the wrong order

```python wrong "Who will be 30?"
def introduce(name, age):
    print(f"{name} will be {age} next year.")

introduce(29 + 1, "Ana")
```
```output
30 will be Ana next year.
```

Python can't know that you mixed them up, so there's no error, only nonsense. Follow the order of the `def` line. (In [[2.9|lesson 2.9]] you'll see how to name your arguments, so that the order doesn't matter.)

```python fixed "Same order as the def line"
def introduce(name, age):
    print(f"{name} will be {age} next year.")

introduce("Ana", 29 + 1)
```
```output
Ana will be 30 next year.
```

## Exercises

::: exercise shout "Make it loud"
Write a function `shout(text)` that prints the text in capitals, with an exclamation mark after it. `shout("fire")` prints `FIRE!`.

```starter
def shout(text):
    print(text)

shout("fire")
```
hint: `text.upper()` gives the capitals.
hint: Join the `!` with `+` or use an f-string, so that there's no space in front of it.
```solution
def shout(text):
    print(text.upper() + "!")

shout("fire")
```

```tests
# shout("fire") prints FIRE!
import io as _io, contextlib as _c
def _say(*a):
    _b = _io.StringIO()
    with _c.redirect_stdout(_b):
        shout(*a)
    return _b.getvalue().strip()
assert _say("fire") == "FIRE!", f"I got `{_say('fire')}`."
# It works for other texts
assert _say("Mind the gap") == "MIND THE GAP!", f"For `Mind the gap` I got `{_say('Mind the gap')}`."
```
```wrong
def shout(text):
    print("FIRE!")
```
:::

::: exercise box "A rectangle of stars"
Write a function `rectangle(width, height)` that prints a filled rectangle of `*`. `rectangle(4, 2)` prints two rows of four stars.

```starter
def rectangle(width, height):
    print("*")

rectangle(4, 2)
```
hint: One row is `"*" * width`.
hint: Use a `for` loop with `range(height)` to print the row several times.
```solution
def rectangle(width, height):
    for row in range(height):
        print("*" * width)

rectangle(4, 2)
```

```tests
# rectangle(4, 2) has two rows of four
import io as _io, contextlib as _c
def _draw(*a):
    _b = _io.StringIO()
    with _c.redirect_stdout(_b):
        rectangle(*a)
    return _b.getvalue().split()
assert _draw(4, 2) == ["****", "****"], f"I got {_draw(4, 2)}."
# rectangle(1, 5) has five rows of one
assert _draw(1, 5) == ["*"] * 5, f"I got {_draw(1, 5)}. Are width and height the right way round?"
```
```wrong
def rectangle(width, height):
    for row in range(width):
        print("*" * height)
```
:::

::: exercise no-copies "Get rid of the copies"
These six lines do the same thing three times. Write a function `welcome(name, room)` and call it three times, so that the program prints exactly the same.

```starter
print("Welcome, Ana!")
print("You are in room 12.")
print("Welcome, Bo!")
print("You are in room 7.")
print("Welcome, Cleo!")
print("You are in room 31.")
```
hint: What differs between the three? Those are the parameters.
hint: The body has two `print` lines. After it, there are three calls, not indented.
```solution
def welcome(name, room):
    print(f"Welcome, {name}!")
    print(f"You are in room {room}.")

welcome("Ana", 12)
welcome("Bo", 7)
welcome("Cleo", 31)
```
It isn't much shorter yet, but with thirty guests it would be. And if the text has to change, you change it once.

```tests
# The output is the same as before
assert _output == "Welcome, Ana!\nYou are in room 12.\nWelcome, Bo!\nYou are in room 7.\nWelcome, Cleo!\nYou are in room 31.\n", f"I got:\n{_output}"
# There is a function called `welcome`
assert "welcome" in globals() and callable(welcome), "Make a function with `def welcome(name, room):`."
# It works for someone else
import io as _io, contextlib as _c
_b = _io.StringIO()
with _c.redirect_stdout(_b):
    welcome("Dee", 4)
assert _b.getvalue() == "Welcome, Dee!\nYou are in room 4.\n", f"For welcome('Dee', 4) I got:\n{_b.getvalue()}"
# The text is there only once
assert _source.count("Welcome") == 1, "The word `Welcome` should be in your code only once."
```
```wrong
def welcome(name, room):
    print("Welcome, Ana!")
    print("You are in room 12.")
welcome("Ana", 12)
print("Welcome, Bo!")
print("You are in room 7.")
print("Welcome, Cleo!")
print("You are in room 31.")
```
:::

::: exercise clock "Print the time"
Write a function `print_time(minutes)` that gets a number of minutes since midnight and prints the time with two digits for each part: `print_time(545)` prints `09:05`.

```starter
def print_time(minutes):
    print(minutes)

print_time(545)
```
hint: Whole hours are `minutes // 60`, and what's left is `minutes % 60`.
hint: `f"{hours:02}"` puts a zero in front of a single digit.
```solution
def print_time(minutes):
    hours = minutes // 60
    rest = minutes % 60
    print(f"{hours:02}:{rest:02}")

print_time(545)
```

```tests
# 545 minutes is 09:05
import io as _io, contextlib as _c
def _t(m):
    _b = _io.StringIO()
    with _c.redirect_stdout(_b):
        print_time(m)
    return _b.getvalue().strip()
assert _t(545) == "09:05", f"I got `{_t(545)}`."
# Midnight and one minute before
assert (_t(0), _t(1439)) == ("00:00", "23:59"), f"For 0 I got `{_t(0)}`, and for 1439 I got `{_t(1439)}`."
```
```wrong
def print_time(minutes):
    print(f"{minutes // 60}:{minutes % 60}")
```
:::

## Quiz

```quiz
? What does this print?
| def hello():
|     print("A")
| print("B")
| hello()
- `A` and then `B` :: The body doesn't run where you write it, but where you call it.
+ `B` and then `A` :: The function is only called on the last line.
- `B` :: `hello()` runs the body too.

? In `def area(width, height):`, what are `width` and `height`?
+ Parameters :: They're the names in the `def` line. The values you call it with are the arguments.
- Arguments :: Those are the values in a call, such as the 3 and 4 in `area(3, 4)`.
- Functions :: `area` is the function.

? What does this print?
| def twice(word):
|     print(word + word)
| twice("na")
| twice("ha")
- `nana` :: The function is called twice.
+ `nana` and then `haha` :: Each call runs the body again, with another argument.
- `naha` :: The calls don't know about each other.

? You call `greet` without brackets, on a line of its own: `greet`. What happens?
- The function runs :: It needs brackets for that, even if there's nothing between them.
+ Nothing :: You only mention the function. Python looks at it and moves on.
- You get an error message :: The name exists, so there's nothing wrong with it. It just isn't useful.
```
