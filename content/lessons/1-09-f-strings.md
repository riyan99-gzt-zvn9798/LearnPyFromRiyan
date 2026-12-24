---
id: 1.9
title: Formatting with f-strings
summary: Put values inside text, and control their decimals, width and alignment.
before: variables, numbers and strings (lessons 1.4 to 1.6)
related: 1.5, 1.6, 1.10, how-to/round-a-number, syntax/strings
source: GE054 | Introduction to Python Programming | OpenStax | section 3.2, Formatted strings | https://openstax.org/books/introduction-python-programming/pages/3-2-formatted-strings
source: GE011 | Automate the Boring Stuff with Python, 3rd edition | Al Sweigart | chapter 8, Strings and Text Editing | https://automatetheboringstuff.com/3e/chapter8.html
source: GE093 | Python documentation | Python Software Foundation | Input and output, the section on f-strings | https://docs.python.org/3/tutorial/inputoutput.html#formatted-string-literals
source: GE093 | Python documentation | Python Software Foundation | Format specification mini-language | https://docs.python.org/3/library/string.html#format-specification-mini-language
---

## What it is and when to use it

An **f-string** is a string with gaps that Python fills in. You put an `f` before the first quote, and write a variable or a calculation between curly braces: `f"Row {row}, seat {seat}"`.

Until now you've used commas in `print` and `+` between strings. Compare the three:

- `print("Row", row, "seat", seat)` is fine for a quick look, but you can't control the spaces or the decimals.
- `"Row " + str(row) + ", seat " + str(seat)` needs a lot of quotes, and every number has to be turned into text first.
- `f"Row {row}, seat {seat}"` reads like the sentence you want to see.

Use an f-string whenever you mix text and values: messages, labels, file names, tables, amounts of money.

## The syntax

### Put a value in a text

```syntax
text = f"Row {row}, seat {seat + 1}"
---
f :: Goes right before the first quote. It switches the curly braces on.
{row} :: Python replaces this with the value of `row`.
{seat + 1} :: Any calculation works here. Python fills in the answer.
```

### Say how the value should look

```syntax
text = f"You pay {price:.2f} euros"
---
price :: The value.
: :: After the colon you say how to show it.
.2f :: Two digits after the decimal point. The `f` stands for "fixed-point", a normal decimal number.
```

### Formats for numbers

```values "Number formats"
price = 1234.5
part = 0.256
---
f"{price}" :: '1234.5' :: as it is
f"{price:.2f}" :: '1234.50' :: two decimals
f"{price:.0f}" :: '1234' :: no decimals
f"{price:,.2f}" :: '1,234.50' :: a comma between thousands
f"{part:.1%}" :: '25.6%' :: as a percentage
f"{7:02}" :: '07' :: at least two digits, with a zero in front
f"{7:+}" :: '+7' :: always shows the sign
```

### Width and alignment

```values "Fill a fixed width"
item = "tea"
---
f"[{item:<8}]" :: '[tea     ]' :: left, 8 characters wide
f"[{item:>8}]" :: '[     tea]' :: right
f"[{item:^8}]" :: '[  tea   ]' :: in the middle
f"[{item:.<8}]" :: '[tea.....]' :: fills the space with dots
f"[{2.5:>8.2f}]" :: '[    2.50]' :: a width and decimals together
```

Text goes to the left and numbers go to the right if you don't choose. A value that's too long isn't cut off: it just takes more room.

## Examples

### A sentence with values in it

```python "Names, numbers and a calculation"
name = "Mina"
nights = 3
price = 85

print(f"Dear {name},")
print(f"Your {nights} nights cost {nights * price} euros.")
print(f"{name.upper()}, please pay before you arrive.")
```
```output
Dear Mina,
Your 3 nights cost 255 euros.
MINA, please pay before you arrive.
```

### Money with two decimals

```python "The same amount in three ways"
total = 1249.5
share = total / 9

print(f"Total: {total}")
print(f"Total: {total:.2f}")
print(f"Each of us pays {share:.2f}, and not {share}.")
```
```output
Total: 1249.5
Total: 1249.50
Each of us pays 138.83, and not 138.83333333333334.
```

The format changes what you see, not the value. `share` still has all its decimals, so you can go on calculating with it.

### Columns that line up

```python "A small table"
print(f"{'Item':<10}{'Stock':>8}{'Sold':>8}")
print(f"{'Notebook':<10}{1250:>8,}{0.64:>8.0%}")
print(f"{'Pen':<10}{18400:>8,}{0.91:>8.0%}")
print(f"{'Lamp':<10}{75:>8,}{0.4:>8.0%}")
```
```output
Item         Stock    Sold
Notebook     1,250     64%
Pen         18,400     91%
Lamp            75     40%
```

