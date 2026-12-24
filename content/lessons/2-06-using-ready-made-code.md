---
id: 2.6
title: Using ready-made code
summary: Bring in Python's own toolboxes with `import`, and find out what's in them.
before: calling functions, and `for` (lessons 1.5 and 2.3)
related: 2.7, 4.8, 4.10, 7.4
source: GE011 | Automate the Boring Stuff with Python, 3rd edition | Al Sweigart | chapter 3, the sections on importing modules and sys.exit | https://automatetheboringstuff.com/3e/chapter3.html
source: GE093 | Python documentation | Python Software Foundation | the math module | https://docs.python.org/3/library/math.html
source: GE093 | Python documentation | Python Software Foundation | the random module | https://docs.python.org/3/library/random.html
---

## What it is and when to use it

You don't have to write everything yourself. Python comes with a large set of ready-made code, the **standard library**. It's divided into **modules**: files that belong to one subject. There's one for mathematics, one for random choices, one for dates, one for zip files, and about two hundred more.

They're on your computer already, but not loaded into your program. You bring one in with `import`.

Before you write something that sounds as if everybody needs it, look if there's a module for it. It's been tested by more people than you'll ever meet.

## The syntax

### Bring in a module

```syntax
import math

side = math.sqrt(49)
---
import math :: Loads the module and gives you the name `math`. Put this at the top of your file.
math. :: Says where to look. The dot means "from this module".
sqrt(49) :: The function itself: a square root.
```

### Other ways to write it

| You write | You use it as | When |
|---|---|---|
| `import math` | `math.sqrt(49)` | nearly always |
| `from math import sqrt, pi` | `sqrt(49)` | when you need one or two things often |
| `import statistics as st` | `st.mean(...)` | when the name is long |
| `from math import *` | `sqrt(49)` | avoid it: nobody can see where a name comes from |

### Some useful things in math and random

```values "The math module"
import math
---
math.sqrt(49) :: 7.0 :: square root
math.pi :: 3.141592653589793 :: a value and not a function, so no brackets
math.ceil(4.1) :: 5 :: always up
math.floor(4.9) :: 4 :: always down
math.gcd(12, 18) :: 6 :: the largest number that divides both
math.hypot(3, 4) :: 5.0 :: the long side of a triangle with a square corner
math.isclose(0.1 + 0.2, 0.3) :: True :: equal, apart from a rounding error?
```

| From `random` | Gives |
|---|---|
| `random.randint(1, 6)` | a whole number from 1 to 6, with both ends **included** |
| `random.random()` | a decimal number from 0 up to 1, without 1 |
| `random.choice("abc")` | one of the items |
| `random.uniform(1, 2)` | a decimal number between two others |

## Examples

### A round table

```python "How much cloth do you need?"
import math

width = 1.6
radius = width / 2
area = math.pi * radius ** 2

print(f"The table top is {area:.2f} square metres.")
```
```output
The table top is 2.01 square metres.
```

### Roll the dice

```python "Five throws"
import random

random.seed(3)
for throw in range(5):
    print(random.randint(1, 6), end=" ")
```
```output
2 5 5 2 3 
```

The computer picks the numbers. Normally you'd get different ones each time. `random.seed(3)` makes it always start at the same place, so that the output here is the same as what you see on your screen. Delete that line, and press Run a few times.

### Ask for help

```python "The manual is built in"
import math

help(math.gcd)
```
```output
Help on built-in function gcd in module math:

gcd(*integers)
    Greatest Common Divisor.
```

