---
id: 1.5
title: Numbers and arithmetic
summary: Do sums with whole and decimal numbers, find remainders, round results, and see why 0.1 + 0.2 isn't quite 0.3.
before: variables (lesson 1.4)
related: 1.4, 1.9, 1.10, how-to/round-a-number, syntax/values-and-operators
source: GE142 | Think Python, 3rd edition | Allen B. Downey | chapter 1, Programming as a way of thinking | https://allendowney.github.io/ThinkPython/chap01.html
source: GE054 | Introduction to Python Programming | OpenStax | section 1.5, Number basics | https://openstax.org/books/introduction-python-programming/pages/1-5-number-basics
source: GE054 | Introduction to Python Programming | OpenStax | section 2.4, Floating-point errors | https://openstax.org/books/introduction-python-programming/pages/2-4-floating-point-errors
source: GE054 | Introduction to Python Programming | OpenStax | section 2.5, Dividing integers | https://openstax.org/books/introduction-python-programming/pages/2-5-dividing-integers
source: GE130 | The Coder's Apprentice | Pieter Spronck | chapter 3, Expressions | http://www.spronck.net/pythonbook/
source: GE093 | Python documentation | Python Software Foundation | Floating-point arithmetic: issues and limitations | https://docs.python.org/3/tutorial/floatingpoint.html
source: GE093 | Python documentation | Python Software Foundation | the round function | https://docs.python.org/3/library/functions.html#round
---

## What it is and when to use it

Python has two everyday kinds of number:

- An **`int`** (short for integer) is a whole number, such as `7`, `0` or `-250`. Use it for things you count. It can be as large as you like and is always exact.
- A **`float`** is a number with a decimal point, such as `2.5` or `3.0`. Use it for things you measure. It's very precise, but not always exact.

The kind of value is called its **type**. `type(7)` tells you what type something has.

You'll use arithmetic for obvious things such as prices and distances, and for less obvious ones: splitting things into groups, finding out what's left over, or turning minutes into hours.

## The syntax

### The seven operators

```values "Arithmetic operators"
7 + 2 :: 9 :: adds
7 - 2 :: 5 :: subtracts
7 * 2 :: 14 :: multiplies
7 / 2 :: 3.5 :: divides, and always gives a float
7 // 2 :: 3 :: divides and rounds down to a whole number
7 % 2 :: 1 :: gives what's left over after `//`
7 ** 2 :: 49 :: raises to a power: 7 times 7
```

`//` and `%` belong together. If you hand out 7 apples to 2 people, each gets `7 // 2`, which is 3, and `7 % 2` is left, which is 1.

If one of the two numbers is a float, the answer is a float: `7 + 2.0` gives `9.0`.

### Which part comes first

```syntax
total = 5 + 3 * 2 ** 2
---
2 ** 2 :: Powers come first: 4.
3 * :: Then `*`, `/`, `//` and `%`, from left to right: 3 times 4 is 12.
5 + :: Then `+` and `-`, from left to right: 5 plus 12 is 17.
```

Brackets come before everything else: `(5 + 3) * 2` is 16. If you have to think about the order, add brackets. They cost nothing, and the next reader won't have to think.

### Change a number in place

```syntax
total += 5
---
total :: A variable that already has a value.
+= :: Adds the number on the right and keeps the result. It's short for `total = total + 5`.
5 :: The number to add.
```

It works for the others as well: `-=`, `*=`, `/=`, `//=`, `%=` and `**=`.

### Useful functions

```values "Functions for numbers"
round(3.14159, 2) :: 3.14 :: rounds to 2 decimal places
round(3.7) :: 4 :: rounds to a whole number
abs(-8) :: 8 :: drops the minus sign
min(4, 9, 2) :: 2 :: the smallest
max(4, 9, 2) :: 9 :: the largest
divmod(7, 2) :: (3, 1) :: `//` and `%` in one go
type(3.5) :: <class 'float'> :: the type of a value
```

You can write a large number with underscores to make it readable: `1_250_000` is the same as `1250000`.

## Examples

### What's left over?

```python "Put 50 photos in an album"
photos = 50
per_page = 8

full_pages = photos // per_page
left_over = photos % per_page

print("Full pages:", full_pages)
print("Photos on the last page:", left_over)
print("With an ordinary division:", photos / per_page)
```
```output
Full pages: 6
Photos on the last page: 2
With an ordinary division: 6.25
```

`6.25` pages isn't much use when you're filling an album. `//` and `%` give you two whole numbers you can act on.

### Minutes to hours

```python "How long is a film of 135 minutes?"
minutes = 135

hours = minutes // 60
rest = minutes % 60

print(minutes, "minutes is", hours, "hours and", rest, "minutes")
```
```output
135 minutes is 2 hours and 15 minutes
```

It's the same idea: how many times does 60 fit, and what's left? You'll use this for days and weeks, for boxes and pages, and for coins.

### Add up as you go

