---
id: 2.5
title: Choosing with match
summary: Compare one value with a list of possible cases, with `match` and `case`.
before: `if` and strings (lessons 2.1 and 1.8)
related: 2.1, 3.12, 5.11, syntax/control-flow
source: GE093 | Python documentation | Python Software Foundation | tutorial, section 4.7 on match | https://docs.python.org/3/tutorial/controlflow.html#match-statements
source: GE093 | Python documentation | Python Software Foundation | The match statement | https://docs.python.org/3/reference/compound_stmts.html#the-match-statement
---

## What it is and when to use it

Sometimes a whole row of `elif` lines asks the same thing: is it this? Or this? Or this? `match` was made for that. You name the value once, and then list the **cases**.

Use it when one value decides what happens and you know the possible values: a command someone typed, a menu choice, a code from a machine, the day of the week.

Use `if` when you compare with *more than* or *less than*, or when the questions are about different things.

`match` came with Python 3.10. In an older version it gives a syntax error.

## The syntax

```syntax
match command:
    case "start":
        print("Here we go")
    case "stop" | "quit":
        print("Goodbye")
    case _:
        print("I don't know that one")
---
match command: :: The value to look at. It's worked out once.
case "start": :: Runs its block if the value equals `"start"`.
"stop" | "quit" :: Either one. In a case you write `|`, not `or`.
case _: :: The underscore fits everything. Put it last: it's the `else` of `match`.
```

Python goes down the cases and runs **the first one that fits**. Then it's done. You don't need `break`, as you do in some other languages. If nothing fits and there's no `case _`, nothing happens.

## Examples

### A number with a meaning

```python "What does the web server say?"
status = 404

match status:
    case 200:
        print("Everything is fine")
    case 404:
        print("Page not found")
    case 500:
        print("The server has a problem")
    case _:
        print("Code", status)
```
```output
Page not found
```

### Several values for one case

```python "Days in a month"
month = 9

match month:
    case 2:
        days = 28
    case 4 | 6 | 9 | 11:
        days = 30
    case _:
        days = 31

print("Month", month, "has", days, "days")
```
```output
Month 9 has 30 days
```

February comes first, then the four short months, and everything that's left has 31 days. (Leap years are for another day.)

### Commands for a small robot

```python "Move around on a grid"
x = 0
y = 0

for step in "RRUUL":
    match step:
        case "U":
            y += 1
        case "D":
            y -= 1
        case "R":
            x += 1
        case "L":
            x -= 1

print("The robot is at", x, y)
```
```output
The robot is at 1 2
```

The loop takes one letter at a time, and `match` says what each letter does.

### A realistic one: a menu

```python "A bank menu"
balance = 200

while True:
    choice = input("(b)alance, (d)eposit, (q)uit: ").strip().lower()
    match choice:
        case "b" | "balance":
            print("You have", balance)
        case "d" | "deposit":
            amount = int(input("How much? "))
            balance += amount
            print("Added", amount)
        case "q" | "quit":
            break
        case "":
            print("Please type a letter.")
        case _:
            print("Sorry, I don't know", choice)

print("Goodbye")
```
```output
(b)alance, (d)eposit, (q)uit: d
How much? 50
Added 50
(b)alance, (d)eposit, (q)uit: help
Sorry, I don't know help
(b)alance, (d)eposit, (q)uit: B
You have 250
(b)alance, (d)eposit, (q)uit: q
Goodbye
```
```input
d
50
help
B
q
```

`break` in a case leaves the `while` loop, because `match` isn't a loop.

> **Try this:** add a case for `w`, which takes money out. What should happen if there isn't enough?

## Common mistakes

### Using a variable as a case

```python wrong "It says red for everything"
red = "#ff0000"
colour = "#00ff00"

match colour:
    case red:
        print("That's red")
```
```output
That's red
```

A plain name in a case isn't compared. It **catches** the value: Python says "whatever it is, call it `red`". So this case always fits, and your variable `red` now has another value. Write the value itself, or use `if`:

```python fixed "An ordinary comparison"
red = "#ff0000"
colour = "#00ff00"

if colour == red:
    print("That's red")
else:
    print("Another colour")
```
```output
Another colour
```

Catching values can be very useful. Lesson [[3.12|3.12]] shows how.

### Putting the catch-all first

```python wrong "The other cases can't be reached"
size = "M"
match size:
    case _:
        print("Unknown size")
    case "M":
        print("Medium")
```
```output
  File "main.py", line 3
SyntaxError: wildcard makes remaining patterns unreachable
```

Nothing could ever get past `case _`, so Python refuses to start. Put it at the end:

```python fixed "Last in line"
size = "M"
match size:
    case "M":
        print("Medium")
    case _:
        print("Unknown size")
```
```output
Medium
```

### Writing or between the values

```python wrong "or doesn't work here"
answer = "y"
match answer:
    case "y" or "yes":
        print("Agreed")
```
```output
  File "main.py", line 3
    case "y" or "yes":
             ^^
SyntaxError: invalid syntax
```

A case isn't a condition but a pattern, and patterns use `|`:

```python fixed "A vertical bar"
answer = "y"
match answer:
    case "y" | "yes":
        print("Agreed")
```
```output
Agreed
```

### Forgetting that text and numbers differ

```python wrong "2 isn't '2'"
choice = input("1 = tea, 2 = coffee: ")
match choice:
    case 1:
        print("Tea")
    case 2:
        print("Coffee")
```
```output
1 = tea, 2 = coffee: 2
```
```input
2
```

