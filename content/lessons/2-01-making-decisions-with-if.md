---
id: 2.1
title: Making decisions with if
summary: Let a program choose what to do, with `if`, `elif` and `else`.
before: comparisons, and turning input into numbers (lessons 1.10 and 1.11)
related: 1.11, 2.2, 2.5, syntax/control-flow
source: GE011 | Automate the Boring Stuff with Python, 3rd edition | Al Sweigart | chapter 2, if-else and Flow Control | https://automatetheboringstuff.com/3e/chapter2.html
source: GE142 | Think Python, 3rd edition | Allen B. Downey | chapter 5, Conditionals and Recursion | https://allendowney.github.io/ThinkPython/chap05.html
source: GE054 | Introduction to Python Programming | OpenStax | sections 4.1 to 4.4, Decisions | https://openstax.org/books/introduction-python-programming/pages/4-1-boolean-values
---

## What it is and when to use it

So far, every line of your programs ran, from top to bottom. With `if` you can make some lines run only when something is true. That's how a program reacts: it does one thing for a child's ticket and another for an adult's, or it warns you when a field is empty.

You'll use it whenever the answer to a question changes what should happen next:

- Is the password right?
- Is there enough money in the account?
- Which of these four price groups does this person belong to?

## The syntax

### One question

```syntax
if age < 12:
    print("Child ticket")
---
if :: Starts the decision.
age < 12 :: The **condition**: anything that comes out as true or false.
: :: Ends the question. The block comes next.
    print("Child ticket") :: The **block**: lines that start with four spaces. They only run if the condition is true.
```

The spaces matter. They're how Python knows which lines belong to the `if`. The first line without them is outside the decision, so it always runs.

### Two or more ways to go

```syntax
if age < 12:
    price = 5
elif age < 65:
    price = 12
else:
    price = 8
---
elif age < 65: :: Short for "else if". Python only looks at it when everything above was false. You can have as many as you like.
else: :: Runs when nothing above was true. It has no condition of its own.
```

Python goes down the list, runs **the first block that fits**, and skips the rest. So at most one of the blocks runs.

### A choice in one line

```syntax
label = "open" if hour < 18 else "closed"
---
"open" :: The value if the condition is true.
if hour < 18 :: The condition, in the middle.
else "closed" :: The value if it's false. You can't leave this out.
```

This is a **conditional expression**. It gives you a value, so it's handy for a short choice between two of them. For anything longer, use normal lines.

## Examples

### Do something, or don't

```python "Free delivery above 50"
total = 62.5

print("Total:", total)
if total >= 50:
    print("You get free delivery!")
print("Thank you for your order.")
```
```output
Total: 62.5
You get free delivery!
Thank you for your order.
```

Change `total` to 40 and run it again. The middle line disappears and the other two stay.

### One of two

```python "Even or odd"
number = 17

if number % 2 == 0:
    print(number, "is even")
else:
    print(number, "is odd")
```
```output
17 is odd
```

`%` gives the remainder of a division. A number is even if nothing is left over after dividing by 2.

### One of many

```python "Points to grades"
points = 74

if points >= 90:
    grade = "A"
elif points >= 75:
    grade = "B"
elif points >= 60:
    grade = "C"
else:
    grade = "D"

print("Your grade:", grade)
```
```output
Your grade: C
```

The order does part of the work. When Python gets to `points >= 60`, it already knows that the points are below 75, so you don't have to say so.

### A question inside a question

```python "First the member, then the day"
member = True
day = "Tuesday"

if member:
    if day == "Tuesday":
        print("Members get 20 percent off today.")
    else:
        print("Members get 10 percent off.")
else:
    print("Join today and save 10 percent.")
```
```output
Members get 20 percent off today.
```

An `if` can sit in the block of another one. This is called **nesting**. The inner block starts with eight spaces. `if member:` needs no `== True`, because `member` is already true or false.

### A realistic one: the price of a ticket

```python "Museum tickets"
age = int(input("Age: "))
student = input("Student? (yes/no) ").strip().lower() == "yes"

if age < 0 or age > 120:
    print("That can't be right.")
elif age < 6:
    print("Free entry")
elif age < 18 or student:
    print("Reduced ticket: 6 euros")
else:
    print("Full ticket: 11 euros")
```
```output
Age: 23
Student? (yes/no) Yes
Reduced ticket: 6 euros
```
```input
23
Yes
```

The first question catches an answer that makes no sense, before anything is calculated with it. Try an age of 200, and then a child of 4.

> **Try this:** give people of 65 and older the reduced ticket too. You only have to change one line.

## Common mistakes

### One equals sign instead of two

