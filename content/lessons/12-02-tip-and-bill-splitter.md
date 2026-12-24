---
id: 12.2
title: Tip and bill splitter
summary: Four friends, one bill, and nobody pays a cent too much.
before: numbers (module 1), conditions and functions (module 2)
related: 1.5, 1.9, 2.7, 7.4, 11.1, 12.6
source: GE118 | Python Programming Exercises, Gently Explained | Al Sweigart | the exercises on making change and on commas in numbers | https://inventwithpython.com/PythonProgrammingExercisesGentlyExplained.pdf
---

## What you'll make

```still "This is how it goes"
The bill: 86.40
Tip in percent: 10
How many people? 5

Bill        86.40
Tip          8.64
Together    95.04

4 people pay 19.01
1 person pays 19.00
```

It sounds like one line of code: divide by five. But 95.04 divided by 5 is 19.008. If everyone pays 19.01, that's one cent too much, and with 19.00 it's four cents short. A program that works with money has to be exactly right. That's what this project is about.

## Step by step

### Step 1: work in cents

A computer can't hold most decimal numbers exactly ([[1.5|lesson 1.5]]). Whole numbers it can. So turn the amount into cents right away, and only turn it back when you show it.

For this, you need a string method that you haven't seen yet: `"86.40".partition(".")` cuts a text at the first dot, and gives three parts: `"86"`, `"."` and `"40"`.

::: exercise split-cents "From text to cents, and back"
Write two functions. `to_cents(text)` turns a text such as `"86.40"`, `"86"` or `"86,4"` into cents: 8640, 8600 and 8640. `show(cents)` does the opposite: `show(8640)` is `"86.40"`, and `show(5)` is `"0.05"`. Do it without `float`.

```starter
def to_cents(text):
    return 0

def show(cents):
    return ""

print(to_cents("86.40"), show(8640))
```
hint: `euros, dot, rest = text.replace(",", ".").partition(".")` cuts the text at the dot. If there's no dot, `rest` is empty.
hint: `(rest + "00")[:2]` makes `"4"` into `"40"`, and nothing into `"00"`.
hint: For `show`: `cents // 100` and `cents % 100`. With `:02` you always get two digits.
```solution
def to_cents(text):
    euros, dot, rest = text.strip().replace(",", ".").partition(".")
    return int(euros or 0) * 100 + int((rest + "00")[:2])

def show(cents):
    return f"{cents // 100}.{cents % 100:02}"

print(to_cents("86.40"), show(8640))
```

```tests
# From text to cents
assert to_cents("86.40") == 8640, f"For '86.40' I got {to_cents('86.40')!r}."
assert to_cents("86") == 8600 and to_cents("86.4") == 8640 and to_cents("86,4") == 8640, f"For '86', '86.4' and '86,4' I got {to_cents('86')}, {to_cents('86.4')} and {to_cents('86,4')}."
# Amounts that go wrong with float
assert to_cents("0.29") == 29 and to_cents("1.15") == 115 and to_cents("4.35") == 435, f"For '0.29', '1.15' and '4.35' I got {to_cents('0.29')}, {to_cents('1.15')} and {to_cents('4.35')}. Don't use float."
# Small amounts
assert to_cents("0.05") == 5 and to_cents(" 7 ") == 700
# Back again
assert show(8640) == "86.40" and show(5) == "0.05" and show(700) == "7.00", f"For 8640, 5 and 700 I got {show(8640)!r}, {show(5)!r} and {show(700)!r}."
# There and back
assert all(to_cents(show(c)) == c for c in range(0, 2500, 7))
```
```wrong
def to_cents(text):
    return int(float(text.replace(",", ".")) * 100)

def show(cents):
    return f"{cents / 100:.2f}"
```
:::

### Step 2: the tip

::: exercise split-tip "Work out the tip"
Write `tip(cents, percent)`, which returns the tip in whole cents. Half a cent or more is rounded up. Both are whole numbers.

```starter
def tip(cents, percent):
    return cents * percent / 100

print(tip(8640, 10))
```
hint: `cents * percent` is the tip in hundredths of a cent. With `// 100` you get whole cents, rounded down.
hint: To round, add half of what you divide by first: `(... + 50) // 100`.
```solution
def tip(cents, percent):
    return (cents * percent + 50) // 100

print(tip(8640, 10))
```