`input` gives you a string, and no string equals the number 2. There's no `case _`, so you don't even get a message. Put quotes around the values:

```python fixed "Text with text"
choice = input("1 = tea, 2 = coffee: ")
match choice:
    case "1":
        print("Tea")
    case "2":
        print("Coffee")
    case _:
        print("Please type 1 or 2.")
```
```output
1 = tea, 2 = coffee: 2
Coffee
```
```input
2
```

## Exercises

::: exercise traffic "Traffic lights"
Use `match` to set `action`: `"stop"` for red, `"go"` for green, `"wait"` for yellow and orange, and `"unknown"` for any other colour.

```starter
colour = "orange"
action = ""

print(action)
```
hint: Yellow and orange can share one case: `case "yellow" | "orange":`.
hint: The last case is `case _:`.
```solution
colour = "orange"
action = ""

match colour:
    case "red":
        action = "stop"
    case "green":
        action = "go"
    case "yellow" | "orange":
        action = "wait"
    case _:
        action = "unknown"

print(action)
```

```tests
# Orange means wait
assert action == "wait", f"For orange, `action` is `{action}`."
# The other colours
for _c, _a in (("red", "stop"), ("green", "go"), ("yellow", "wait"), ("pink", "unknown")):
    _got = _with('colour = "orange"', f'colour = "{_c}"')["action"]
    assert _got == _a, f"For {_c}, `action` is `{_got}`."
# It uses match
assert "match" in _source, "Use `match` for this one."
```
```wrong
colour = "orange"
match colour:
    case "red":
        action = "stop"
    case "green":
        action = "go"
    case _:
        action = "wait"
```
:::

::: exercise calculator "A tiny calculator"
Work out `result` from `a`, `b` and the sign in `sign`: `+`, `-`, `*` or `/`. For any other sign, and when you'd divide by zero, `result` should be `None`.

```starter
a = 12
b = 4
sign = "*"
result = None

print(result)
```
hint: `match sign:` with a case for each sign.
hint: Inside `case "/":` you can use an `if` to check `b`.
```solution
a = 12
b = 4
sign = "*"
result = None

match sign:
    case "+":
        result = a + b
    case "-":
        result = a - b
    case "*":
        result = a * b
    case "/":
        if b != 0:
            result = a / b

print(result)
```
There's no `case _` here, and it isn't needed: `result` is already `None`.

```tests
# 12 * 4 is 48
assert result == 48, f"`result` is {result}."
# The other signs
for _s, _r in (("+", 16), ("-", 8), ("/", 3), ("?", None)):
    _got = _with('sign = "*"', f'sign = "{_s}"')["result"]
    assert _got == _r, f"For `12 {_s} 4` I got {_got}."
# Dividing by zero gives None
_got = _with('sign = "*"', 'sign = "/"', "b = 4", "b = 0")["result"]
assert _got is None, f"For `12 / 0` I got {_got}."
```
```wrong
a = 12
b = 4
sign = "*"
match sign:
    case "+":
        result = a + b
    case "-":
        result = a - b
    case "*":
        result = a * b
    case "/":
        result = a / b
    case _:
        result = None
```
:::

::: exercise roman "Roman digits"
Change a Roman digit into a number: I is 1, V is 5, X is 10, L is 50, C is 100. Add up all the digits in `roman` and call the sum `total`. You don't have to deal with numbers like IV, where a small digit comes first.

```starter
roman = "CLXVII"
total = 0

print(total)
```
hint: Loop over the letters, with `match` in the loop.
hint: Each case adds something to `total`.
```solution
roman = "CLXVII"
total = 0

for digit in roman:
    match digit:
        case "I":
            total += 1
        case "V":
            total += 5
        case "X":
            total += 10
        case "L":
            total += 50
        case "C":
            total += 100

print(total)
```
In module 3 you'll meet dictionaries, which can do this in two lines.

```tests
# CLXVII is 167
assert total == 167, f"`total` is {total}."
# It works for other numbers
for _r, _n in (("XXIII", 23), ("CCLV", 255)):
    _got = _with('"CLXVII"', f'"{_r}"')["total"]
    assert _got == _n, f"For {_r} I got {_got}."
```
```wrong
roman = "CLXVII"
total = 0
match roman:
    case "CLXVII":
        total = 167
```
:::

## Quiz

```quiz
? What does this print?
| n = 3
| match n:
|     case 1 | 2:
|         print("low")
|     case 3 | 4:
|         print("middle")
|     case _:
|         print("high")
- `low` :: 3 isn't 1 or 2.
+ `middle` :: The first case that fits is `3 | 4`.
- `high` :: `case _` only gets what the others left.

? What does this print?
| word = "Stop"
| match word:
|     case "stop":
|         print("stopping")
|     case _:
|         print("no idea")
- `stopping` :: A capital makes it another string. `match word.lower():` would fit.
+ `no idea` :: `"Stop"` isn't equal to `"stop"`.
- Nothing :: `case _` fits everything, so something is always printed.

? What happens if no case fits and there's no `case _`?
+ Nothing. The program goes on after the `match` :: That can hide a mistake, so a last case with a message is often a good idea.
- Python stops with an error :: It just carries on.
- The last case runs :: Only a case that fits runs.

? Which of these is better with `if` than with `match`?
- Choosing by the name of a weekday :: One value and a few fixed possibilities: `match` is good at that.
+ Finding out if a temperature is above 25 :: `match` compares with fixed values. For more and less you need `if`.
- Reacting to the letter someone typed :: That's a typical job for `match`.
```
