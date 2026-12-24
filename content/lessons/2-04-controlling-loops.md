---
id: 2.4
title: Controlling loops
summary: Stop a loop early, skip a round, and put one loop inside another.
before: `while` and `for` (lessons 2.2 and 2.3)
related: 2.2, 2.3, 2.12, syntax/control-flow
source: GE011 | Automate the Boring Stuff with Python, 3rd edition | Al Sweigart | chapter 3, Loops | https://automatetheboringstuff.com/3e/chapter3.html
source: GE093 | Python documentation | Python Software Foundation | tutorial, sections 4.4 to 4.6 on break, continue, else and pass | https://docs.python.org/3/tutorial/controlflow.html#break-and-continue-statements
---

## What it is and when to use it

A loop normally does every round from start to end. Two words change that:

- `break` leaves the loop at once. Use it when you've found what you were looking for.
- `continue` skips the rest of this round and goes on with the next. Use it to pass over items that don't interest you.

You can also put a loop inside another loop. Then you can work with rows **and** columns, or compare every item with every other one.

## The syntax

### Leave early, or skip

```syntax
for number in range(1, 100):
    if number % 2 == 0:
        continue
    if number > 7:
        break
    print(number)
---
continue :: Skip what's left of the block, and start the next round.
break :: Leave the loop. Python goes on with the first line after it.
```

This prints 1, 3, 5 and 7. Both words only affect the loop they're in, and they nearly always sit in an `if`.

### else after a loop

```syntax
for letter in word:
    if letter == "x":
        print("Found")
        break
else:
    print("Not there")
---
else: :: In line with `for`, not with `if`. It runs when the loop came to its end **without** `break`.
```

Read this `else` as "if we never had to break". It's most useful after a search. It's not used very often, so a comment helps.

### A loop in a loop

```syntax
for row in range(3):
    for column in range(4):
        print("*", end="")
    print()
---
for row in range(3): :: The outer loop. It makes three rounds.
    for column in range(4): :: The inner loop. It starts again in **every** round of the outer one, so 3 × 4 stars in all.
    print() :: In line with the inner loop: it runs once per row, and ends the line.
```

## Examples

### Stop when you've found it

```python "The first number that fits"
number = 1

while True:
    if number % 7 == 0 and number % 5 == 3:
        break
    number += 1

print("Found:", number)
```
```output
Found: 28
```

`while True` never ends by itself, so `break` has to do it. This form is useful when the place to stop is in the middle of the block and not at the top.

### Ask until the answer is good

```python "Three ways to get it wrong"
while True:
    answer = input("Number from 1 to 10: ").strip()
    if not answer.isdecimal():
        print("Please type a whole number.")
        continue
    number = int(answer)
    if 1 <= number <= 10:
        break
    print("Between 1 and 10, please.")

print("Thanks, I'll use", number)
```
```output
Number from 1 to 10: seven
Please type a whole number.
Number from 1 to 10: 70
Between 1 and 10, please.
Number from 1 to 10: 7
Thanks, I'll use 7
```
```input
seven
70
7
```

`continue` sends you back up when the answer isn't a number, so `int` only ever gets something it can use. After the loop you know for sure that `number` is fine.

### Search, and say so if it isn't there

```python "Is it a prime number?"
number = 91

for divisor in range(2, number):
    if number % divisor == 0:
        print(number, "=", divisor, "x", number // divisor)
        break
else:
    # no divisor found, so we never got to break
    print(number, "is prime")
```
```output
91 = 7 x 13
```

Try 97. Then the loop reaches its end, and the `else` block runs.

### Rows and columns

```python "A small multiplication table"
for row in range(1, 5):
    for column in range(1, 6):
        print(f"{row * column:4}", end="")
    print()
```
```output
   1   2   3   4   5
   2   4   6   8  10
   3   6   9  12  15
   4   8  12  16  20
```

For every row, the inner loop goes through all the columns. The `:4` gives each number four places, so the columns line up.

### A realistic one: check a text message

