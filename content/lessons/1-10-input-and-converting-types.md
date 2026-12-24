---
id: 1.10
title: Input and converting types
summary: Ask the user for a value, and turn text into numbers and numbers into text.
before: strings, numbers and f-strings (lessons 1.5 to 1.9)
related: 1.5, 1.8, 1.9, 4.1, how-to/turn-text-into-a-number
source: GE011 | Automate the Boring Stuff with Python, 3rd edition | Al Sweigart | chapter 1, Python Basics | https://automatetheboringstuff.com/3e/chapter1.html
source: GE054 | Introduction to Python Programming | OpenStax | section 1.2, Input/output | https://openstax.org/books/introduction-python-programming/pages/1-2-input-output
source: GE054 | Introduction to Python Programming | OpenStax | section 2.2, Type conversion | https://openstax.org/books/introduction-python-programming/pages/2-2-type-conversion
source: GE054 | Introduction to Python Programming | OpenStax | section 2.3, Mixed data types | https://openstax.org/books/introduction-python-programming/pages/2-3-mixed-data-types
source: GE130 | The Coder's Apprentice | Pieter Spronck | chapter 4, Variables | http://www.spronck.net/pythonbook/
source: GE093 | Python documentation | Python Software Foundation | the functions input, int, float and str | https://docs.python.org/3/library/functions.html
---

## What it is and when to use it

So far you've changed a program by editing its code. With **`input`**, a program can ask a question while it's running, and use the answer. The person who uses it doesn't have to know any Python.

There's one thing you need to know about `input`: **the answer is always text**. If someone types 25, you get the string `"25"`, not the number 25. Before you can do sums with it, you have to convert it. That's why these two subjects belong together.

You'll also convert values that come from files and web pages. They arrive as text as well.

## The syntax

### Ask a question

```syntax
town = input("Where do you live? ")
---
town :: A name for the answer.
input :: Shows the question and waits until the user presses Enter.
"Where do you live? " :: The question, also called the **prompt**. End it with a space, or the answer sticks to it.
```

### Ask for a number

```syntax
age = int(input("Your age: "))
---
input("Your age: ") :: Runs first, and gives the answer as text.
int( :: Turns that text into a whole number. Use `float` if there can be decimals.
)) :: Two brackets: one closes `input`, the other closes `int`.
```

### Convert a value

```values "Conversions"
int("42") :: 42 :: text to a whole number
int(" 42 ") :: 42 :: spaces at the ends are fine
float("2.5") :: 2.5 :: text to a decimal number
float("3") :: 3.0 :: a float always has a point
int(3.9) :: 3 :: cuts off the decimals, without rounding
int(-3.9) :: -3 :: here too
str(42) :: '42' :: a number to text
int("2.5") :: ValueError :: not a whole number
int("ten") :: ValueError :: not written in digits
float("2,5") :: ValueError :: the decimal sign is a point
```

If you want to round and not to cut, use `round(3.9)`.

### Which type do I have?

`type` tells you. `type("42")` gives `<class 'str'>` and `type(42)` gives `<class 'int'>`. On the screen, both look like `42`, so this is the first thing to check when a sum goes wrong.

## Input on this site

On your own computer, the program stops at `input` and waits for you to type. A web page can't do that, so here you type the answers **before** you press Run. When a program uses `input`, a box called Input appears under the code. Write one answer per line, in the order in which the program asks.

## Examples

### Use the answer

```python "A luggage label"
name = input("Name: ")
flight = input("Flight: ")

print()
print(f"{name.upper()} / {flight}")
```
```output
Name: Mina Okafor
Flight: KL 1023

MINA OKAFOR / KL 1023
```
```input
Mina Okafor
KL 1023
```

The output shows the questions with the answers after them, just as you'd see it in a terminal. Change the answers in the Input box and run it again.

### See the difference between text and a number

```python "The same answer, twice"
answer = input("How many plates? ")
print(answer * 2)

plates = int(answer)
print(plates * 2)
```
```output
How many plates? 6
66
12
```
```input
6
```

`answer` is text, so `* 2` repeats it. `plates` is a number, so `* 2` doubles it.

### A decimal number

```python "Kilometres to miles"
km = float(input("Kilometres: "))
miles = km * 0.621371

print(f"{km} km is {miles:.1f} miles")
```
```output
Kilometres: 42.2
42.2 km is 26.2 miles
```
```input
42.2
```

`float` accepts whole numbers as well, so it's the safe choice for anything you measure.

### Turn a number into text

```python "How many digits does it have?"
number = 2 ** 64
text = str(number)

print(number)
print("Number of digits:", len(text))
print("The first three:", text[:3])
```
```output
18446744073709551616
Number of digits: 20
The first three: 184
```

A number has no length and no positions, but its text does. An f-string does the same conversion for you, so you'll need `str` less often than you might think.

