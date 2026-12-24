---
id: 1.11
title: True, False and comparisons
summary: Ask yes-or-no questions about values, combine the answers, and learn what counts as true.
before: variables, numbers and strings (lessons 1.4 to 1.10)
related: 1.5, 1.8, 2.1, 3.6, syntax/values-and-operators
source: GE011 | Automate the Boring Stuff with Python, 3rd edition | Al Sweigart | chapter 2, if-else and Flow Control | https://automatetheboringstuff.com/3e/chapter2.html
source: GE054 | Introduction to Python Programming | OpenStax | section 4.1, Boolean values | https://openstax.org/books/introduction-python-programming/pages/4-1-boolean-values
source: GE054 | Introduction to Python Programming | OpenStax | section 4.3, Boolean operations | https://openstax.org/books/introduction-python-programming/pages/4-3-boolean-operations
source: GE054 | Introduction to Python Programming | OpenStax | section 4.4, Operator precedence | https://openstax.org/books/introduction-python-programming/pages/4-4-operator-precedence
source: GE130 | The Coder's Apprentice | Pieter Spronck | chapter 6, the section on Boolean expressions | http://www.spronck.net/pythonbook/
source: GE093 | Python documentation | Python Software Foundation | Truth value testing, Boolean operations and comparisons | https://docs.python.org/3/library/stdtypes.html#truth-value-testing
---

## What it is and when to use it

Some questions only have two answers: yes or no. Is the shop open? Is the password long enough? Is there anything in the basket? In Python the answers are the values **`True`** and **`False`**. Their type is called `bool`, after the mathematician George Boole.

You get them by comparing things, and you can combine them into longer questions. In module 2 they decide what a program does: `if` runs a piece of code only when the answer is `True`, and `while` keeps going until it isn't. This lesson is about asking the question. The next module is about acting on the answer.

## The syntax

### Compare two values

```values "Comparisons"
5 == 5 :: True :: is equal to
5 != 5 :: False :: is not equal to
3 < 5 :: True :: is less than
3 > 5 :: False :: is greater than
5 <= 5 :: True :: is less than or equal to
3 >= 5 :: False :: is greater than or equal to
"art" in "party" :: True :: appears in
```

A single `=` gives a name to a value. Two of them, `==`, ask if two values are equal.

You can put a variable between two limits, as in maths: `18 <= age < 65` is `True` for every age from 18 to 64.

### Combine answers

```syntax
can_enter = has_ticket and not is_full or is_staff
---
not is_full :: `not` turns the answer round. It goes first.
has_ticket and not is_full :: `and` is `True` only if **both** sides are. It goes second.
or is_staff :: `or` is `True` if **at least one** side is. It goes last.
```

Hardly anyone remembers that order, so use brackets: `(has_ticket and not is_full) or is_staff` means the same and can't be misread.

### What counts as true

Python can treat any value as a yes or a no. `bool` shows you which it is:

```values "Which values count as False?"
bool(0) :: False :: zero, also `0.0`
bool("") :: False :: an empty string
bool(None) :: False :: nothing at all
bool(-3) :: True :: every other number
bool("no") :: True :: every string that isn't empty
bool(" ") :: True :: a space is a character too
```

In short: **zero and empty count as `False`, and everything else counts as `True`**.

### None: there's no value

`None` is Python's way to say "nothing here". It isn't 0 and it isn't an empty string. You use it for something that you don't know yet, such as `end_date = None`. To check for it, write `end_date is None`.

`is` asks if two names lead to the very same object, while `==` asks if two values are equal. There's only one `None` in Python, so `is` is right for it. For numbers and strings, always use `==`. Lesson [[3.6|3.6]] shows the difference in pictures.

## Examples

### Ask some questions

```python "Compare a price with what you have"
price = 45
money = 60

print("Enough money:", money >= price)
print("Exactly enough:", money == price)
print("Too expensive:", price > money)
```
```output
Enough money: True
Exactly enough: False
Too expensive: False
```

The answer is a value like any other. You can print it, give it a name, and use it later.

### Two conditions, three ways to combine them