```python "Words that are too long for a sign"
text = "welcome to our extraordinarily comfortable waiting room 2"
checked = 0

for word in text.split():
    if word.isdecimal():
        continue
    checked += 1
    if len(word) > 12:
        print("Too long:", word)
        break
else:
    print("Every word fits.")

print("Words checked:", checked)
```
```output
Too long: extraordinarily
Words checked: 4
```

The loop goes through the words that `split` gives, skips numbers, and stops at the first problem.

> **Try this:** replace `extraordinarily` with `very` and run it again. Which line runs now, and how many words are checked?

## Common mistakes

### break in the wrong place

```python wrong "Only one round"
for number in range(1, 6):
    if number % 4 == 0:
        print("Found", number)
    break
print("Stopped at", number)
```
```output
Stopped at 1
```

`break` is in line with the `if`, so it always runs, in the first round. Indent it further, so that it belongs to the `if`:

```python fixed "Only break when you found it"
for number in range(1, 6):
    if number % 4 == 0:
        print("Found", number)
        break
print("Stopped at", number)
```
```output
Found 4
Stopped at 4
```

### Thinking that break leaves both loops

```python wrong "It goes on with the next row"
for row in range(3):
    for column in range(3):
        if row + column == 2:
            print("Found at", row, column)
            break
```
```output
Found at 0 2
Found at 1 1
Found at 2 0
```

`break` only leaves the inner loop, and the outer one carries on. One way out is to remember that you're done:

```python fixed "Tell the outer loop too"
found = False
for row in range(3):
    for column in range(3):
        if row + column == 2:
            print("Found at", row, column)
            found = True
            break
    if found:
        break
```
```output
Found at 0 2
```

When you know how to write functions, there's a neater way: `return` leaves all the loops at once.

### continue that skips the change

```still wrong "This one never ends"
number = 0
while number < 5:
    if number == 3:
        continue
    print(number)
    number += 1
```

At 3, `continue` jumps back up before `number += 1` can run, so it stays 3 forever. Change the number first, or use `for`, which can't forget it:

```python fixed "for moves on by itself"
for number in range(5):
    if number == 3:
        continue
    print(number, end=" ")
```
```output
0 1 2 4 
```

### else in line with the if

```python wrong "It says no four times"
for letter in "piano":
    if letter == "o":
        print("Found an o")
        break
    else:
        print("No o here")
```
```output
No o here
No o here
No o here
No o here
Found an o
```

This `else` belongs to the `if`, so it gives its verdict after every single letter. You only know that there's no `o` after the last one:

```python fixed "else belongs to the loop"
for letter in "piano":
    if letter == "o":
        print("Found an o")
        break
else:
    print("No o here")
```
```output
Found an o
```

## Exercises

::: exercise first-digit "Find the first digit"
Go through `text` and put the first digit you meet in `digit`. If there's none, `digit` stays an empty string.

```starter
text = "Gate B27, seat 14"
digit = ""

print(digit)
```
hint: Use `letter.isdecimal()` to recognise a digit.
hint: After you've stored it, stop the loop. Otherwise the next digit replaces it.
```solution
text = "Gate B27, seat 14"
digit = ""

for letter in text:
    if letter.isdecimal():
        digit = letter
        break

print(digit)
```

```tests
# The first digit is 2
assert digit == "2", f"`digit` is `{digit}`."
# Without a digit it stays empty
_d = _with("Gate B27, seat 14", "no digits")["digit"]
assert _d == "", f"For `no digits` I got `{_d}`."
```
```wrong
text = "Gate B27, seat 14"
digit = ""
for letter in text:
    if letter.isdecimal():
        digit = letter
```
:::

::: exercise skip-multiples "Leave some out"
Add up the numbers from 1 to 40, but leave out the ones you can divide by 3. Put the answer in `total`.

```starter
total = 0

print(total)
```
hint: In the loop, use `continue` for the numbers you want to leave out.
```solution
total = 0

for number in range(1, 41):
    if number % 3 == 0:
        continue
    total += number

print(total)
```
Without `continue` it's just as short: `if number % 3 != 0: total += number`, on two lines.

```tests
# `total` is right
assert total == 547, f"`total` is {total}."
# It uses a loop
assert "for" in _source or "while" in _source, "Let a loop do the adding."
```
```wrong
total = 0
for number in range(1, 40):
    if number % 3 == 0:
        continue
    total += number
```
:::

