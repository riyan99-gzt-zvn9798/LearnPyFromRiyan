---
id: 2.3
title: Repeating with for
summary: Go through a text or a range of numbers, one item at a time.
before: strings and `while` (lessons 1.6 and 2.2)
related: 2.2, 2.4, 3.3, syntax/control-flow
source: GE011 | Automate the Boring Stuff with Python, 3rd edition | Al Sweigart | chapter 3, Loops | https://automatetheboringstuff.com/3e/chapter3.html
source: GE142 | Think Python, 3rd edition | Allen B. Downey | chapter 3, Functions (the section on repetition) | https://allendowney.github.io/ThinkPython/chap03.html
source: GE142 | Think Python, 3rd edition | Allen B. Downey | chapter 7, Iteration and Search | https://allendowney.github.io/ThinkPython/chap07.html
source: GE093 | Python documentation | Python Software Foundation | tutorial, sections 4.2 and 4.3 on for and range | https://docs.python.org/3/tutorial/controlflow.html#for-statements
---

## What it is and when to use it

A `for` loop takes the items of something one by one, and runs its block once for each of them. The items can be the characters of a string, a range of numbers, and later the lines of a file or the values in a list.

Use it when you want to do the same thing **with every item**, or a **known number of times**. You don't have to start a counter, change it or check when to stop: Python does all three. That makes `for` shorter than `while` and harder to get wrong.

## The syntax

### Go through something

```syntax
for letter in "tea":
    print(letter)
---
for :: Starts the loop.
letter :: A name you choose. In each round it leads to the next item.
in "tea" :: What to go through.
    print(letter) :: The block. It runs once for every item.
```

### Go through numbers

```syntax
for number in range(1, 6):
    print(number)
---
range(1, 6) :: The whole numbers from 1 up to 6, **without 6**: so 1, 2, 3, 4 and 5.
```

`range` counts the way slices do: the start is in, the stop is out. It has three forms:

| You write | You get |
|---|---|
| `range(4)` | 0, 1, 2, 3 |
| `range(2, 6)` | 2, 3, 4, 5 |
| `range(0, 20, 5)` | 0, 5, 10, 15 |
| `range(3, 0, -1)` | 3, 2, 1 |

With one number, it starts at 0 and gives you that many rounds. The third number is the step, and it can be negative to count down.

## See it happen

```visual "One letter at a time"
word = "ab"
out = ""
for c in word:
    out = c + out
---
- The text to go through.
- An empty string, ready to be filled.
- The first round starts: `c` leads to the first letter.
- The letter goes in front of what was there.
- Back at the top, `c` moves on to the next letter.
- `b` goes in front of `a`. The word is now the other way round.
- There are no letters left, so the loop ends. `c` keeps its last value.
```

## Examples

### Every letter

```python "Spell a name"
for letter in "Mina":
    print(letter.upper(), end=" ")
print()
```
```output
M I N A 
```

The empty `print()` at the end finishes the line.

### A number of times

```python "Three tickets"
for number in range(1, 4):
    print(f"Ticket {number} of 3")
```
```output
Ticket 1 of 3
Ticket 2 of 3
Ticket 3 of 3
```

### Add things up

```python "The sum of 1 to 100"
total = 0
for number in range(1, 101):
    total += number

print(total)
```
```output
5050
```

This is a pattern you'll use all the time: start with 0 **before** the loop, add something **in** it, and look at the result **after** it.

### Count what fits

```python "How many vowels?"
text = "Every good idea starts small"
vowels = 0

for letter in text.lower():
    if letter in "aeiou":
        vowels += 1

print(vowels, "vowels in", len(text), "characters")
```
```output
9 vowels in 28 characters
```

An `if` inside a loop is asked again for every letter. `letter in "aeiou"` is true if the letter is one of those five.

### Build a new string

