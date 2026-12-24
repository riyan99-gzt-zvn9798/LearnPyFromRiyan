---
id: 2.2
title: Repeating with while
summary: Run the same lines again and again, for as long as something is true.
before: comparisons and `if` (lessons 1.11 and 2.1)
related: 2.1, 2.3, 2.4, syntax/control-flow
source: GE011 | Automate the Boring Stuff with Python, 3rd edition | Al Sweigart | chapter 3, Loops | https://automatetheboringstuff.com/3e/chapter3.html
source: GE142 | Think Python, 3rd edition | Allen B. Downey | chapter 7, Iteration and Search | https://allendowney.github.io/ThinkPython/chap07.html
source: GE093 | Python documentation | Python Software Foundation | The while statement | https://docs.python.org/3/reference/compound_stmts.html#the-while-statement
---

## What it is and when to use it

A **loop** runs the same lines more than once. `while` is the simplest one: it looks at a condition, runs its block if the condition is true, and then goes back up to look again. It stops when the condition is false.

Use `while` when you **don't know in advance how many times** something has to happen:

- keep asking until someone types a sensible answer
- keep saving until there's enough money
- keep reading until there's nothing left to read

If you do know how often, or you want to go through a text or a list, a `for` loop is shorter. That's the [[2.3|next lesson]].

## The syntax

```syntax
count = 1
while count <= 3:
    print(count)
    count += 1
---
count = 1 :: Gives the condition something to look at. It happens once, before the loop.
while :: Starts the loop.
count <= 3 :: The condition. Python checks it before every round, including the first.
    print(count) :: The block. All the indented lines run in every round.
    count += 1 :: Changes something, so that the condition becomes false one day.
```

Every `while` loop needs those three things: a **start**, a **condition** and a **change**. If one is missing, the loop never begins or never ends.

## See it happen

Watch the line that's marked. It jumps back up after every round.

```visual "Two rounds and a last look"
n = 1
while n <= 2:
    n += 1
word = "done"
---
- `n` starts at 1.
- Is 1 at most 2? Yes, so the block runs.
- `n` becomes 2. This is the end of the block, so Python goes back up.
- Is 2 at most 2? Yes, so there's another round.
- `n` becomes 3.
- Is 3 at most 2? No. Python skips the block and leaves the loop.
- The program goes on with the first line after the loop.
```

## Examples

### Count down

```python "Three, two, one"
seconds = 3

while seconds > 0:
    print(seconds)
    seconds -= 1

print("Go!")
```
```output
3
2
1
Go!
```

`Go!` isn't indented, so it waits until the loop has finished.

### Repeat until it's enough

```python "When can you buy the bike?"
saved = 120
months = 0

while saved < 400:
    saved += 45
    months += 1

print("After", months, "months you have", saved, "euros.")
```
```output
After 7 months you have 435 euros.
```

Nobody told the program how many rounds to make. It finds out, and `months` keeps count. A variable that goes up by one in every round is called a **counter**.

### Keep asking until the answer makes sense

```python "Only yes or no"
answer = ""

while answer != "yes" and answer != "no":
    answer = input("Shall I save it? ").strip().lower()

print("You said", answer)
```
```output
Shall I save it? maybe
Shall I save it? sure
Shall I save it? YES
You said yes
```
```input
maybe
sure
YES
```

`answer` starts as an empty string, so the condition is true the first time and the question is asked at least once.

### Stop at a special value

```python "Add up amounts until 0"
total = 0
amount = float(input("Amount (0 to stop): "))

while amount != 0:
    total += amount
    amount = float(input("Amount (0 to stop): "))

print(f"Total: {total:.2f}")
```
```output
Amount (0 to stop): 12.50
Amount (0 to stop): 3.20
Amount (0 to stop): 8
Amount (0 to stop): 0
Total: 23.70
```
```input
12.50
3.20
8
0
```

