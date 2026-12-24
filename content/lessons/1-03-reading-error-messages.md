---
id: 1.3
title: Reading error messages
summary: What Python tells you when something goes wrong, and how to find the line that needs fixing.
before: how to print text and numbers (lesson 1.2)
related: 1.2, 1.4, 4.1, 7.8
source: GE054 | Introduction to Python Programming | OpenStax | section 1.6, Error messages | https://openstax.org/books/introduction-python-programming/pages/1-6-error-messages
source: GE142 | Think Python, 3rd edition | Allen B. Downey | chapter 2, the section on debugging | https://allendowney.github.io/ThinkPython/chap02.html
source: GE130 | The Coder's Apprentice | Pieter Spronck | chapter 3, Expressions | http://www.spronck.net/pythonbook/
source: GE093 | Python documentation | Python Software Foundation | Errors and exceptions | https://docs.python.org/3/tutorial/errors.html
---

## What it is and when to use it

When Python can't carry out your code, it stops and prints an **error message**. That happens to everyone, every day, however long they've been programming. The message isn't a telling-off. It's the quickest way to find out what to fix, because it names the problem and the line.

Mistakes come in three kinds, and you find each in a different way:

| Kind | When you notice | What you see |
|---|---|---|
| **Syntax error** | Before anything runs | Python can't read the code, so not a single line is carried out. |
| **Runtime error** | While the program runs | Everything before the faulty line works. Then the program stops. |
| **Logic error** | When you check the answer | No message at all. The program runs, but the result is wrong. |

## The syntax

An error message has the same parts every time. This is the one you get from `print(tickets)` when Python doesn't know the word `tickets`:

```syntax
Traceback (most recent call last):
  File "main.py", line 3, in <module>
    print(tickets)
          ^^^^^^^
NameError: name 'tickets' is not defined
---
NameError :: The kind of error. **Start reading here**, on the last line.
name 'tickets' is not defined :: What went wrong, in words.
line 3 :: The line where Python stopped.
print(tickets) :: That line of your code, copied out.
^^^^^^^ :: Marks the exact spot in the line.
Traceback (most recent call last): :: A heading. It says that the last step before the error is at the bottom.
File "main.py" :: The file the line is in. On this site it's always `main.py`.
```

So read from the bottom up: first what happened, then where.

### What the common ones mean

| Error | Usual cause | Check first |
|---|---|---|
| `SyntaxError` | Python can't read the line | quotes, brackets, commas |
| `IndentationError` | wrong spaces at the start of a line | the left edge |
| `NameError` | Python doesn't know this name | spelling, capitals, missing quotes |
| `TypeError` | the wrong kind of value, such as text in a sum | quotes round a number |
| `ValueError` | the right kind of value, but not a usable one | what's really in there |
| `ZeroDivisionError` | dividing by zero | the number after `/` |

## Examples

These programs have mistakes on purpose. Run each one, read the last line, then fix it.

### A syntax error: nothing runs

```python wrong "The first line is fine, but it isn't printed"
print("Doors open at 19:00")
print("Seats:", 12 * 8
```
```output
  File "main.py", line 2
    print("Seats:", 12 * 8
         ^
SyntaxError: '(' was never closed
```

Python reads the whole file before it starts. The bracket on line 2 is never closed, so it can't make sense of the file and doesn't run any of it. The `^` points at the bracket that has no partner.

### A runtime error: the program gets halfway

```python wrong "Two lines work, then it stops"
print("Total:", 4 * 15)
print("People:", 4)
print("Each pays:", 60 / 0)
print("Enjoy the show!")
```
```output
Total: 60
People: 4
Traceback (most recent call last):
  File "main.py", line 3, in <module>
    print("Each pays:", 60 / 0)
                        ~~~^~~
ZeroDivisionError: division by zero
```

This code is easy to read, so Python starts. The trouble only shows when it tries to divide by zero on line 3. The last line is never reached.

### Text where a number should be

```python wrong "A number in quotes is text"
print("Each pays:", "60" / 4)
```
```output
Traceback (most recent call last):
  File "main.py", line 1, in <module>
    print("Each pays:", "60" / 4)
                        ~~~~~^~~
TypeError: unsupported operand type(s) for /: 'str' and 'int'
```

`str` is Python's word for text, and `int` is its word for a whole number. So the message says that you can't divide text by a number. Take the quotes off `"60"` and it works.

### A logic error: wrong, but no message