### A realistic one: a recipe for more people

```python "Pancakes for any number of guests"
# The recipe is for 4 people.
flour = 250   # grams
milk = 500    # millilitres
eggs = 2

guests = int(input("How many people? "))
factor = guests / 4

print()
print(f"Pancakes for {guests}")
print(f"{flour * factor:>6.0f} g flour")
print(f"{milk * factor:>6.0f} ml milk")
print(f"{eggs * factor:>6.1f} eggs")
```
```output
How many people? 10

Pancakes for 10
   625 g flour
  1250 ml milk
   5.0 eggs
```
```input
10
```

> **Try this:** ask for the number of eggs in the fridge as well. How many are left, or how many do you need to buy?

## Common mistakes

### Forgetting to convert

```python wrong "Two tickets plus three tickets is not 23"
adults = input("Adults: ")
children = input("Children: ")
print("Tickets:", adults + children)
```
```output
Adults: 2
Children: 3
Tickets: 23
```
```input
2
3
```

Both answers are text, so `+` joins them. Convert each answer as it comes in:

```python fixed "Numbers from the start"
adults = int(input("Adults: "))
children = int(input("Children: "))
print("Tickets:", adults + children)
```
```output
Adults: 2
Children: 3
Tickets: 5
```
```input
2
3
```

### Converting without keeping the result

```python wrong "The number is thrown away"
price = "15"
int(price)
print(price * 2)
```
```output
1515
```

`int` doesn't change `price`. It gives you a new value, and you have to give that a name:

```python fixed "Keep the number"
price = "15"
price = int(price)
print(price * 2)
```
```output
30
```

### Using int for a number with decimals

```python wrong "2.5 isn't a whole number"
hours = int(input("Hours: "))
print("Minutes:", hours * 60)
```
```output
Hours: 2.5
Traceback (most recent call last):
  File "main.py", line 1, in <module>
    hours = int(input("Hours: "))
ValueError: invalid literal for int() with base 10: '2.5'
```
```input
2.5
```

`int` can cut the decimals off a number, but it can't read them in text. Read the last line of the message: it shows between quotes what Python tried to convert. Use `float`:

```python fixed "float can read decimals"
hours = float(input("Hours: "))
print("Minutes:", hours * 60)
```
```output
Hours: 2.5
Minutes: 150.0
```
```input
2.5
```

### Extra text in the answer

```python wrong "Python can't read 12 kg"
weight = float("12 kg")
print(weight * 2)
```
```output
Traceback (most recent call last):
  File "main.py", line 1, in <module>
    weight = float("12 kg")
ValueError: could not convert string to float: '12 kg'
```

Only the number itself can be converted. Take the rest off first:

```python fixed "Remove what isn't part of the number"
weight = float("12 kg".removesuffix("kg"))
print(weight * 2)
```
```output
24.0
```

The space that's left does no harm. People can still type things you didn't expect. In [[4.1|module 4]] you'll learn how to catch that and ask again.

### Joining a number to text with +

```python wrong "Text plus a number"
seats = 12
print("There are " + seats + " seats")
```
```output
Traceback (most recent call last):
  File "main.py", line 2, in <module>
    print("There are " + seats + " seats")
          ~~~~~~~~~~~~~^~~~~~~
TypeError: can only concatenate str (not "int") to str
```

Either convert it with `str(seats)`, or do it the easy way:

```python fixed "An f-string converts by itself"
seats = 12
print(f"There are {seats} seats")
```
```output
There are 12 seats
```

## Exercises

These programs use `input`. The checker types the answers that are in the Input box when you open the page, and tries other answers too.

::: exercise add-up "Repair the sum"
You read 14 pages in the morning and 9 in the evening. The program says 149, but it should print `Pages today: 23`.

```starter
morning = input("Morning: ")
evening = input("Evening: ")

print("Pages today:", morning + evening)
```
```input
14
9
```
hint: What type does `input` give you?
hint: Put `int( )` around each `input( )`, and count the brackets.
```solution
morning = int(input("Morning: "))
evening = int(input("Evening: "))

print("Pages today:", morning + evening)
```
You could convert later, with `int(morning) + int(evening)`. Doing it straight away is safer, because after that the variables are numbers everywhere.

```tests
# 14 and 9 pages make 23
assert "Pages today: 23" in _output, f"The last line was `{_output.strip().splitlines()[-1]}`."
# It works for other numbers
_other = _rerun("30\n12").strip().splitlines()[-1]
assert _other == "Pages today: 42", f"For 30 and 12 the last line was `{_other}`."
```
```wrong
morning = input("Morning: ")
evening = input("Evening: ")

print("Pages today:", 23)
```
:::

::: exercise savings "Saving up"
Ask for two things, in this order: how much you save per week, which can have decimals, and the number of weeks. Then print the total with two decimals, as in `Total: 90.00`.