```python "Who gets a discount?"
age = 70
is_student = False

is_senior = age >= 65
gets_discount = is_senior or is_student
pays_full_price = not gets_discount

print("Senior:", is_senior)
print("Discount:", gets_discount)
print("Full price:", pays_full_price)
```
```output
Senior: True
Discount: True
Full price: False
```

Names that start with `is_`, `has_` or `can_` make it clear that a variable holds a yes or a no.

### Compare text

```python "Is it the same word?"
answer = "Paris "
correct = "paris"

print(answer == correct)
print(answer.strip().lower() == correct)
print("apple" < "banana")
print("Zebra" < "apple")
```
```output
False
True
True
True
```

Strings are only equal if every character is the same, including capitals and spaces. With `<` you compare them by alphabet, but all capitals come before all small letters. That's why `"Zebra"` comes before `"apple"`.

### Fill in a missing value

```python "A default name"
typed = ""
name = typed or "guest"

print(f"Welcome, {name}!")
```
```output
Welcome, guest!
```

`or` gives you the first value that counts as true. An empty string doesn't, so `name` becomes `"guest"`. If someone types a name, that's what you get. Try it.

### A realistic one: check a new password

```python "Four rules for a password"
password = "blue-Kettle-42"

long_enough = len(password) >= 10
has_capital = password != password.lower()
no_spaces = " " not in password
not_obvious = "password" not in password.lower()

print("At least 10 characters:", long_enough)
print("Has a capital:", has_capital)
print("No spaces:", no_spaces)
print("Not too obvious:", not_obvious)
print()
print("Accepted:", long_enough and has_capital and no_spaces and not_obvious)
```
```output
At least 10 characters: True
Has a capital: True
No spaces: True
Not too obvious: True

Accepted: True
```

Each rule has a line and a name of its own, so the last line reads like a sentence. The second rule uses a small trick: if the password changes when you make it all small letters, there was a capital in it.

> **Try this:** find a password that breaks exactly one rule. Then find one that breaks all four.

## Common mistakes

### One = where you need two

```python wrong "One = has another meaning"
seats = 12
print(seats = 12)
```
```output
Traceback (most recent call last):
  File "main.py", line 2, in <module>
    print(seats = 12)
    ~~~~~^^^^^^^^^^^^
TypeError: print() got an unexpected keyword argument 'seats'
```

Inside the brackets of a function, `name = value` sets an option, like `sep=" "`. `print` has no option called `seats`. To compare, use `==`:

```python fixed "Two for a question"
seats = 12
print(seats == 12)
```
```output
True
```

### Writing or the way you say it

```python wrong "Is green red or blue?"
colour = "green"
print(colour == "red" or "blue")
```
```output
blue
```

Python reads this as `(colour == "red") or ("blue")`. The first part is `False`, so `or` gives you the second, and a string that isn't empty counts as true. Write the comparison in full on both sides:

```python fixed "Two complete questions"
colour = "green"
print(colour == "red" or colour == "blue")
```
```output
False
```

### Comparing a number with text

```python wrong "10 isn't equal to 10"
typed = "10"
print(typed == 10)
```
```output
False
```

One is a string and the other is a number, so they're never equal. With `<` or `>` you'd get a `TypeError`. Convert the text first:

```python fixed "Two numbers"
typed = "10"
print(int(typed) == 10)
```
```output
True
```

Two strings are just as risky: `"9" > "10"` is `True`, because Python compares the first characters, and 9 comes after 1.

### Comparing floats with ==

```python wrong "Not exactly equal"
total = 0.1 + 0.2
print(total == 0.3)
```
```output
False
```

Lesson [[1.5|1.5]] explained why: `total` is a tiny bit more than 0.3. Ask if the difference is small enough instead:

```python fixed "Close enough"
total = 0.1 + 0.2
print(abs(total - 0.3) < 0.000001)
```
```output
True
```

Python also has a function for this, `isclose` in the `math` module. You'll learn about modules in the next part of the course.

### Writing True as text

```python wrong "The word False counts as true"
is_open = "False"
print(bool(is_open))
```
```output
True
```

With quotes it's a string, and a string that isn't empty counts as true. Leave the quotes out, and remember the capital: `false` is a `NameError`.

```python fixed "The value False"
is_open = False
print(bool(is_open))
```
```output
False
```