```python "The average of 4 and 6 is not 7"
print("Average:", 4 + 6 / 2)
```
```output
Average: 7.0
```

Python did what it was told. It divides before it adds, so this is 4 plus 3. Brackets say what was meant:

```python "Add first, then divide"
print("Average:", (4 + 6) / 2)
```
```output
Average: 5.0
```

You only find a logic error by checking. Try your program with numbers where you already know the answer.

### A realistic one: several mistakes at once

```python wrong "Python reports one mistake at a time"
print("SCHOOL PLAY")
print("Doors open at", 19)
Print("Seats in the hall:", 12 * 8)
print("Seats sold:", sold)
```
```output
SCHOOL PLAY
Doors open at 19
Traceback (most recent call last):
  File "main.py", line 3, in <module>
    Print("Seats in the hall:", 12 * 8)
    ^^^^^
NameError: name 'Print' is not defined. Did you mean: 'print'?
```

There are two mistakes here, but Python stops at the first. Fix line 3 and run it again, and you'll get a new message about line 4. A different message is good news: it means the first problem is gone.

> **Try this:** fix both. Seventy seats have been sold.

## How to fix an error, step by step

1. Read the **last line**. What kind of error is it, and which word or value does it name?
2. Go to the **line number**, and look at the marked spot.
3. If that line looks right, look at the line above it. Python marks the place where it noticed the problem, and the cause can come earlier.
4. Change **one thing**, then run it again.
5. Still stuck? Copy the last line into a search engine, without the names from your own code.

## Common mistakes

### Doing whatever the message suggests

Python sometimes ends with a guess, such as "Did you mean" or "Perhaps you forgot". It's often right, but it's only a guess.

```python wrong "Python suggested a comma, and it didn't help"
print(Sold, out)
```
```output
Traceback (most recent call last):
  File "main.py", line 1, in <module>
    print(Sold, out)
          ^^^^
NameError: name 'Sold' is not defined
```

Without the comma, `print(Sold out)` gives the message "Perhaps you forgot a comma?". With the comma there's a new error. What's really missing is the quotes:

```python fixed "These words are text"
print("Sold out")
```
```output
Sold out
```

### Changing the wrong line

```python wrong "Which line is it?"
print("Row", 1)
print("Row, 2)
print("Row", 3)
```
```output
  File "main.py", line 2
    print("Row, 2)
          ^
SyntaxError: unterminated string literal (detected at line 2)
```

The three lines look alike, so it's easy to change the wrong one. The message says line 2, and it says why: `unterminated string literal` means text that starts with a quote and never ends.

```python fixed "The closing quote is back on line 2"
print("Row", 1)
print("Row", 2)
print("Row", 3)
```
```output
Row 1
Row 2
Row 3
```

### Thinking that no error means no mistake

```python wrong "It runs, but the change is wrong"
print("Price:", 35)
print("You paid:", 50)
print("Change:", 35 - 50)
```
```output
Price: 35
You paid: 50
Change: -15
```

Nobody gets minus 15 back. The two numbers are the wrong way round, and only you can see that.

```python fixed "What was paid, minus the price"
print("Price:", 35)
print("You paid:", 50)
print("Change:", 50 - 35)
```
```output
Price: 35
You paid: 50
Change: 15
```

## Exercises

Each program has something wrong with it. Use the messages to find out what.

::: exercise broken-sign "Repair the sign"
This program has two mistakes, and it doesn't run at all. Fix it so that it prints these two lines:

- `Lift out of order`
- `Use the stairs on the left`

```starter
print("Lift out of order"
print(Use the stairs on the left)
```
hint: Run it and read the last line. Every opening bracket needs a closing one.
hint: Fixing the first line brings up a message about the second. What does text need round it?
```solution
print("Lift out of order")
print("Use the stairs on the left")
```
Both are syntax errors, so Python showed them one at a time and ran nothing until both were gone.

```tests
# It prints both lines
assert _output.strip().splitlines() == ["Lift out of order", "Use the stairs on the left"], f"It printed `{' / '.join(_output.strip().splitlines())}`."
```
```wrong
print("Lift out of order")
print("Use the stairs")
```
:::

::: exercise stops-halfway "It stops halfway"
This should print three lines, but it stops after the first one. Make it print `Tickets: 4`, `Price each: 15` and `Total: 60`.