```starter
amount = input("Per week: ")
weeks = input("Weeks: ")

print("Total:")
```
```input
7.5
12
```
hint: The amount can have decimals, and the number of weeks can't. Which conversion does each one need?
hint: Print the result with an f-string and the format `.2f`.
```solution
amount = float(input("Per week: "))
weeks = int(input("Weeks: "))

print(f"Total: {amount * weeks:.2f}")
```
A calculation can go inside the braces. The format comes after it.

```tests
# 7.5 per week for 12 weeks is 90.00
assert _output.strip().endswith("Total: 90.00"), f"The last line was `{_output.strip().splitlines()[-1]}`."
# It works for whole amounts too
_other = _rerun("20\n3").strip().splitlines()[-1]
assert _other == "Total: 60.00", f"For 20 and 3 the last line was `{_other}`."
```
```wrong
amount = float(input("Per week: "))
weeks = int(input("Weeks: "))

print("Total:", amount * weeks)
```
```wrong
amount = int(input("Per week: "))
weeks = int(input("Weeks: "))

print(f"Total: {amount * weeks:.2f}")
```
:::

::: exercise digits "Count the digits"
How many digits does 3 to the power 100 have? Let Python find out, and call the answer `digits`.

```starter
number = 3 ** 100

digits = 0

print("Number of digits:", digits)
```
hint: `len` doesn't work on a number. On what does it work?
hint: Convert the number to text first: `str(number)`.
```solution
number = 3 ** 100

digits = len(str(number))

print("Number of digits:", digits)
```
Python works from the inside out: first `str`, then `len`.

```tests
# 3 to the power 100 has 48 digits
assert digits == 48, f"`digits` is {digits}."
# It works for another number
_other = _with("3 ** 100", "7 ** 5")["digits"]
assert _other == 5, f"7 to the power 5 is 16807, and for that I got {_other}."
```
```wrong
number = 3 ** 100
digits = 48
```
:::

::: exercise comma "A comma in a number"
In many countries people write a decimal comma, as in `21,5`. Make this program work for them. For `21,5` it should print `21.5 degrees is 70.7 Fahrenheit`.

```starter
answer = input("Temperature: ")

celsius = float(answer)

print(f"{celsius} degrees is {celsius * 9 / 5 + 32:.1f} Fahrenheit")
```
```input
21,5
```
hint: Read the message. Python can't convert `21,5`, but it can convert `21.5`.
hint: Which string method swaps one character for another?
```solution
answer = input("Temperature: ")

celsius = float(answer.replace(",", "."))

print(f"{celsius} degrees is {celsius * 9 / 5 + 32:.1f} Fahrenheit")
```
An answer with a point still works, because then there's no comma to replace.

```tests
# `21,5` works
assert "21.5 degrees is 70.7 Fahrenheit" in _output, f"The last line was `{_output.strip().splitlines()[-1]}`."
# A point still works
_other = _rerun("30.5").strip().splitlines()[-1]
assert _other.endswith("30.5 degrees is 86.9 Fahrenheit"), f"For `30.5` the last line was `{_other}`."
# Whole numbers work too
_other = _rerun("100").strip().splitlines()[-1]
assert _other.endswith("100.0 degrees is 212.0 Fahrenheit"), f"For `100` the last line was `{_other}`."
```
```wrong
answer = input("Temperature: ")

celsius = float(answer.replace(",", ""))

print(f"{celsius} degrees is {celsius * 9 / 5 + 32:.1f} Fahrenheit")
```
:::

## Quiz

```quiz
? Someone types 8 after `n = input("Number: ")`. What is `n`?
- The number 8 :: `input` never gives a number.
+ The text `"8"` :: The answer is always a string. `int(n)` gives you the number.
- The text `"Number: 8"` :: The question is only shown. It isn't part of the answer.

? What does this print?
| print(int("5") + int("6"))
- `56` :: That would be `"5" + "6"`, two strings.
+ `11` :: Both strings are converted first, so `+` adds two numbers.
- `5 + 6` :: Python works out the sum before it prints.

? What does this print?
| print(int(7.99))
+ `7` :: `int` cuts off the decimals, however close the next number is.
- `8` :: That's `round(7.99)`.
- `7.99` :: An `int` never has decimals.

? What does this print?
| print(str(12) + str(3))
- `15` :: `str` makes text, so nothing is added up.
+ `123` :: Two strings are joined: `"12"` and `"3"`.
- `12 3` :: `+` doesn't put a space between strings.

? Which one stops with a `ValueError`?
- `float("7")` :: This gives 7.0.
- `int(" 7 ")` :: Spaces at the ends are ignored, so this gives 7.
+ `int("7.0")` :: `int` can't read text with a decimal point. `float("7.0")` can.
```
