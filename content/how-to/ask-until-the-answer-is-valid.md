---
title: How do I keep asking until the answer is valid?
summary: Use `while True:` and leave the loop with `break` as soon as the answer is good.
related: 2.4, 1.10, 4.1, how-to/turn-text-into-a-number
source: GE011 | Automate the Boring Stuff with Python, 3rd edition | Al Sweigart | chapter 3, Loops | https://automatetheboringstuff.com/3e/chapter3.html
source: GE093 | Python documentation | Python Software Foundation | tutorial, section 8.3, Handling exceptions | https://docs.python.org/3/tutorial/errors.html#handling-exceptions
---

## Short answer

```python "One of a few answers"
while True:
    size = input("Size (S, M or L): ").strip().upper()
    if size in ("S", "M", "L"):
        break
    print("Please type S, M or L.")

print("You chose", size)
```
```output
Size (S, M or L): XL
Please type S, M or L.
Size (S, M or L): m
You chose M
```
```input
XL
m
```

## A whole number

`int` stops the program if the text isn't a number. `try` and `except` catch that:

```python "A number between two limits"
while True:
    try:
        age = int(input("Age: "))
    except ValueError:
        print("That isn't a whole number.")
        continue
    if 0 <= age <= 120:
        break
    print("That can't be right.")

print("Next year you'll be", age + 1)
```
```output
Age: twelve
That isn't a whole number.
Age: 300
That can't be right.
Age: 12
Next year you'll be 13
```
```input
twelve
300
12
```

## As a function

If you need it more than once, put it in a function. `return` leaves the loop, so there's no `break`:

```python "Use it again and again"
def ask_number(question, low, high):
    """Ask until the answer is a whole number from low to high."""
    while True:
        text = input(question)
        if text.strip().isdecimal() and low <= int(text) <= high:
            return int(text)
        print(f"Please type a number from {low} to {high}.")

rooms = ask_number("Rooms: ", 1, 20)
beds = ask_number("Beds: ", 1, 4)
print(rooms * beds, "people")
```
```output
Rooms: 0
Please type a number from 1 to 20.
Rooms: 3
Beds: 2
6 people
```
```input
0
3
2
```

`isdecimal` refuses minus signs and decimals. If you need those, use the version with `try`.