## Exercises

::: exercise opening-hours "Is the shop open?"
The shop is open from 9 until 17. At 17 it's closed. Make `is_open` `True` when `hour` falls in that time, and `False` when it doesn't.

```starter
hour = 12

is_open = False

print("Open:", is_open)
```
hint: There are two limits. You can put `hour` between them.
hint: 9 counts as open and 17 doesn't, so you need `<=` on one side and `<` on the other.
```solution
hour = 12

is_open = 9 <= hour < 17

print("Open:", is_open)
```
`hour >= 9 and hour < 17` means the same.

```tests
# At 12 it's open
assert is_open is True, f"`is_open` is {is_open}."
# At 9 it's open
assert _with("hour = 12", "hour = 9")["is_open"] is True, "At 9 it should be `True`."
# At 17 it's closed
assert _with("hour = 12", "hour = 17")["is_open"] is False, "At 17 it should be `False`."
# At 8 and at 20 it's closed
assert _with("hour = 12", "hour = 8")["is_open"] is False, "At 8 it should be `False`."
assert _with("hour = 12", "hour = 20")["is_open"] is False, "At 20 it should be `False`."
```
```wrong
hour = 12
is_open = 9 <= hour <= 17
```
```wrong
hour = 12
is_open = 9 < hour < 17
```
:::

::: exercise delivery "Free delivery"
Delivery is free for an order of 50 or more, and always free for members. But it's never free for an order from abroad. Make `is_free` `True` or `False` according to these rules.

```starter
total = 35
is_member = True
is_abroad = False

is_free = False

print("Free delivery:", is_free)
```
hint: Start with the first two rules. Is one of them enough, or do you need both?
hint: Put those two between brackets, then add the third with `and not`.
```solution
total = 35
is_member = True
is_abroad = False

is_free = (total >= 50 or is_member) and not is_abroad

print("Free delivery:", is_free)
```
Without the brackets, `and` would go first: a large order from abroad would then be delivered for free.

```tests
# A member with a small order pays nothing
assert is_free is True, f"`is_free` is {is_free}."
# Someone who isn't a member pays for a small order
assert _with("is_member = True", "is_member = False")["is_free"] is False, "With `is_member = False` and a total of 35, it should be `False`."
# From 50, delivery is free for everyone
assert _with("is_member = True", "is_member = False", "total = 35", "total = 50")["is_free"] is True, "With `is_member = False` and a total of 50, it should be `True`."
# From abroad it's never free
assert _with("is_abroad = False", "is_abroad = True")["is_free"] is False, "A member abroad should get `False`."
assert _with("is_abroad = False", "is_abroad = True", "total = 35", "total = 80")["is_free"] is False, "A large order from abroad should get `False`."
```
```wrong
total = 35
is_member = True
is_abroad = False
is_free = total >= 50 or is_member and not is_abroad
```
```wrong
total = 35
is_member = True
is_abroad = False
is_free = (total > 50 or is_member) and not is_abroad
```
:::

::: exercise said-yes "Did they say yes?"
Make `agreed` `True` if the answer is `yes` or `y`. Capitals and spaces around it shouldn't matter. Right now the program thinks that everybody agrees.

```starter
answer = " No"

agreed = answer == "yes" or "y"

print("Agreed:", agreed)
```
hint: What does `or "y"` do when the first part is `False`? See the second common mistake.
hint: Clean the answer first, with `strip` and `lower`. Then write two complete comparisons.
```solution
answer = " No"

clean = answer.strip().lower()
agreed = clean == "yes" or clean == "y"

print("Agreed:", agreed)
```
Giving the cleaned answer a name saves you from writing the two methods twice.

```tests
# ` No` is not a yes
assert agreed is False, f"`agreed` is {agreed}."
# `yes` and `y` are
assert _with('" No"', '"yes"')["agreed"] is True, "For `yes` it should be `True`."
assert _with('" No"', '"y"')["agreed"] is True, "For `y` it should be `True`."
# Capitals and spaces don't matter
assert _with('" No"', '" YES "')["agreed"] is True, "For ` YES ` it should be `True`."
# Other words that begin with a y don't count
assert _with('" No"', '"yesterday"')["agreed"] is False, "For `yesterday` it should be `False`."
```
```wrong
answer = " No"
agreed = answer == "yes" or answer == "y"
```
```wrong
answer = " No"
agreed = answer.strip().lower().startswith("y")
```
:::

