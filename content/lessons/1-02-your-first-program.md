---
id: 1.2
title: Your first program
summary: Print text and numbers, control the spaces between them, and leave notes in your code.
before: how to run code (lesson 1.1)
related: 1.1, 1.3, 1.6, how-to/print-without-a-new-line
source: GE142 | Think Python, 3rd edition | Allen B. Downey | chapter 2, Variables and statements | https://allendowney.github.io/ThinkPython/chap02.html
source: GE011 | Automate the Boring Stuff with Python, 3rd edition | Al Sweigart | chapter 1, Python Basics | https://automatetheboringstuff.com/3e/chapter1.html
source: GE054 | Introduction to Python Programming | OpenStax | section 1.2, Input/output | https://openstax.org/books/introduction-python-programming/pages/1-2-input-output
source: GE054 | Introduction to Python Programming | OpenStax | section 1.7, Comments | https://openstax.org/books/introduction-python-programming/pages/1-7-comments
source: GE130 | The Coder's Apprentice | Pieter Spronck | chapter 3, Expressions | http://www.spronck.net/pythonbook/
source: GE093 | Python documentation | Python Software Foundation | the print function | https://docs.python.org/3/library/functions.html#print
---

## What it is and when to use it

A **program** is a list of instructions. Python carries them out from top to bottom, one line at a time, and never skips ahead.

This lesson covers three things you'll use in every program you write:

- **`print`** shows something on the screen. It's how a program gives its answers, and how you find out what it's doing.
- **The order of the lines** decides the order in which things happen.
- **Comments** are notes for people. Python ignores them.

## The syntax

### Print one thing or several

```syntax
print("Platform", 4)  # the sign by the stairs
---
print :: The name of a **function**: a ready-made piece of code that does one job. This one shows things on the screen.
("Platform", 4) :: The brackets hold what you give to the function. Each thing you give it is an **argument**.
"Platform" :: Text goes between quotes. In Python, text is called a **string**.
, :: Separates the arguments. `print` puts a space there in the output.
4 :: Numbers have no quotes.
# the sign by the stairs :: A comment. Python ignores everything from the `#` to the end of the line.
```

### Choose what goes between and after

```syntax
print("07", "30", sep=":", end=" ")
---
sep=":" :: What to put between the arguments. If you leave it out, it's one space.
end=" " :: What to put after the last argument. If you leave it out, `print` starts a new line.
```

Both go last, after the things you want to print.

## Examples

### From top to bottom

```python "Three instructions, in order"
print("Fill the kettle.")
print("Wait until it boils.")
print("Pour the water over the tea.")
```
```output
Fill the kettle.
Wait until it boils.
Pour the water over the tea.
```

Swap two lines and run it again. Python doesn't know what makes sense. It does exactly what's written, in the order it's written.

### Text and numbers together

```python "Commas put a space between things"
print("Seats left:", 12)
print("Row", 4, "seat", 17)
print("Price for two:", 9 + 9)
```
```output
Seats left: 12
Row 4 seat 17
Price for two: 18
```

You can mix text and numbers as you like. In the last line, Python works out `9 + 9` first and gives the answer to `print`.

### Other separators, and empty lines

```python "sep, end and an empty print"
print("07", "30", sep=":")
print("red", "amber", "green", sep=" > ")
print()
print("Loading", end="... ")
print("done")
```
```output
07:30
red > amber > green

Loading... done
```

`print()` with nothing in the brackets gives an empty line. The last two lines share one line of output, because the first of them ends with `... ` and not with a new line.

### Notes in the code

```python "Three ways to use a comment"
# Opening times. Checked with the office in June.
print("Open from 9 to 17")
print("Last entry at", 17 - 1)  # one hour before closing
# print("Closed for painting")
```
```output
Open from 9 to 17
Last entry at 16
```

- The first comment says **where the facts come from**, which the code can't tell you.
- The second explains **why** there's a `- 1`.
- The third switches a line off without deleting it. Remove the `#` and it runs again.

A good comment tells the reader something they can't see. `# print the opening times` would only repeat the code.

### A realistic one: a parcel label