```python wrong "= gives a name, == compares"
colour = "red"
if colour = "red":
    print("Stop")
```
```output
  File "main.py", line 2
    if colour = "red":
       ^^^^^^^^^^^^^^
SyntaxError: invalid syntax. Maybe you meant '==' or ':=' instead of '='?
```

Python even suggests the cure.

```python fixed "Compare with =="
colour = "red"
if colour == "red":
    print("Stop")
```
```output
Stop
```

### Forgetting the colon

```python wrong "The line isn't finished"
age = 15
if age < 18
    print("Under 18")
```
```output
  File "main.py", line 2
    if age < 18
               ^
SyntaxError: expected ':'
```

Every line that starts a block ends in a colon: `if`, `elif`, `else`, and later `for`, `while` and `def`.

```python fixed "With a colon"
age = 15
if age < 18:
    print("Under 18")
```
```output
Under 18
```

### Not indenting the block

```python wrong "What belongs to the if?"
age = 15
if age < 18:
print("Under 18")
```
```output
  File "main.py", line 3
    print("Under 18")
    ^^^^^
IndentationError: expected an indented block after 'if' statement on line 2
```

Python can't tell which line belongs to the `if`. Put four spaces in front of it. In the boxes on this site, and in most editors, Tab does that for you.

```python fixed "Four spaces"
age = 15
if age < 18:
    print("Under 18")
```
```output
Under 18
```

### Using or with half a question

```python wrong "Tuesday isn't in the weekend"
day = "Tuesday"
if day == "Saturday" or "Sunday":
    print("Weekend!")
```
```output
Weekend!
```

Python reads this as two questions: is `day` equal to `"Saturday"`, **or** is `"Sunday"` true? A string that isn't empty counts as true, so the answer is always yes. Write the whole comparison twice:

```python fixed "Two complete questions"
day = "Tuesday"
if day == "Saturday" or day == "Sunday":
    print("Weekend!")
else:
    print("Not yet.")
```
```output
Not yet.
```

### Starting with the widest question

```python wrong "95 points and still a C"
points = 95
if points >= 60:
    print("C")
elif points >= 75:
    print("B")
elif points >= 90:
    print("A")
```
```output
C
```

The first true condition wins, and 95 is also more than 60. Start with the strictest question:

```python fixed "Strictest first"
points = 95
if points >= 90:
    print("A")
elif points >= 75:
    print("B")
elif points >= 60:
    print("C")
```
```output
A
```

## Exercises

::: exercise umbrella "Take an umbrella?"
Set `advice` to `"Take an umbrella"` if the chance of rain is 50 or more, and to `"Leave it at home"` if it's less.

```starter
chance = 70

advice = ""

print(advice)
```
hint: You need `if` and `else`. Each block gives `advice` a value.
hint: "50 or more" is `chance >= 50`.
```solution
chance = 70

if chance >= 50:
    advice = "Take an umbrella"
else:
    advice = "Leave it at home"

print(advice)
```
In one line: `advice = "Take an umbrella" if chance >= 50 else "Leave it at home"`.

```tests
# 70 percent: take one
assert advice == "Take an umbrella", f"With a chance of 70, `advice` is `{advice}`."
# 20 percent: leave it
_other = _with("chance = 70", "chance = 20")["advice"]
assert _other == "Leave it at home", f"With a chance of 20, `advice` is `{_other}`."
# Exactly 50 counts as rain
_edge = _with("chance = 70", "chance = 50")["advice"]
assert _edge == "Take an umbrella", f"With a chance of 50, `advice` is `{_edge}`. The task says 50 or more."
```
```wrong
chance = 70
if chance > 50:
    advice = "Take an umbrella"
else:
    advice = "Leave it at home"
```
:::

::: exercise parcel "Postage by weight"
A parcel of up to 2 kg costs 4 euros, up to 10 kg it's 7, and up to 23 kg it's 13. Anything heavier can't be sent, so `price` should be `None`. Work out `price`.

```starter
weight = 8.5

price = 0

print("Price:", price)
```
hint: Start with the lightest group. After that, each `elif` only sees parcels that are too heavy for the groups above.
hint: "Up to 2 kg" includes exactly 2, so use `<=`.
```solution
weight = 8.5

if weight <= 2:
    price = 4
elif weight <= 10:
    price = 7
elif weight <= 23:
    price = 13
else:
    price = None

print("Price:", price)
```
`None` says "there is no price", which is clearer than a made-up number like 0 or -1.

```tests
# 8.5 kg costs 7
assert price == 7, f"For 8.5 kg, `price` is {price}."
# 1 kg costs 4
_p = _with("weight = 8.5", "weight = 1")["price"]
assert _p == 4, f"For 1 kg, `price` is {_p}."
# Exactly 10 kg costs 7, and 10.5 kg costs 13
_p, _q = _with("weight = 8.5", "weight = 10")["price"], _with("weight = 8.5", "weight = 10.5")["price"]
assert (_p, _q) == (7, 13), f"For 10 kg `price` is {_p}, and for 10.5 kg it's {_q}."
# 30 kg can't be sent
_p = _with("weight = 8.5", "weight = 30")["price"]
assert _p is None, f"For 30 kg, `price` is {_p}."
```
```wrong
weight = 8.5
price = 7
```
:::