Every line has the same widths: 10, 8 and 8. That's what keeps the columns straight, however long the values are.

### A quick look at a variable

```python "An equals sign shows the name too"
width = 4
height = 2.5

print(f"{width=} {height=}")
print(f"{width * height=}")
```
```output
width=4 height=2.5
width * height=10.0
```

With `=` at the end, an f-string shows the code and its value. It's handy when you're looking for a mistake and want to know what a variable holds.

### A realistic one: a receipt

```python "Print a receipt"
coffee = 2 * 2.8
cake = 3 * 3.95
total = coffee + cake
tax = total * 0.09

print(f"{'Harbour Café':^24}")
print("-" * 24)
print(f"{'2 x Coffee':<16}{coffee:>8.2f}")
print(f"{'3 x Cake':<16}{cake:>8.2f}")
print("-" * 24)
print(f"{'Total':<16}{total:>8.2f}")
print(f"{'Tax included':<16}{tax:>8.2f}")
```
```output
      Harbour Café      
------------------------
2 x Coffee          5.60
3 x Cake           11.85
------------------------
Total              17.45
Tax included        1.57
```

> **Try this:** add a line for one tea at 2.40, and count it in the total. Does everything still line up?

## Common mistakes

### Forgetting the f

```python wrong "The braces are printed"
seat = 17
print("Your seat is {seat}")
```
```output
Your seat is {seat}
```

Without the `f` it's an ordinary string, and curly braces mean nothing special. There's no error message, so look at your output.

```python fixed "With the f"
seat = 17
print(f"Your seat is {seat}")
```
```output
Your seat is 17
```

### Leaving out the f after .2

```python wrong "A very strange price"
price = 19.99
print(f"Price: {price:.2}")
```
```output
Price: 2e+01
```

`.2` on its own means two digits **in total**, not two decimals. That turns 19.99 into 20, written as 2 times 10. For decimals you need the letter `f` as well:

```python fixed "Two decimals"
price = 19.99
print(f"Price: {price:.2f}")
```
```output
Price: 19.99
```

### Formatting a number that is really text

```python wrong "This price is a string"
price = "19.99"
print(f"Price: {price:.2f}")
```
```output
Traceback (most recent call last):
  File "main.py", line 2, in <module>
    print(f"Price: {price:.2f}")
                   ^^^^^^^^^^^
ValueError: Unknown format code 'f' for object of type 'str'
```

Only numbers have decimals. Turn the text into a number first, with `float`, which you'll meet in the next lesson:

```python fixed "Now it's a number"
price = float("19.99")
print(f"Price: {price:.2f}")
```
```output
Price: 19.99
```

### Calculating with a formatted value

```python wrong "Twice 12.50 isn't 12.5012.50"
price = f"{12.5:.2f}"
print("Two tickets:", price * 2)
```
```output
Two tickets: 12.5012.50
```

An f-string always makes text, and `*` repeats text. Keep the number as a number, and format it when you show it:

```python fixed "Calculate first, format last"
price = 12.5
print(f"Two tickets: {price * 2:.2f}")
```
```output
Two tickets: 25.00
```

### Printing curly braces

```python wrong "Python looks for a variable called size"
print(f"Write {size} here")
```
```output
Traceback (most recent call last):
  File "main.py", line 1, in <module>
    print(f"Write {size} here")
                   ^^^^
NameError: name 'size' is not defined. Did you mean: 'slice'?
```

If you want real braces in an f-string, type them twice:

```python fixed "Double braces"
print(f"Write {{size}} here")
```
```output
Write {size} here
```

## Exercises

::: exercise sentence "One sentence, one f-string"
Make a string called `text` with an f-string. It should be `Bus 12 leaves in 5 minutes.`, and it has to use both variables.

```starter
bus = 12
minutes = 5

text = "Bus ... leaves in ... minutes."

print(text)
```
hint: Put an `f` before the first quote.
hint: Replace each `...` with the name of a variable between curly braces.
```solution
bus = 12
minutes = 5

text = f"Bus {bus} leaves in {minutes} minutes."

print(text)
```
You don't need `str` or `+`. The f-string turns the numbers into text by itself.

```tests
# `text` is `Bus 12 leaves in 5 minutes.`
assert text == "Bus 12 leaves in 5 minutes.", f"`text` is `{text}`."
# It uses `bus`
_other = _with("bus = 12", "bus = 40")["text"]
assert _other == "Bus 40 leaves in 5 minutes.", f"For bus 40 I got `{_other}`."
# It uses `minutes`
_other = _with("minutes = 5", "minutes = 9")["text"]
assert _other == "Bus 12 leaves in 9 minutes.", f"For 9 minutes I got `{_other}`."
```
```wrong
bus = 12
minutes = 5
text = "Bus 12 leaves in 5 minutes."
```
:::