::: exercise staircase "A staircase"
Print a staircase of `height` rows. Row 1 has one `#`, row 2 has two, and so on. Use a loop in a loop, and don't use `"#" * n`.

```starter
height = 4

print("#")
```
hint: The outer loop goes through the rows, 1 to `height`.
hint: The inner loop prints as many signs as the number of the row: `for step in range(row):`.
hint: Use `end=""` for the signs, and an empty `print()` after the inner loop.
```solution
height = 4

for row in range(1, height + 1):
    for step in range(row):
        print("#", end="")
    print()
```
In real life you'd write `print("#" * row)`. The loop in a loop is good practice for when the columns aren't all the same.

```tests
# Four rows, each one longer
assert _output.split() == ["#", "##", "###", "####"], f"I got:\n{_output}"
# It works for another height
_o = _with("height = 4", "height = 6")["_output"]
assert _o.split() == ["#" * _n for _n in range(1, 7)], f"For a height of 6 I got:\n{_o}"
# It uses two loops
assert _source.count("for ") + _source.count("while ") >= 2, "Use a loop inside a loop."
```
```wrong
height = 4
for row in range(1, height + 1):
    for step in range(height):
        print("#", end="")
    print()
```
:::

::: exercise shopping "Add until done"
Ask for prices with `input("Price: ")` until someone types `done`. Skip answers that start with a minus sign and print `Skipped` for them. At the end, print the total with two decimals, like `Total: 12.50`.

```starter
total = 0

print(f"Total: {total:.2f}")
```
```input
4.50
-3
8
done
```
hint: Start with `while True:` and ask the question in the block.
hint: First check for `done` and `break`. Then check for the minus sign and `continue`. Only then turn the text into a number.
```solution
total = 0

while True:
    answer = input("Price: ")
    if answer == "done":
        break
    if answer.startswith("-"):
        print("Skipped")
        continue
    total += float(answer)

print(f"Total: {total:.2f}")
```
The order is important: `float("done")` would stop the program.

```tests
# The total is 12.50
assert "Total: 12.50" in _output, f"I got:\n{_output}"
# The negative price is skipped once
assert _output.count("Skipped") == 1, f"`Skipped` appears {_output.count('Skipped')} times."
# It works when you're done straight away
_o = _rerun("done")
assert "Total: 0.00" in _o, f"With only `done` I got:\n{_o}"
# It works for other prices
_o = _rerun("1\n2\n3.25\n-1\n-2\ndone")
assert "Total: 6.25" in _o and _o.count("Skipped") == 2, f"With 1, 2, 3.25, -1, -2 I got:\n{_o}"
```
```wrong
total = 0
while True:
    answer = input("Price: ")
    if answer == "done":
        break
    total += float(answer)
print(f"Total: {total:.2f}")
```
:::

## Quiz

```quiz
? What does this print?
| for n in range(1, 6):
|     if n == 3:
|         break
|     print(n, end=" ")
+ `1 2` :: At 3 the loop ends before `print` runs.
- `1 2 3` :: `break` comes before `print`, so the 3 isn't printed.
- `1 2 4 5` :: That's what `continue` would do.

? What does this print?
| for n in range(1, 6):
|     if n == 3:
|         continue
|     print(n, end=" ")
- `1 2` :: That's what `break` would do.
+ `1 2 4 5` :: Only the round with 3 is cut short.
- `3` :: `continue` skips that round. It doesn't select it.

? What does this print?
| for n in range(3):
|     if n == 5:
|         break
| else:
|     print("no five")
+ `no five` :: `break` never ran, so the `else` of the loop does.
- Nothing :: That would be right if `break` had run.
- `no five no five no five` :: The `else` is in line with `for`, so it runs once, after the loop.

? What does this print?
| count = 0
| for a in range(3):
|     for b in range(4):
|         count += 1
| print(count)
- `7` :: The inner loop runs completely in every round of the outer one.
+ `12` :: Three rounds, with four each time.
- `4` :: That's only one round of the outer loop.
```