The 0 doesn't belong to the data. It only says "that's all". Such a value is called a **sentinel**. The question is there twice: once to get the first amount, and once at the end of each round to get the next.

### A realistic one: savings with interest

```python "How long until the money doubles?"
start = 1000
rate = 0.04
balance = start
years = 0

while balance < 2 * start:
    balance = balance * (1 + rate)
    years += 1
    if years % 5 == 0:
        print(f"After {years:2} years: {balance:8.2f}")

print(f"Doubled after {years} years, with {balance:.2f}.")
```
```output
After  5 years:  1216.65
After 10 years:  1480.24
After 15 years:  1800.94
Doubled after 18 years, with 2025.82.
```

The `if` is in the block of the loop, so it's asked in every round. It lets only every fifth year through, which keeps the list short.

> **Try this:** what happens to the number of years if the rate is 8 percent?

## Common mistakes

### A loop that never ends

```still wrong "Nothing changes, so nothing stops"
count = 1
while count <= 3:
    print(count)
```

`count` stays 1, so the condition stays true and the program prints 1 forever. This is an **infinite loop**. Try it in one of the boxes on this page: the Run button turns into Stop. In a terminal you stop it with Ctrl+C. Then add the line that changes something:

```python fixed "Each round brings the end closer"
count = 1
while count <= 3:
    print(count)
    count += 1
```
```output
1
2
3
```

### The change is outside the loop

A line can be there and still not help. If `count += 1` isn't indented, it's after the loop, and Python never gets to it. Check that the change starts with the same number of spaces as the rest of the block.

### Changing before you use it

```python wrong "Where's the 1?"
count = 1
while count <= 3:
    count += 1
    print(count)
```
```output
2
3
4
```

The number goes up before it's printed, so you see 2 to 4. Change the order:

```python fixed "Use it, then change it"
count = 1
while count <= 3:
    print(count)
    count += 1
```
```output
1
2
3
```

### Waiting for an exact decimal number

```python wrong "It steps right over 0.3"
level = 0.0
while level != 0.3 and level < 0.6:
    level += 0.1
print(level)
```
```output
0.6
```

Three times 0.1 isn't exactly 0.3 in Python (see [[1.5|lesson 1.5]]), so `level != 0.3` stays true. Only the second condition ends this loop. With decimal numbers, ask if you've **passed** a point, and count in whole numbers if you can:

```python fixed "Count tenths"
tenths = 0
while tenths < 3:
    tenths += 1
print(tenths / 10)
```
```output
0.3
```

## Exercises

::: exercise countdown "Every second number"
Print the even numbers from 10 down to 2, each on its own line.

```starter
number = 10

print(number)
```
hint: Print the number in the loop, and then take off 2.
hint: The loop goes on while `number` is more than 0.
```solution
number = 10

while number > 0:
    print(number)
    number -= 2
```
`while number >= 2:` works as well.

```tests
# It prints 10, 8, 6, 4 and 2
assert _output.split() == ["10", "8", "6", "4", "2"], f"I got: {_output.split()}"
# It uses a loop
assert "while" in _source, "Use a `while` loop, so that it would also work from 1000."
```
```wrong
number = 10
while number > 2:
    print(number)
    number -= 2
```
:::

::: exercise folding "Fold a sheet of paper"
A sheet of paper is 0.1 mm thick. Every time you fold it, it gets twice as thick. Count how many times you have to fold it until it's at least as high as a tower of 300,000 mm. Put the answer in `folds`.

```starter
thickness = 0.1
folds = 0

print(folds, "folds")
```
hint: The loop goes on while the paper is lower than the tower.
hint: In every round, multiply `thickness` by 2 and add 1 to `folds`.
```solution
thickness = 0.1
folds = 0

while thickness < 300_000:
    thickness *= 2
    folds += 1

print(folds, "folds")
```
It takes surprisingly few. Doubling grows slowly at first and then very fast.