::: exercise amount "Show an amount of money"
Make a string called `text` that shows `amount` with two decimals and a comma between the thousands: `Balance: 15,320.50`.

```starter
amount = 15320.5

text = f"Balance: {amount}"

print(text)
```
hint: The format comes after a colon, inside the braces.
hint: Look for the comma in the table of number formats. It goes before the dot.
```solution
amount = 15320.5

text = f"Balance: {amount:,.2f}"

print(text)
```
The order inside the format is fixed: first the comma, then the decimals.

```tests
# `text` is `Balance: 15,320.50`
assert text == "Balance: 15,320.50", f"`text` is `{text}`."
# It works for a larger amount
_other = _with("15320.5", "2000000.256")["text"]
assert _other == "Balance: 2,000,000.26", f"For 2000000.256 I got `{_other}`."
```
```wrong
amount = 15320.5
text = f"Balance: {amount:.2f}"
```
```wrong
amount = 15320.5
text = f"Balance: {amount:,}0"
```
:::

::: exercise clock "A digital clock"
Make a string called `clock` that always shows two digits for the hours and two for the minutes. For 7 and 5 it should be `07:05`.

```starter
hours = 7
minutes = 5

clock = f"{hours}:{minutes}"

print(clock)
```
hint: One of the number formats puts a zero in front when a number has only one digit.
hint: Write `{hours:02}`. The colon between the two gaps stays an ordinary colon.
```solution
hours = 7
minutes = 5

clock = f"{hours:02}:{minutes:02}"

print(clock)
```
There are three colons here. The ones inside the braces start a format, and the one outside is part of the text.

```tests
# `clock` is `07:05`
assert clock == "07:05", f"`clock` is `{clock}`."
# It works for 23:40 as well
_other = _with("hours = 7", "hours = 23", "minutes = 5", "minutes = 40")["clock"]
assert _other == "23:40", f"For 23 and 40 I got `{_other}`."
```
```wrong
hours = 7
minutes = 5
clock = f"0{hours}:0{minutes}"
```
:::

::: exercise price-list "A line in a price list"
Make a string called `line`. The product goes on the left, with dots up to a width of 12. The price goes on the right, 8 characters wide with two decimals. For soap at 3.5 it should be `soap........    3.50`.

```starter
product = "soap"
price = 3.5

line = f"{product}{price}"

print(line)
```
hint: For the product you need a fill character, a direction and a width: `.`, `<` and `12`.
hint: For the price you need a direction, a width and decimals: `>`, `8` and `.2f`.
```solution
product = "soap"
price = 3.5

line = f"{product:.<12}{price:>8.2f}"

print(line)
```
Numbers go to the right anyway, so `{price:8.2f}` gives the same result.

```tests
# The product takes 12 characters, filled with dots
assert line[:12] == "soap........", f"The first 12 characters are `{line[:12]}`."
# The price takes 8 characters and has two decimals
assert line[12:] == "    3.50", f"After that comes `{line[12:]}`."
# Another product lines up too
_other = _with('"soap"', '"toothpaste"', "price = 3.5", "price = 12.25")["line"]
assert _other == "toothpaste..   12.25", f"For toothpaste at 12.25 I got `{_other}`."
```
```wrong
product = "soap"
price = 3.5
line = f"{product}........    {price:.2f}"
```
:::

## Quiz

```quiz
? What does this print?
| n = 4
| print(f"{n} times {n} is {n * n}")
+ `4 times 4 is 16` :: Every gap is filled with a value, and a gap can hold a calculation.
- `n times n is n * n` :: That's what you'd get without the `f` and the braces.
- `4 times 4 is 4 * 4` :: Python works out what's between the braces.

? What does this print?
| print(f"{2.5:.2f}")
- `2.5` :: The format asks for exactly two decimals, so a zero is added.
+ `2.50` :: `.2f` always gives two decimals.
- `2.5:.2f` :: The part after the colon is an instruction. It isn't printed.

? What does this print?
| print("{1 + 1}")
- `2` :: There's no `f` before the quote, so Python doesn't fill anything in.
+ `{1 + 1}` :: It's an ordinary string. The braces are just characters.
- `{2}` :: With an `f` you'd get `2`, without the braces.

? You want a name on the left of a column that's 15 characters wide. Which one is right?
+ `f"{name:<15}"` :: The arrow points to the left, and 15 is the width.
- `f"{name:>15}"` :: This puts the name on the right.
- `f"{name:.15}"` :: This cuts the name off after 15 characters.

? `share` is 10 / 3. You show it with `f"{share:.2f}"`. What does `share` hold after that?
- 3.33 :: Formatting makes a new string. It doesn't touch the number.
+ The same number as before, with all its decimals :: Only the text is rounded.
- The text `"3.33"` :: The f-string is text, but `share` still leads to the number.
```
