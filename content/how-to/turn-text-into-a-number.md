---
title: How do I turn text into a number?
summary: Use `int()` for whole numbers and `float()` for decimals, and clean the text first if you need to.
related: 1.10, 1.8, 4.1
source: GE093 | Python documentation | Python Software Foundation | the functions int and float | https://docs.python.org/3/library/functions.html#int
source: GE093 | Python documentation | Python Software Foundation | Handling exceptions | https://docs.python.org/3/tutorial/errors.html#handling-exceptions
---

## Short answer

```python "Whole numbers and decimals"
print(int("42") + 1)
print(float("3.75") * 2)
```
```output
43
7.5
```

Spaces at the ends are ignored. Anything else that isn't part of the number gives a `ValueError`.

## Clean the text first

```values "Common cases"
float("2,5".replace(",", ".")) :: 2.5 :: a decimal comma
int("1,250".replace(",", "")) :: 1250 :: a comma between thousands
float("12 kg".removesuffix("kg")) :: 12.0 :: a unit at the end
float("€ 9.95".strip("€ ")) :: 9.95 :: a currency sign
int(float("7.0")) :: 7 :: a whole number written with decimals
```

Be careful with `1,250`: in some countries it means one and a quarter. You have to know where the text comes from.

## When it may not be a number

If you can't be sure, try it and deal with the error. This function gives back `None` when the text isn't a number:

```python "Try, and don't crash"
def to_number(text):
    try:
        return float(text)
    except ValueError:
        return None

print(to_number("19.99"))
print(to_number("nineteen"))
```
```output
19.99
None
```

[[4.1|Handling exceptions]] is a lesson in module 4.

## A list of numbers in one line of text

```python "Split first, then convert each piece"
line = "12, 7, 30"
numbers = [int(piece) for piece in line.split(",")]

print(numbers)
print(sum(numbers))
```
```output
[12, 7, 30]
49
```

## The other way: a number into text

Use `str(42)`, or an f-string if it's part of a sentence: `f"Room {42}"`.