```python "Put a dash after every second digit"
number = "0612345678"
result = ""

for position in range(len(number)):
    if position > 0 and position % 2 == 0:
        result += "-"
    result += number[position]

print(result)
```
```output
06-12-34-56-78
```

Sometimes you need to know where you are, and not only which letter it is. `range(len(number))` gives every position: here 0 to 9. The character comes from `number[position]`.

### A realistic one: a table of prices

```python "Prices for a group"
price = 14.5

print("People   Price")
for people in range(5, 31, 5):
    total = people * price
    if people >= 20:
        total *= 0.9
    print(f"{people:6}{total:8.2f}")
```
```output
People   Price
     5   72.50
    10  145.00
    15  217.50
    20  261.00
    25  326.25
    30  391.50
```

> **Try this:** change the loop so that the table has a line for every 10 people, up to 50.

## Common mistakes

### Missing the last number

```python wrong "It stops at 4"
for number in range(1, 5):
    print(number, end=" ")
```
```output
1 2 3 4 
```

The stop value isn't included. To get 5 as well, stop one further:

```python fixed "Up to and including 5"
for number in range(1, 6):
    print(number, end=" ")
```
```output
1 2 3 4 5 
```

### Looping over a number

```python wrong "A number has no items"
for number in 5:
    print(number)
```
```output
Traceback (most recent call last):
  File "main.py", line 1, in <module>
    for number in 5:
                  ^
TypeError: 'int' object is not iterable
```

"Not iterable" means that Python can't go through it item by item. You want the numbers below 5, so you need `range`:

```python fixed "range makes the numbers"
for number in range(5):
    print(number, end=" ")
```
```output
0 1 2 3 4 
```

### Resetting the total in every round

```python wrong "Only the last one is left"
for number in range(1, 5):
    total = 0
    total += number
print(total)
```
```output
4
```

`total = 0` is in the block, so everything is thrown away at the start of each round.

```python fixed "Start before the loop"
total = 0
for number in range(1, 5):
    total += number
print(total)
```
```output
10
```

### Changing the loop variable yourself

```python wrong "This doesn't skip anything"
for number in range(4):
    print(number, end=" ")
    number += 2
```
```output
0 1 2 3 
```

At the start of each round, `for` gives the name its next value, whatever you did to it. To take bigger steps, tell `range`:

```python fixed "Steps of 2"
for number in range(0, 8, 2):
    print(number, end=" ")
```
```output
0 2 4 6 
```

## Exercises

::: exercise table-seven "The table of seven"
Print the table of 7, from `1 x 7 = 7` to `10 x 7 = 70`, one per line.

```starter
print("1 x 7 = 7")
```
hint: Which numbers should `range` give? They start at 1 and include 10.
hint: Use an f-string: `f"{number} x 7 = {number * 7}"`.
```solution
for number in range(1, 11):
    print(f"{number} x 7 = {number * 7}")
```

```tests
# There are ten lines
_lines = _output.strip().split("\n")
assert len(_lines) == 10, f"I count {len(_lines)} lines."
# Every line is right
for _n, _line in enumerate(_lines, 1):
    assert _line.strip() == f"{_n} x 7 = {_n * 7}", f"Line {_n} is `{_line}`."
# It uses a loop
assert "for" in _source, "Use a `for` loop, so you don't have to type every line."
```
```wrong
for number in range(1, 10):
    print(f"{number} x 7 = {number * 7}")
```
:::

::: exercise count-e "Count a letter"
Count how often the letter `e` is in `text`, as a capital or a small letter. Put the number in `count`. Use a loop and not the method `count`.

```starter
text = "Every elephant eats leaves"
count = 0

print(count)
```
hint: Go through `text.lower()`, so that you only have to look for the small letter.
hint: In the loop: `if letter == "e":` and then add 1.
```solution
text = "Every elephant eats leaves"
count = 0

for letter in text.lower():
    if letter == "e":
        count += 1

print(count)
```
Without `lower`, you'd need `if letter == "e" or letter == "E":`.