```tests
# `folds` is right
assert folds == 22, f"`folds` is {folds}."
# It works for thicker paper
_f = _with("thickness = 0.1", "thickness = 100")["folds"]
assert _f == 12, f"With a sheet of 100 mm it should take 12 folds, and I got {_f}."
```
```wrong
thickness = 0.1
folds = 22
```
:::

::: exercise pin "Three tries"
Ask for a PIN with `input("PIN: ")`. The right one is `4711`. Stop when it's right, or after three wrong tries. Then print `Welcome` or `Card blocked`.

```starter
tries = 0
pin = ""

print("Welcome")
```
```input
1234
4711
```
hint: The loop needs two reasons to go on: the PIN is wrong **and** there are tries left.
hint: `while pin != "4711" and tries < 3:`
hint: After the loop, ask if the PIN is right. Don't look at `tries`, because the third try can be the right one.
```solution
tries = 0
pin = ""

while pin != "4711" and tries < 3:
    pin = input("PIN: ")
    tries += 1

if pin == "4711":
    print("Welcome")
else:
    print("Card blocked")
```
A PIN is text and not a number: `0042` has to keep its zeros.

```tests
# Right at the second try
assert _output.count("PIN:") == 2 and "Welcome" in _output, f"With 1234 and then 4711 I got: {_output}"
# Three wrong tries block the card
_o = _rerun("1\n2\n3\n4711")
assert _o.count("PIN:") == 3 and "Card blocked" in _o and "Welcome" not in _o, f"With three wrong PINs I got: {_o}"
# The third try can still be right
_o = _rerun("1\n2\n4711")
assert "Welcome" in _o and "blocked" not in _o, f"When the third PIN is right I got: {_o}"
```
```wrong
tries = 0
pin = ""
while pin != "4711" and tries < 3:
    pin = input("PIN: ")
    tries += 1
if tries == 3:
    print("Card blocked")
else:
    print("Welcome")
```
:::

::: exercise digits "Add up the digits"
Add up the digits of `number` and put the result in `total`. For 5082 that's 5 + 0 + 8 + 2 = 15. Do it with numbers, not with strings.

```starter
number = 5082
total = 0

print(total)
```
hint: `number % 10` is the last digit, and `number // 10` is the number without it.
hint: Repeat until there's nothing left, so while `number > 0`.
```solution
number = 5082
total = 0

while number > 0:
    total += number % 10
    number = number // 10

print(total)
```
After the loop, `number` is 0. If you still need it, work with a second variable.

```tests
# The digits of 5082 add up to 15
assert total == 15, f"`total` is {total}."
# It works for a longer number
_t = _with("number = 5082", "number = 9100406")["total"]
assert _t == 20, f"For 9100406 I got {_t} instead of 20."
```
```wrong
number = 5082
total = number % 10 + number // 1000 + 8
```
:::

## Quiz

```quiz
? What does this print?
| n = 5
| while n < 3:
|     print(n)
|     n += 1
| print("end")
- `5` :: The condition is checked before the first round, and 5 isn't less than 3.
+ `end` :: The block doesn't run at all, and the program goes on after the loop.
- Nothing :: The last line is outside the loop, so it always runs.

? What does this print?
| n = 0
| while n < 3:
|     n += 1
| print(n)
- `2` :: With 2, the condition is still true, so there's one more round.
+ `3` :: The loop ends as soon as `n < 3` is false, and that's at 3.
- `4` :: When `n` is 3, the condition is false and there are no more rounds.

? When does Python check the condition of a `while` loop?
+ Before every round :: If it turns false in the middle of a round, the rest of the block still runs.
- After every line of the block :: The block runs to its end first.
- Only once, at the start :: Then the loop could never stop.

? Your program prints the same line over and over. What's the first thing to look for?
- A missing colon :: That gives a syntax error, and nothing runs at all.
+ A line in the loop that changes what the condition looks at :: If nothing changes, the condition stays true.
- A `print` that is there twice :: That gives each line twice, not without end.
```