```starter
print("Tickets:", 4)
prnt("Price each:", 15)
print("Total:", "4" * "15")
```
hint: The first message names a word that Python doesn't know. Compare it with the line above.
hint: The second message mentions `str`. Which values in the last line are text, but should be numbers?
```solution
print("Tickets:", 4)
print("Price each:", 15)
print("Total:", 4 * 15)
```
The first mistake gives a `NameError`, and the second a `TypeError`. Both are runtime errors, so the lines before them had already run.

```tests
# It prints all three lines
assert _output.strip().splitlines() == ["Tickets: 4", "Price each: 15", "Total: 60"], f"It printed `{' / '.join(_output.strip().splitlines())}`."
# Python works out the total
assert "60" not in _source, "Repair the sum. Don't replace it with the answer."
```
```wrong
print("Tickets:", 4)
print("Price each:", 15)
print("Total:", 60)
```
:::

::: exercise wrong-answer "No message, wrong answer"
You buy 3 packs with 6 bottles each, and you drink 4 bottles. The program says that 5 bottles are left, but it should be 14. Find the mistake.

```starter
print("Bottles left:", 3 + 6 - 4)
```
hint: Work it out by hand. How many bottles are in 3 packs of 6?
hint: "3 packs of 6" isn't an addition.
```solution
print("Bottles left:", 3 * 6 - 4)
```
Python has no idea that these are bottles, so it can't warn you. Checking with a number you worked out yourself is what finds this kind of mistake.

```tests
# It prints `Bottles left: 14`
assert _output.strip() == "Bottles left: 14", f"It printed `{_output.strip()}`."
# Python works out the answer
assert "14" not in _source, "Repair the sum. Don't replace it with the answer."
```
```wrong
print("Bottles left:", 3 * (6 - 4))
```
:::

::: exercise three-kinds "One of each kind"
This program has a syntax error, a runtime error and a logic error. The hall has 12 rows of 8 seats, and 70 seats are sold. Fix all three, so that it prints:

- `Seats: 96`
- `Sold: 70`
- `Free: 26`

```starter
print("Seats:" 12 * 8)
print("Sold:", seventy)
print("Free:", 12 * 8 + 70)
```
hint: Syntax errors come first. Look at line 1 and compare it with line 2.
hint: Python doesn't know the word `seventy`. Write it as a number.
hint: When the program runs to the end, check the last answer by hand.
```solution
print("Seats:", 12 * 8)
print("Sold:", 70)
print("Free:", 12 * 8 - 70)
```
You met them in the usual order: first the one that stops the program from starting, then the one that stops it halfway, and last the one that only shows in the answer.

```tests
# `Seats` is right
assert "Seats: 96" in _output, "The first line should be `Seats: 96`."
# `Sold` is right
assert "Sold: 70" in _output, "The second line should be `Sold: 70`."
# `Free` is right
assert "Free: 26" in _output, "The third line should be `Free: 26`."
```
```wrong
print("Seats:", 12 * 8)
print("Sold:", 70)
print("Free:", 12 * 8 + 70)
```
:::

## Quiz

```quiz
? Which part of an error message do you read first?
- The first line :: It's nearly always the same heading, `Traceback (most recent call last):`.
+ The last line :: It names the kind of error and says what went wrong.
- The line with the `^` signs :: That shows where. It helps more once you know what happened.

? The first line of a program is fine and the last line has a syntax error. What is printed before the message?
+ Nothing :: Python reads the whole file first. If it can't, no line runs.
- The output of the first line :: That's how a runtime error behaves, not a syntax error.
- Everything except the last line :: Python doesn't skip the bad line. It doesn't start at all.

? What does this print?
| print(10 + 20 / 2)
- `15.0` :: That would be `(10 + 20) / 2`. Without brackets, Python divides first.
+ `20.0` :: 20 divided by 2 is 10.0, and 10 is added to it. If you wanted the average, this is a logic error.
- An error :: Python can carry this out. It can't tell whether it's the sum you meant.

? You get `NameError: name 'Pirnt' is not defined`. What's the best thing to do?
- Write `Pirnt` in quotes :: Then it's only text, and nothing gets printed.
- Install Python again :: Nothing is wrong with Python.
+ Correct the spelling in the line the message names :: A `NameError` often means a typing mistake.

? You fix one error and get a different message about a later line. What does that mean?
- Your fix made things worse :: Python got further than before, so it helped.
+ The first problem is solved and there's another one :: Python shows one error at a time.
- The message is out of date :: Every run gives a fresh message.
```