```python "A bill that grows"
bill = 0
bill += 12.5   # soup
bill += 18     # pizza
bill += 4.25   # coffee

print("Together:", bill)
print("Shared by three:", bill / 3)
print("Rounded:", round(bill / 3, 2))
```
```output
Together: 34.75
Shared by three: 11.583333333333334
Rounded: 11.58
```

`round(..., 2)` keeps two decimals. Round at the very end, when you show the result. If you round halfway, small errors add up.

### Growth with a power

```python "Savings with 3 percent interest"
start = 1000
years = 10

end = start * 1.03 ** years

print("After", years, "years:", round(end, 2))
print("Earned:", round(end - start, 2))
```
```output
After 10 years: 1343.92
Earned: 343.92
```

Each year the amount is multiplied by 1.03. Ten years means multiplying ten times, which is `1.03 ** 10`. The power comes before the `*`, so no brackets are needed.

### A realistic one: the cost of a road trip

```python "What does each person pay for the fuel?"
distance = 420       # kilometres
use = 6.5            # litres per 100 kilometres
price = 1.79         # per litre
people = 3

litres = distance / 100 * use
cost = litres * price
share = cost / people

print("Fuel:", round(litres, 1), "litres")
print("Cost:", round(cost, 2))
print("Each person pays:", round(share, 2))
```
```output
Fuel: 27.3 litres
Cost: 48.87
Each person pays: 16.29
```

> **Try this:** what does each person pay if you also drive back, and a fourth person joins?

## Why 0.1 + 0.2 isn't quite 0.3

```python "A surprise"
print(0.1 + 0.2)
print(1.1 * 3)
```
```output
0.30000000000000004
3.3000000000000003
```

This isn't a bug in Python. Almost every programming language does the same.

You can't write one third exactly with decimals: 0.333 comes close, and more threes come closer, but you never get there. Computers store floats in binary, with only ones and zeros, and there **one tenth** has the same problem. So Python stores the nearest number it can. The difference is tiny, about one part in ten million billion, but sometimes it shows.

What to do about it:

- **When you show a result**, round it: `round(0.1 + 0.2, 2)` gives `0.3`.
- **When you compare floats**, allow for a small difference. Lesson [[1.11|1.11]] shows how.
- **For money that has to be exact**, count in cents with whole numbers, or use Python's `decimal` module, which works in tenths and hundredths as people do.

## Common mistakes

### Using a comma in a number

```python wrong "This is two numbers"
price = 1,250
print(price)
```
```output
(1, 250)
```

In Python a comma separates things, so `price` now holds a pair: 1 and 250. There's no error message, which makes it hard to spot. Use an underscore, or nothing:

```python fixed "This is one number"
price = 1_250
print(price)
```
```output
1250
```

For a decimal you always need a point, as in `12.5`, even if people in your country write a comma.

### Using ^ for a power

```python wrong "5 squared isn't 7"
side = 5
print("Area:", side ^ 2)
```
```output
Area: 7
```

In Python `^` does something quite different, with the binary digits of a number. A power is `**`:

```python fixed "Two stars for a power"
side = 5
print("Area:", side ** 2)
```
```output
Area: 25
```

### Getting 3.0 where you want 3

```python wrong "Nobody needs 3.0 boxes"
boxes = 36 / 12
print("Boxes:", boxes)
```
```output
Boxes: 3.0
```

`/` always gives a float, even when the division comes out even. For a whole number, use `//`:

```python fixed "Whole boxes"
boxes = 36 // 12
print("Boxes:", boxes)
```
```output
Boxes: 3
```

### Forgetting the brackets

```python wrong "The average is too high"
print("Average:", 7 + 8 + 9 / 3)
```
```output
Average: 18.0
```

Only the 9 is divided by 3. Put the sum in brackets:

```python fixed "Add up first"
print("Average:", (7 + 8 + 9) / 3)
```
```output
Average: 8.0
```

### Expecting round to always round a half up

```python wrong "A half goes to the nearest even number"
print(round(1.5), round(2.5), round(3.5))
```
```output
2 2 4
```

Many of us learned at school that a half goes up. Python goes to the nearest **even** number instead, so that a long list of rounded numbers doesn't slowly drift upwards. If you want whole numbers with halves going up, and the number isn't negative, this does it:

```python fixed "Halves go up"
print(int(1.5 + 0.5), int(2.5 + 0.5), int(3.5 + 0.5))
```
```output
2 3 4
```

`int` cuts off everything after the decimal point.

## Exercises

::: exercise boxes "Fill the boxes"
A bakery packs rolls in boxes of 12. Work out `full_boxes` and `left_over` for 100 rolls. It must also work when you change the number of rolls.

```starter
rolls = 100

full_boxes = 0
left_over = 0

print("Full boxes:", full_boxes)
print("Left over:", left_over)
```
hint: One operator tells you how many times 12 fits. Another tells you what remains.
hint: Look at the photo album in the first example.
```solution
rolls = 100

full_boxes = rolls // 12
left_over = rolls % 12

print("Full boxes:", full_boxes)
print("Left over:", left_over)
```
You can check it: 8 boxes of 12 is 96, and 4 more makes 100.