```python "Print a label for a parcel"
# One label per parcel. Change the details below and run it again.
print("--------------------------")
print("TO:  Mina Okafor")
print("     18 Harbour Lane")
print("     Westport")
print("--------------------------")
print("Weight:", 2.4, "kg")
print("Parcel", 1, "of", 3)
print()
print("THIS", "WAY", "UP", sep=" ^ ")
```
```output
--------------------------
TO:  Mina Okafor
     18 Harbour Lane
     Westport
--------------------------
Weight: 2.4 kg
Parcel 1 of 3

THIS ^ WAY ^ UP
```

Spaces inside the quotes are printed as they are. That's how the address lines up under the name.

> **Try this:** add a line that prints `Fragile` in the right place, and change the label to parcel 2 of 3.

## Common mistakes

### Leaving out the quotes

```python wrong "Python looks for something called Westport"
print(Westport)
```
```output
Traceback (most recent call last):
  File "main.py", line 1, in <module>
    print(Westport)
          ^^^^^^^^
NameError: name 'Westport' is not defined
```

A word without quotes is a name, and Python knows nothing by that name. For text, add quotes:

```python fixed "Now it's text"
print("Westport")
```
```output
Westport
```

### Writing Print with a capital

```python wrong "Print and print are two different names"
Print("Platform", 4)
```
```output
Traceback (most recent call last):
  File "main.py", line 1, in <module>
    Print("Platform", 4)
    ^^^^^
NameError: name 'Print' is not defined. Did you mean: 'print'?
```

Capital letters count in Python. All its ready-made functions have small letters, and the message even suggests the right name.

```python fixed "Small letters"
print("Platform", 4)
```
```output
Platform 4
```

### Forgetting the comma between two things

```python wrong "Two things with nothing between them"
print("Seats left:" 12)
```
```output
  File "main.py", line 1
    print("Seats left:" 12)
          ^^^^^^^^^^^^^^^^
SyntaxError: invalid syntax. Perhaps you forgot a comma?
```

```python fixed "A comma between them"
print("Seats left:", 12)
```
```output
Seats left: 12
```

### Getting a space you don't want

```python wrong "There's a gap before the full stop"
print("You have", 3, "messages", ".")
```
```output
You have 3 messages .
```

A comma always adds a space. Put the full stop inside the text, or use `sep=""` when nothing should have a space:

```python fixed "No gap"
print("You have", 3, "messages.")
print(25, "%", sep="")
```
```output
You have 3 messages.
25%
```

### Starting a line with spaces

```python wrong "The second line is pushed in"
print("Fill the kettle.")
  print("Wait until it boils.")
```
```output
  File "main.py", line 2
    print("Wait until it boils.")
IndentationError: unexpected indent
```

Spaces at the start of a line mean something in Python, as you'll see in module 2. Until then, start every line at the left edge.

```python fixed "Both lines start at the left"
print("Fill the kettle.")
print("Wait until it boils.")
```
```output
Fill the kettle.
Wait until it boils.
```

## Exercises

Write your answer in the box and press "Check my answer". Your code is saved in this browser.

::: exercise right-order "Put the lines in order"
The steps for planting a seed are mixed up. Move the lines so that they print in an order that works.

```starter
print("3. Water it.")
print("1. Fill the pot with soil.")
print("2. Push the seed in.")
```
hint: Python prints from top to bottom, so the line that should come first has to be at the top.
hint: You can cut a line with Ctrl+X and paste it somewhere else with Ctrl+V.
```solution
print("1. Fill the pot with soil.")
print("2. Push the seed in.")
print("3. Water it.")
```
The numbers in the text mean nothing to Python. Only the order of the lines counts.

```tests
# The steps come out as 1, 2, 3
_steps = [line[:2] for line in _output.splitlines() if line.strip()]
assert _steps == ["1.", "2.", "3."], f"They came out as {' '.join(_steps)}"
# The text of each step hasn't changed
assert sorted(_output.split("\n")) == ["", "1. Fill the pot with soil.", "2. Push the seed in.", "3. Water it."], "Move the lines without changing the words."
```
:::

::: exercise switch-off "Switch a line off"
The pool is open again, but the notice may be needed another day. Stop the second line from running **without deleting it**.