```tests
# Exactly right
assert tip(8640, 10) == 864 and isinstance(tip(8640, 10), int), f"10% of 8640 is 864, a whole number. I got {tip(8640, 10)!r}."
assert tip(8640, 0) == 0
# Rounded down and up
assert tip(1003, 10) == 100 and tip(1007, 10) == 101, f"10% of 1003 and 1007 should be 100 and 101. I got {tip(1003, 10)!r} and {tip(1007, 10)!r}."
# Exactly half
assert tip(50, 5) == 3 and tip(1005, 10) == 101, f"2.5 cents becomes 3, and 100.5 becomes 101. I got {tip(50, 5)!r} and {tip(1005, 10)!r}. Note that round(2.5) is 2 in Python."
```
```wrong
def tip(cents, percent):
    return round(cents * percent / 100)
```
:::

### Step 3: share it fairly

9504 cents for 5 people: everyone pays 1900, and then 4 cents are left. Four people pay one cent more. Then it's exactly right.

::: exercise split-fair "Who pays how much?"
Write `split(cents, people)`. It returns three numbers: the low amount, how many people pay **one cent more** than that, and how many pay the low amount. For 9504 and 5, that's `1900, 4, 1`.

```starter
def split(cents, people):
    return cents // people, 0, people

low, more, rest = split(9504, 5)
print(low, more, rest)
```
hint: `//` is how often it fits, and `%` what's left over.
```solution
def split(cents, people):
    low = cents // people
    more = cents % people
    return low, more, people - more

low, more, rest = split(9504, 5)
print(low, more, rest)
```

```tests
# With something left over
assert split(9504, 5) == (1900, 4, 1), f"I got {split(9504, 5)}."
# Exactly divisible, and alone
assert split(9000, 3) == (3000, 0, 3) and split(9504, 1) == (9504, 0, 1)
# Fewer cents than people
assert split(3, 5) == (0, 3, 2), f"3 cents for 5 people: 3 pay one cent, and 2 nothing. I got {split(3, 5)}."
# It's always exactly right
for _c in range(0, 500, 13):
    for _p in range(1, 9):
        _low, _more, _rest = split(_c, _p)
        assert _low * _rest + (_low + 1) * _more == _c and _more + _rest == _p, f"With {_c} cents for {_p} people, it doesn't add up: {split(_c, _p)}."
```
```wrong
def split(cents, people):
    low = round(cents / people)
    more = cents - low * people
    return low, more, people - more
```
:::

## The whole program

```python "Split the bill"
def to_cents(text):
    """"86.40", "86" or "86,4" in whole cents."""
    euros, dot, rest = text.strip().replace(",", ".").partition(".")
    return int(euros or 0) * 100 + int((rest + "00")[:2])


def show(cents):
    return f"{cents // 100}.{cents % 100:02}"


def tip(cents, percent):
    """The tip in whole cents. Half a cent goes up."""
    return (cents * percent + 50) // 100


def split(cents, people):
    """The low amount, how many pay one cent more, and how many pay the low amount."""
    low, more = cents // people, cents % people
    return low, more, people - more


def ask_amount(question):
    while True:
        text = input(question).strip()
        if text.replace(",", "", 1).replace(".", "", 1).isdecimal():
            return to_cents(text)
        print("Type an amount, such as 12.50.")


def ask_number(question, low):
    while True:
        text = input(question).strip().removesuffix("%")
        if text.isdecimal() and int(text) >= low:
            return int(text)
        print(f"Type a whole number, {low} or more.")


def people_pay(count, cents):
    if count == 1:
        print(f"1 person pays {show(cents)}")
    elif count > 1:
        print(f"{count} people pay {show(cents)}")


bill = ask_amount("The bill: ")
extra = tip(bill, ask_number("Tip in percent: ", 0))
people = ask_number("How many people? ", 1)

print()
print(f"Bill     {show(bill):>8}")
print(f"Tip      {show(extra):>8}")
print(f"Together {show(bill + extra):>8}")
print()
low, more, rest = split(bill + extra, people)
people_pay(more, low + 1)
people_pay(rest, low)
```
```output
The bill: 86.40
Tip in percent: 10%
How many people? five
Type a whole number, 1 or more.
How many people? 5

Bill        86.40
Tip          8.64
Together    95.04

4 people pay 19.01
1 person pays 19.00
```
```input
86.40
10%
five
5
```

## Go further

- Let people type their own names, and draw lots for who pays the extra cents.
- Someone only had a glass of water. Let each person type what they had, and only split the tip.
- Round up to whole euros, and put the difference in the tip.
- Give it a window with [[11.1|Tkinter]]. The functions from the three steps don't have to change.
- Python has a type for exact decimal numbers. Read about `Decimal` in [[7.4|lesson 7.4]], and see if you like it better than cents.