`help` prints a short description of a function or a whole module. At the prompt it opens in a viewer: press Q to leave it. The [official documentation](https://docs.python.org/3/library/) has the same information, with examples.

### Stop the program

```python "Leave early"
import sys

age = 15
if age < 18:
    print("Sorry, adults only.")
    sys.exit()

print("Welcome!")
```
```output
Sorry, adults only.
```

`sys.exit()` ends the whole program, wherever it is. The last line never runs.

### A realistic one: a game of chance

```python "How often is it a double six?"
import random

random.seed(10)
throws = 10_000
doubles = 0

for throw in range(throws):
    first = random.randint(1, 6)
    second = random.randint(1, 6)
    if first == 6 and second == 6:
        doubles += 1

print(f"Measured: {doubles / throws:.2%}")
print(f"In theory: {1 / 36:.2%}")
```
```output
Measured: 2.88%
In theory: 2.78%
```

Trying something out many times is called a **simulation**. It's a way to find an answer when the formula is hard, or when you don't trust your formula. `:.2%` shows a number as a percentage.

> **Try this:** set `throws` to 100. How far off is the result now?

## Common mistakes

### Forgetting the import

```python wrong "What's math?"
print(math.sqrt(16))
```
```output
Traceback (most recent call last):
  File "main.py", line 1, in <module>
    print(math.sqrt(16))
          ^^^^
NameError: name 'math' is not defined. Did you forget to import 'math'?
```

Python even tells you what you forgot.

```python fixed "First bring it in"
import math

print(math.sqrt(16))
```
```output
4.0
```

### Leaving out the name of the module

```python wrong "sqrt on its own"
import math

print(sqrt(16))
```
```output
Traceback (most recent call last):
  File "main.py", line 3, in <module>
    print(sqrt(16))
          ^^^^
NameError: name 'sqrt' is not defined
```

`import math` gives you one name: `math`. The rest is behind the dot.

```python fixed "Say where it is"
import math

print(math.sqrt(16))
```
```output
4.0
```

### Giving your own file the name of a module

If you save your program as `random.py` and write `import random`, Python finds **your file** first and imports that. You then get an odd message, for example that `random` has no attribute `randint`. Give your file another name, such as `dice.py`.

### Using a random number twice, but asking for it twice too

```python wrong "What was it?"
import random

random.seed(4)
print("You threw", random.randint(1, 6))
if random.randint(1, 6) == 2:
    print("That's a two!")
```
```output
You threw 2
```

Each call makes a new number. The one you test isn't the one you showed. Make it once and give it a name:

```python fixed "One throw, one name"
import random

random.seed(4)
throw = random.randint(1, 6)
print("You threw", throw)
if throw == 2:
    print("That's a two!")
```
```output
You threw 2
That's a two!
```

## Exercises

::: exercise distance "As the crow flies"
You walk 300 metres east and then 400 metres north. How far are you from where you started, in a straight line? Use the `math` module and call the answer `distance`.

```starter
east = 300
north = 400

distance = east + north

print(distance)
```
hint: `math.hypot` gives the long side of a triangle with a square corner.
hint: Don't forget `import math` at the top.
```solution
import math

east = 300
north = 400

distance = math.hypot(east, north)

print(distance)
```
`math.sqrt(east ** 2 + north ** 2)` gives the same answer.

```tests
# `distance` is 500
assert abs(distance - 500) < 0.001, f"`distance` is {distance}."
# It works for another walk
_d = _with("east = 300", "east = 50", "north = 400", "north = 120")["distance"]
assert abs(_d - 130) < 0.001, f"For 50 and 120 I got {_d} instead of 130."
# It uses the module
assert "math" in _source, "Use the `math` module."
```
```wrong
import math
east = 300
north = 400
distance = math.sqrt(east + north)
```
:::

::: exercise tins "Enough paint"
One tin of paint covers 12 square metres. You can only buy whole tins. Work out how many `tins` you need for `area` square metres.

```starter
area = 50

tins = area / 12

print(tins)
```
hint: You always have to go up to the next whole number, and `round` doesn't do that.
hint: The function is `math.ceil`.
```solution
import math

area = 50

tins = math.ceil(area / 12)

print(tins)
```
`ceil` is short for ceiling, and its opposite is `floor`.

```tests
# 50 square metres takes 5 tins
assert tins == 5, f"`tins` is {tins}."
# Exactly 48 takes 4
_t = _with("area = 50", "area = 48")["tins"]
assert _t == 4, f"For 48 square metres I got {_t}."
# 49 takes 5
_t = _with("area = 50", "area = 49")["tins"]
assert _t == 5, f"For 49 square metres I got {_t}."
```
```wrong
area = 50
tins = area // 12 + 1
```
:::

::: exercise coin "Heads or tails?"
Throw a coin 20 times. Print `H` or `T` for every throw, all on one line, and count the heads in `heads`.

```starter
import random

heads = 0

print("H")
print(heads)
```
hint: `random.randint(0, 1)` gives 0 or 1, and `random.choice("HT")` gives one of the two letters.
hint: Give the throw a name first, so that you print and count the same one.
```solution
import random

heads = 0

for throw in range(20):
    side = random.choice("HT")
    print(side, end="")
    if side == "H":
        heads += 1

print()
print(heads)
```

```tests
# There are 20 throws, all H or T
_line = _output.strip().split("\n")[0].replace(" ", "")
assert len(_line) == 20 and set(_line) <= set("HT"), f"Your first line is `{_line}`."
# `heads` is the number of H's
assert heads == _line.count("H"), f"`heads` is {heads}, but there are {_line.count('H')} in the line."
# It isn't always the same
_all = {_with("import random", "import random")["heads"] for _ in range(12)}
assert len(_all) > 1, "I ran it 12 times and always got the same number of heads."
```
```wrong
import random
heads = 0
for throw in range(20):
    print(random.choice("HT"), end="")
    if random.choice("HT") == "H":
        heads += 1
print()
print(heads)
```
:::

::: exercise pi-stones "Find pi with random points"
Choose 20,000 random points in a square of 1 by 1: `x` and `y` are both `random.random()`. A point is inside the quarter circle if `x * x + y * y <= 1`. Four times the share of points inside it is close to pi. Call that number `estimate`.

```starter
import random

points = 20_000
inside = 0

estimate = 0

print(estimate)
```
hint: In a loop, make an `x` and a `y`, and add 1 to `inside` if the point is in the circle.
hint: After the loop: `estimate = 4 * inside / points`.
```solution
import random

points = 20_000
inside = 0

for point in range(points):
    x = random.random()
    y = random.random()
    if x * x + y * y <= 1:
        inside += 1

estimate = 4 * inside / points

print(estimate)
```
It's a slow way to find pi: for one more correct digit you need about 100 times as many points.

```tests
# `estimate` is close to pi
assert 3.05 < estimate < 3.23, f"`estimate` is {estimate}."
# It uses random points
assert "random.random()" in _source or "uniform" in _source, "Use random points and not `math.pi`."
# It isn't always the same
_other = {_with("points = 20_000", "points = 2_000")["estimate"] for _ in range(6)}
assert len(_other) > 1, "I ran it six times and always got exactly the same number."
```
```wrong
import random
points = 20_000
inside = 0
for point in range(points):
    x = random.random()
    if x * x + x * x <= 1:
        inside += 1
estimate = 4 * inside / points
```
:::

## Quiz

```quiz
? After `import random`, how do you get a number from 1 to 10?
- `randint(1, 10)` :: You only have the name `random`, so you need it in front.
+ `random.randint(1, 10)` :: With `randint`, both ends are included.
- `random.randint(1, 11)` :: This one can also give 11. `randint` isn't like `range`.

? What does this print?
| from math import floor
| print(floor(7.9))
+ `7` :: `floor` always goes down, and thanks to `from` you don't need `math.` in front.
- `8` :: That's what `ceil` or `round` would give.
- `7.0` :: `floor` gives a whole number.

? Where do you put your `import` lines?
- Just before the line where you need them :: It works, but it's hard to see what a program uses.
+ At the top of the file :: Then everybody sees at once what the program needs.
- At the end :: Then the names don't exist yet when you use them.

? Why is it a bad idea to call your file `math.py`?
+ `import math` could then load your own file :: Python looks in the folder of your program first for most modules.
- File names can't have the name of a module :: It's allowed, and that's what makes it confusing.
- It makes Python slower :: Speed has nothing to do with it.
```