::: exercise password "Check a new password"
Ask for a password and print exactly one line:

- `Too short` if it has fewer than 8 characters
- `Add a digit` if it's long enough, but has no digit at the end
- `OK` if both are fine

```starter
password = input("New password: ")

print("OK")
```
```input
sunflower
```
hint: `len(password)` gives the number of characters.
hint: `password[-1]` is the last character, and `.isdecimal()` says if it's a digit.
```solution
password = input("New password: ")

if len(password) < 8:
    print("Too short")
elif not password[-1].isdecimal():
    print("Add a digit")
else:
    print("OK")
```
Checking the length first has another advantage: when Python gets to `password[-1]`, there is always a last character. With an empty password, that line would fail.

```tests
# `sunflower` needs a digit
assert "Add a digit" in _output and "OK" not in _output, "`sunflower` is long enough, but it doesn't end in a digit."
# `sun7` is too short
_o = _rerun("sun7")
assert "Too short" in _o and "OK" not in _o and "digit" not in _o, f"For `sun7` I got: {_o}"
# `sunflower7` is fine
_o = _rerun("sunflower7")
assert "OK" in _o and "Too short" not in _o and "digit" not in _o, f"For `sunflower7` I got: {_o}"
# An empty password is too short
_o = _rerun("\n")
assert "Too short" in _o, f"For an empty password I got: {_o}"
```
```wrong
password = input("New password: ")
if len(password) < 8:
    print("Too short")
if not password[-1].isdecimal():
    print("Add a digit")
else:
    print("OK")
```
:::

::: exercise leap "Leap years"
A year is a leap year if you can divide it by 4. There's an exception: years you can divide by 100 aren't leap years, unless you can also divide them by 400. Set `leap` to `True` or `False`.

```starter
year = 2024

leap = False

print(year, "is a leap year:", leap)
```
hint: You can divide by 4 if `year % 4 == 0`.
hint: Start with the rarest case: 400 first, then 100, then 4.
```solution
year = 2024

if year % 400 == 0:
    leap = True
elif year % 100 == 0:
    leap = False
elif year % 4 == 0:
    leap = True
else:
    leap = False

print(year, "is a leap year:", leap)
```
You can also write it as one condition: `leap = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)`. It's shorter, but harder to read.

```tests
# 2024 is a leap year
assert leap is True, f"`leap` is {leap} for 2024."
# 2023 isn't
assert _with("year = 2024", "year = 2023")["leap"] is False, "2023 can't be divided by 4."
# 1900 isn't
assert _with("year = 2024", "year = 1900")["leap"] is False, "1900 can be divided by 100, but not by 400."
# 2000 is
assert _with("year = 2024", "year = 2000")["leap"] is True, "2000 can be divided by 400."
```
```wrong
year = 2024
leap = year % 4 == 0
```
:::

## Quiz

```quiz
? What does this print?
| x = 5
| if x > 3:
|     print("A")
| elif x > 4:
|     print("B")
+ `A` :: The first true condition wins. Python doesn't look at the `elif` any more.
- `B` :: `x > 4` is true as well, but Python never gets that far.
- `A` and `B` :: At most one of the blocks runs. For both, you'd need two separate `if`s.

? What does this print?
| x = 1
| if x > 3:
|     print("big")
| print("done")
- `big` :: 1 isn't more than 3, so that block is skipped.
+ `done` :: This line isn't indented, so it's outside the `if` and always runs.
- Nothing :: Only the indented line is skipped.

? What does this print?
| name = ""
| print("Hello", name if name else "stranger")
- `Hello` :: An empty string counts as false, so the part after `else` is used.
+ `Hello stranger` :: `name` is empty, so the expression gives `"stranger"`.
- `Hello name` :: Without quotes, `name` is the variable, not the word.

? You want to do something when `size` is `"S"` or `"M"`. Which line is right?
- `if size == "S" or "M":` :: `"M"` on its own always counts as true, so this is true for every size.
+ `if size == "S" or size == "M":` :: Both sides of `or` are complete questions.
- `if size = "S" or size = "M":` :: One `=` gives a name to a value. To compare, use `==`.

? How many blocks of one `if`, `elif`, `elif`, `else` run?
+ Exactly one :: The first condition that's true, or `else` if none is.
- Every block whose condition is true :: Python stops after the first one that fits.
- None, if all conditions are false :: Then the `else` block runs.
```