```starter
print("Pool: open from 7 to 21")
print("Closed for cleaning")
```
hint: Python skips anything that comes after a certain sign.
hint: Put a `#` at the start of the line.
```solution
print("Pool: open from 7 to 21")
# print("Closed for cleaning")
```
This is called "commenting out" a line. It's fine for a while, but delete old lines once you're sure you don't need them.

```tests
# The opening times are printed
assert "Pool: open from 7 to 21" in _output, "The first line should still run."
# The notice isn't printed
assert "Closed" not in _output, "The second line still runs."
# The notice is still in the code
assert "Closed for cleaning" in _source, "Keep the line, but make Python ignore it."
```
```wrong
print("Pool: open from 7 to 21")
```
:::

::: exercise date "Print a date"
This prints `24 12 2026`. Change it so that it prints `24/12/2026`. Keep the three numbers as three separate arguments.

```starter
print(24, 12, 2026)
```
hint: `print` puts a space between its arguments. You can choose something else.
hint: Add `sep="/"` after the last number, with a comma before it.
```solution
print(24, 12, 2026, sep="/")
```
Without the quotes round `/`, Python would stop with an error, because the separator has to be text.

```tests
# It prints `24/12/2026`
assert _output.strip() == "24/12/2026", f"It printed `{_output.strip()}`."
# The numbers are still separate arguments
assert "24, 12, 2026" in _source.replace(",", ", ").replace(",  ", ", "), "Keep `24, 12, 2026` in the brackets."
```
```wrong
print("24/12/2026")
```
:::

::: exercise ticket "Print a ticket"
Write a program that prints exactly these three lines. Print the price as a sum, `4 * 15`, so that Python works it out.

- `CITY MUSEUM`
- `Admit 4`
- `Paid: 60`

```starter
# A ticket for a family of four

```
hint: You need three `print` lines.
hint: For the last line, give `print` two arguments: the text `"Paid:"` and the sum.
```solution
# A ticket for a family of four
print("CITY MUSEUM")
print("Admit", 4)
print("Paid:", 4 * 15)
```
`print("Admit 4")` is just as good. The sum has to be outside the quotes, or Python would print it as it stands.

```tests
# The three lines are right
assert [line.strip() for line in _output.strip().splitlines()] == ["CITY MUSEUM", "Admit 4", "Paid: 60"], f"It printed `{' / '.join(_output.strip().splitlines()) or 'nothing'}`."
# Python works out the price
assert "60" not in _source, "Write `4 * 15` and let Python work it out."
```
```wrong
print("CITY MUSEUM")
print("Admit 4")
print("Paid: 4 * 15")
```
```wrong
print("CITY MUSEUM")
print("Admit 4")
print("Paid: 60")
```
:::

## Quiz

```quiz
? What does this print?
| print("Bus", 12, "to", "Hill")
- `Bus,12,to,Hill` :: The commas separate the arguments. They aren't printed.
- `Bus12toHill` :: `print` adds a space between arguments unless you say otherwise.
+ `Bus 12 to Hill` :: Each comma becomes one space in the output.

? What does this print?
| print("a", "b", sep="-", end="!")
+ `a-b!` :: The dash goes between the arguments and the exclamation mark goes after the last one.
- `a b-!` :: `sep` replaces the space between the arguments. It isn't added at the end.
- `a-b-!` :: `sep` only goes between arguments, so not after the last one.

? What does this print?
| print("2 + 3")
- `5` :: Python only works out a sum that's outside quotes.
+ `2 + 3` :: Between quotes it's text, so it's printed as it stands.
- `2 + 3 = 5` :: `print` never adds anything to your text.

? What does Python do with a line that starts with `#`?
- It prints the line :: Only `print` puts things on the screen.
+ It ignores the line :: Comments are for people who read the code.
- It stops the program :: The program carries on with the next line.

? Which comment helps the reader most?
- `print(8 * 5)  # print 8 times 5` :: This only repeats the code.
- `print(8 * 5)  # sum` :: That's easy to see from the `*`.
+ `print(8 * 5)  # hours a day, days a week` :: It says what the numbers mean, which the code doesn't show.
```