```tests
# 100 rolls fill 8 boxes
assert full_boxes == 8, f"`full_boxes` is {full_boxes}."
# 4 rolls are left over
assert left_over == 4, f"`left_over` is {left_over}."
# It works for 50 rolls too
_other = _with("rolls = 100", "rolls = 50")
assert (_other["full_boxes"], _other["left_over"]) == (4, 2), f"With 50 rolls I got {_other['full_boxes']} boxes and {_other['left_over']} left over. It should be 4 and 2."
```
```wrong
rolls = 100

full_boxes = 8
left_over = 4
```
```wrong
rolls = 100

full_boxes = rolls / 12
left_over = rolls % 12
```
:::

::: exercise split-year "Split a year"
Split `year` into its first two and last two digits, using arithmetic. For 1987, `first` should be 19 and `last` should be 87.

```starter
year = 1987

first = 0
last = 0

print(first, last)
```
hint: How many times does 100 fit in 1987?
hint: What's left after taking those hundreds away?
```solution
year = 1987

first = year // 100
last = year % 100

print(first, last)
```
With 10 in place of 100, you'd split off only the last digit.

```tests
# `first` is 19
assert first == 19, f"`first` is {first}."
# `last` is 87
assert last == 87, f"`last` is {last}."
# It works for the year 2045
_other = _with("year = 1987", "year = 2045")
assert (_other["first"], _other["last"]) == (20, 45), f"For 2045 I got {_other['first']} and {_other['last']}."
```
```wrong
year = 1987

first = 19
last = 87
```
:::

::: exercise discount "A price with a discount"
A coat costs 84.50, and today there's 30 percent off. Work out the new price, rounded to two decimals, and call it `sale_price`.

```starter
price = 84.50
discount = 30   # percent

sale_price = price

print("You pay:", sale_price)
```
hint: 30 percent of the price is `price * 30 / 100`.
hint: Take the discount off the price, then put the whole sum inside `round( , 2)`.
```solution
price = 84.50
discount = 30   # percent

sale_price = round(price - price * discount / 100, 2)

print("You pay:", sale_price)
```
Another way to say it is `price * (100 - discount) / 100`: you pay 70 percent.

```tests
# The new price is 59.15
assert sale_price == 59.15, f"`sale_price` is {sale_price}."
# It works for another discount
_other = _with("discount = 30", "discount = 15")["sale_price"]
assert abs(_other - 71.825) < 0.0051 and round(_other, 2) == _other, f"With 15 percent off I got {_other}."
```
```wrong
price = 84.50
discount = 30   # percent
sale_price = round(price - discount, 2)
```
```wrong
price = 84.50
discount = 30   # percent
sale_price = 59.15
```
:::

::: exercise average "Repair the average"
Mia scored 6, 9 and 7.5. The program should print the average, but the answer is too high. Fix the calculation.

```starter
maths = 6
history = 9
music = 7.5

average = maths + history + music / 3

print("Average:", average)
```
hint: Which operator does Python do first here?
hint: Put brackets round the three scores.
```solution
maths = 6
history = 9
music = 7.5

average = (maths + history + music) / 3

print("Average:", average)
```
A quick check catches this kind of mistake: an average can't be higher than the highest score.

```tests
# The average is 7.5
assert average == 7.5, f"`average` is {average}."
# It uses the three scores
_other = _with("maths = 6", "maths = 9")["average"]
assert _other == 8.5, f"With 9 for maths I got {_other}, and it should be 8.5."
```
```wrong
maths = 6
history = 9
music = 7.5
average = 7.5
```
:::

## Quiz

```quiz
? What does this print?
| print(17 // 5, 17 % 5)
+ `3 2` :: 5 fits three times into 17, and 2 is left over.
- `3.4 2` :: `//` gives a whole number. `17 / 5` would give 3.4.
- `2 3` :: It's the other way round: `//` counts, `%` gives the rest.

? What does this print?
| print(10 / 5)
- `2` :: `/` always gives a float.
+ `2.0` :: Even when a division comes out even, `/` gives a float.
- `0` :: That's `10 % 5`, the remainder.

? What does this print?
| print(2 + 3 * 4)
- `20` :: That's `(2 + 3) * 4`. Without brackets, `*` comes first.
+ `14` :: First 3 times 4, then 2 more.
- `24` :: Python multiplies first and adds after that. Nothing here gives 24.

? Which one tells you how many minutes are left when you take the whole hours out of 200 minutes?
- `200 / 60` :: This gives 3.33…, which is hours with a fraction.
- `200 // 60` :: This gives 3, the number of whole hours.
+ `200 % 60` :: This gives 20, what's left after 3 whole hours.

? Why does `0.1 + 0.2` give `0.30000000000000004`?
- Python can't add decimals properly :: The addition is fine. The trouble is in how the numbers are stored.
+ 0.1 and 0.2 can't be stored exactly in binary :: Python uses the nearest number it can store, and the tiny difference shows up in the sum.
- The answer has to be rounded up :: Nothing is rounded up. Use `round` if you want fewer digits.
```