::: exercise no-city "A name for nothing"
If someone leaves the city empty, or types only spaces, `city` should be `"unknown"`. Otherwise it should be what they typed, without the spaces around it.

```starter
typed = "   "

city = typed

print(f"City: {city}")
```
hint: A string with only spaces still counts as true. What can you do to it first?
hint: `or` gives the first value that counts as true.
```solution
typed = "   "

city = typed.strip() or "unknown"

print(f"City: {city}")
```
`strip` turns three spaces into an empty string. That counts as false, so `or` moves on to `"unknown"`.

```tests
# Only spaces gives `unknown`
assert city == "unknown", f"`city` is `{city}`."
# An empty answer gives `unknown`
_other = _with('"   "', '""')["city"]
assert _other == "unknown", f"For an empty answer I got `{_other}`."
# A real answer stays
_other = _with('"   "', '" Lima "')["city"]
assert _other == "Lima", f"For ` Lima ` I got `{_other}`."
```
```wrong
typed = "   "
city = typed or "unknown"
```
```wrong
typed = "   "
city = "unknown"
```
:::

::: exercise leap-year "Leap years"
A year is a leap year if it can be divided by 4. But a year that can be divided by 100 isn't one, unless it can also be divided by 400. So 2024 and 2000 are leap years, and 2023 and 1900 aren't. Make `is_leap` `True` or `False` for any `year`.

```starter
year = 2024

is_leap = year % 4 == 0

print(f"{year} is a leap year: {is_leap}")
```
hint: `year % 4 == 0` is a good start. It's wrong only for years such as 1900.
hint: The year must be divisible by 4, **and** one of two things must be true: it isn't divisible by 100, or it is divisible by 400.
hint: Put the part with `or` between brackets.
```solution
year = 2024

is_leap = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)

print(f"{year} is a leap year: {is_leap}")
```
Read it aloud and you'll hear the rule from the task. Test a program like this with one year of each kind, as the checker does.

```tests
# 2024 is a leap year
assert is_leap is True, f"For 2024 I got {is_leap}."
# 2023 isn't
assert _with("year = 2024", "year = 2023")["is_leap"] is False, "For 2023 it should be `False`."
# 1900 isn't
assert _with("year = 2024", "year = 1900")["is_leap"] is False, "For 1900 it should be `False`."
# 2000 is
assert _with("year = 2024", "year = 2000")["is_leap"] is True, "For 2000 it should be `True`."
```
```wrong
year = 2024
is_leap = year % 4 == 0 and year % 100 != 0
```
```wrong
year = 2024
is_leap = year % 4 == 0 and year % 100 != 0 and year % 400 == 0
```
:::

## Quiz

```quiz
? What does this print?
| a = 7
| print(a == 7.0)
+ `True` :: An `int` and a `float` are equal if they stand for the same number.
- `False` :: Their types are different, but `==` compares numbers by their value.
- `7.0` :: A comparison gives `True` or `False`, not one of the numbers.

? What does this print?
| print(5 > 3 and 5 > 8)
- `True` :: `and` needs both sides to be true, and 5 isn't greater than 8.
+ `False` :: The first part is true and the second isn't.
- `True False` :: `and` combines the two answers into one.

? What does this print?
| print(bool("0"), bool(0))
- `False False` :: The first one is a string with a character in it.
- `True True` :: The number 0 counts as false.
+ `True False` :: `"0"` is a string that isn't empty, and `0` is the number zero.

? What does this print?
| print("" or "nobody")
+ `nobody` :: An empty string counts as false, so `or` gives the second value.
- `True` :: `or` gives one of the two values itself.
- `nothing` :: `or` can only give one of the two values that are there.

? `result` may be `None`. How do you check that?
- `result = None` :: This sets `result` to `None`. It doesn't ask anything.
- `result == "None"` :: This compares it with a piece of text.
+ `result is None` :: There's only one `None`, so `is` asks exactly the right question.
```