```tests
# `count` is right
assert count == 7, f"`count` is {count}."
# It works for another text
_c = _with("Every elephant eats leaves", "Eel")["count"]
assert _c == 2, f"For `Eel` I got {_c}."
# It uses a loop
assert "for" in _source and ".count(" not in _source, "Use a `for` loop here."
```
```wrong
text = "Every elephant eats leaves"
count = 0
for letter in text:
    if letter == "e":
        count += 1
```
:::

::: exercise factorial "Multiply them all"
The **factorial** of 5 is 1 × 2 × 3 × 4 × 5 = 120. Work out the factorial of `n` and call it `result`.

```starter
n = 5
result = 0

print(result)
```
hint: It works like adding up, but with `*=`.
hint: What should `result` be before the loop? If it's 0, it stays 0, whatever you multiply it by.
```solution
n = 5
result = 1

for number in range(1, n + 1):
    result *= number

print(result)
```
A sum starts at 0 and a product starts at 1, because those are the values that change nothing.

```tests
# The factorial of 5 is 120
assert result == 120, f"`result` is {result}."
# The factorial of 10 is 3628800
_r = _with("n = 5", "n = 10")["result"]
assert _r == 3628800, f"For n = 10 I got {_r}."
# The factorial of 1 is 1
_r = _with("n = 5", "n = 1")["result"]
assert _r == 1, f"For n = 1 I got {_r}."
```
```wrong
n = 5
result = 1
for number in range(1, n):
    result *= number
```
:::

::: exercise hide-digits "Hide the digits"
Make a new string called `safe` from `text`, with a `#` in place of every digit.

```starter
text = "Call 555-0147 after 18:00"
safe = ""

print(safe)
```
hint: Go through the text and add one character to `safe` in every round: either `#` or the letter itself.
hint: `letter.isdecimal()` is true for a digit.
```solution
text = "Call 555-0147 after 18:00"
safe = ""

for letter in text:
    if letter.isdecimal():
        safe += "#"
    else:
        safe += letter

print(safe)
```

```tests
# Every digit is hidden
assert safe == "Call ###-#### after ##:##", f"`safe` is `{safe}`."
# It works for another text
_s = _with("Call 555-0147 after 18:00", "Room 9b")["safe"]
assert _s == "Room #b", f"For `Room 9b` I got `{_s}`."
```
```wrong
text = "Call 555-0147 after 18:00"
safe = ""
for letter in text:
    if letter.isdecimal():
        safe += "#"
```
:::

## Quiz

```quiz
? What does this print?
| for n in range(3):
|     print(n, end=" ")
- `1 2 3` :: With one number, `range` starts at 0.
+ `0 1 2` :: Three numbers, starting at 0. The 3 isn't included.
- `0 1 2 3` :: The stop value isn't included.

? What does this print?
| for n in range(10, 4, -2):
|     print(n, end=" ")
+ `10 8 6` :: It counts down in steps of 2, and stops before it gets to 4.
- `10 8 6 4` :: The stop value isn't included when you count down either.
- `4 6 8 10` :: The first number is the start.

? What does this print?
| text = ""
| for c in "abc":
|     text = c + text
| print(text)
- `abc` :: For that, the letter would have to go at the end: `text + c`.
+ `cba` :: Every new letter goes in front, so the last one comes first.
- `c` :: `text` is part of the sum, so the earlier letters aren't lost.

? How many rounds does `for n in range(2, 7):` make?
- 7 :: That's the stop value.
- 6 :: The start is included and the stop isn't, so it's 7 - 2.
+ 5 :: They are 2, 3, 4, 5 and 6.

? You want to ask for a password until it's right. Which loop fits best?
+ `while` :: You don't know how many tries it will take.
- `for` :: This one is for a known number of rounds, or for a set of items.
- `if` :: It asks only once. A second wrong try would go unnoticed.
```
