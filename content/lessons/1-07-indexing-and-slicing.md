---
id: 1.7
title: Indexing and slicing
summary: Take one character or a piece out of a string by its position.
before: strings (lesson 1.6)
related: 1.6, 1.8, 3.1, syntax/strings
source: GE142 | Think Python, 3rd edition | Allen B. Downey | chapter 8, Strings and regular expressions, up to the section on string methods | https://allendowney.github.io/ThinkPython/chap08.html
source: GE054 | Introduction to Python Programming | OpenStax | section 8.2, String slicing | https://openstax.org/books/introduction-python-programming/pages/8-2-string-slicing
source: GE011 | Automate the Boring Stuff with Python, 3rd edition | Al Sweigart | chapter 8, Strings and Text Editing | https://automatetheboringstuff.com/3e/chapter8.html
source: GE130 | The Coder's Apprentice | Pieter Spronck | chapter 10, Strings | http://www.spronck.net/pythonbook/
source: GE093 | Python documentation | Python Software Foundation | An informal introduction to Python, the section on text | https://docs.python.org/3/tutorial/introduction.html#text
---

## What it is and when to use it

The characters in a string have fixed places, and each place has a number: its **index**. With an index you can take out one character. With two of them you can take out a whole piece, which is called a **slice**.

Use this when the position tells you something:

- the first letter of a name, or the last four digits of a card number
- the year in a date that's always written as `2026-12-24`
- a piece from the start of a long text, to show as a preview

What you learn here works for [[3.1|lists]] too.

## See it happen

Every character has two numbers. The one above counts from the start and **begins at 0**. The one below counts back from the end and begins at -1.

```slices "Positions in the word painting"
word = "painting"
word[0]
word[-1]
word[0:5]
word[5:]
word[-3:]
word[::2]
word[::-1]
---
- Eight characters, numbered from 0 to 7. The last number is always one less than the length.
- Index 0 is the first character.
- Index -1 is the last one, however long the word is.
- A slice starts at the first number and stops **before** the second. The character at position 5 isn't included.
- Leave out the second number and the slice runs to the end.
- With a negative start you count from the end: the last three characters.
- A third number is the step. This takes every second character.
- A step of -1 walks backwards, so you get the word in reverse.
```

It helps to think of the two numbers of a slice as **cuts between characters**, shown in red. Cut 0 is before the first character, and cut 5 is after five characters. Seen like that, two things make sense:

- Take the first number from the second and you know how many characters you get: 3 for `word[2:5]`.
- `word[:5]` and `word[5:]` fit together exactly, with nothing missing and nothing double.

## The syntax

### One character

```syntax
word[0]
---
word :: The string, or a variable that leads to one.
[0] :: The index, in square brackets. Count from 0, or from -1 at the end.
```

### A slice

```syntax
word[2:8:3]
---
2 :: **Start**: the first position you want. Leave it out to begin at the start.
:8 :: **Stop**: the first position you don't want. Leave it out to go on to the end.
:3 :: **Step**: how far to jump each time. You'll usually leave it out, and then it's 1.
```

### The ones you'll use most

```values "Common slices"
word = "painting"
---
word[0] :: 'p' :: the first character
word[-1] :: 'g' :: the last character
word[:3] :: 'pai' :: the first three
word[3:] :: 'nting' :: everything except the first three
word[-3:] :: 'ing' :: the last three
word[:-3] :: 'paint' :: everything except the last three
word[::-1] :: 'gnitniap' :: the string in reverse
```

An index has to exist, but a slice is forgiving. `word[20]` stops with an error, while `word[:20]` gives you all there is.

## Examples

### The first and the last

```python "Initials"
first = "Mina"
last = "Okafor"

print(first[0] + "." + last[0] + ".")
print("The last name ends in", last[-1])
```
```output
M.O.
The last name ends in r
```

### Cut up a date

```python "Year, month and day"
date = "2026-12-24"

year = date[:4]
month = date[5:7]
day = date[8:]

print("Year:", year)
print("Month:", month)
print("Day:", day)
print("European style:", day + "." + month + "." + year)
```
```output
Year: 2026
Month: 12
Day: 24
European style: 24.12.2026
```

This works because the parts are always in the same place: four digits, a dash, two digits, a dash, two digits. Positions 4 and 7 are the dashes, and the slices skip them.

### A preview of a long text

```python "The first 24 characters"
message = "The meeting has moved to Thursday at ten, in the small room."
preview = message[:24] + "..."

print(preview)
print("Characters left out:", len(message) - 24)
```
```output
The meeting has moved to...
Characters left out: 36
```

### Every second character

```python "Three steps"
code = "A1B2C3D4"

print(code[::2])
print(code[1::2])
print(code[::-1])
```
```output
ABCD
1234
4D3C2B1A
```

The first slice starts at 0 and takes the letters. The second starts at 1 and takes the digits.

### A realistic one: hide a card number

```python "Show only the last four digits"
card = "4929123456781234"

hidden = "*" * (len(card) - 4)
visible = card[-4:]

print("Paid with", hidden + visible)
```
```output
Paid with ************1234
```

`len(card) - 4` is the number of digits to hide, so this works for card numbers of any length.

> **Try this:** show the first two digits as well, and keep the number of stars right.

## A string can't change

You can read a character by its position, but you can't replace it. Strings are **immutable**, which means that they never change once they're made. To get a different string, build a new one from pieces of the old one:

```python "Repair a word by building a new one"
word = "bread"
word = word[:2] + "o" + word[3:]

print(word)
```
```output
broad
```

The name `word` now leads to a new string. The old one wasn't touched.

## Common mistakes

### Counting from 1

```python wrong "Index 1 is the second character"
name = "Mina"
print("First letter:", name[1])
```
```output
First letter: i
```

Counting starts at 0, so think of an index as "how many characters come before it".

```python fixed "Index 0 is the first"
name = "Mina"
print("First letter:", name[0])
```
```output
First letter: M
```

### Going one too far

```python wrong "There's no character at position 4"
name = "Mina"
print(name[len(name)])
```
```output
Traceback (most recent call last):
  File "main.py", line 2, in <module>
    print(name[len(name)])
          ~~~~^^^^^^^^^^^
IndexError: string index out of range
```

There are four characters, but the last index is 3. For the last character, use `-1`:

```python fixed "The last character"
name = "Mina"
print(name[-1])
```
```output
a
```

### Forgetting that the stop isn't included

```python wrong "The month is missing a digit"
date = "2026-12-24"
print("Month:", date[5:6])
```
```output
Month: 1
```

`date[5:6]` starts at 5 and stops before 6, so it's one character long. For two characters, the numbers have to be two apart:

```python fixed "Two characters"
date = "2026-12-24"
print("Month:", date[5:7])
```
```output
Month: 12
```

### Trying to change one character

```python wrong "Strings can't be changed"
word = "bread"
word[2] = "o"
```
```output
Traceback (most recent call last):
  File "main.py", line 2, in <module>
    word[2] = "o"
    ~~~~^^^
TypeError: 'str' object does not support item assignment
```

Build a new string instead:

```python fixed "A new string"
word = "bread"
word = word[:2] + "o" + word[3:]
print(word)
```
```output
broad
```

### Using a float as an index

```python wrong "The middle is at 2.5?"
word = "bread"
print(word[len(word) / 2])
```
```output
Traceback (most recent call last):
  File "main.py", line 2, in <module>
    print(word[len(word) / 2])
          ~~~~^^^^^^^^^^^^^^^
TypeError: string indices must be integers, not 'float'
```

`/` gives a float, and a position has to be a whole number. Divide with `//`:

```python fixed "The middle is at 2"
word = "bread"
print(word[len(word) // 2])
```
```output
e
```

## Exercises

::: exercise code-parts "Read a product code"
A product code has a two-letter group, a four-digit number and a one-letter size, with dashes in between. Take out the three parts with slices or indexes.

```starter
code = "BK-0457-M"

group = ""
number = ""
size = ""

print(group, number, size)
```
hint: Write the code down and put a number under each character, starting at 0.
hint: The number starts at position 3 and has four digits, so where does the slice stop?
```solution
code = "BK-0457-M"

group = code[:2]
number = code[3:7]
size = code[-1]

print(group, number, size)
```
`code[0:2]` and `code[8]` give the same result. `code[-1]` says more clearly that you want the last one.

```tests
# `group` is `BK`
assert group == "BK", f"`group` is `{group}`."
# `number` is `0457`
assert number == "0457", f"`number` is `{number}`."
# `size` is `M`
assert size == "M", f"`size` is `{size}`."
# It works for another product
_other = _with("BK-0457-M", "TX-9120-S")
assert (_other["group"], _other["number"], _other["size"]) == ("TX", "9120", "S"), "I tried the code `TX-9120-S` and the parts were wrong. Take them out of `code`."
```
```wrong
code = "BK-0457-M"

group = code[:2]
number = code[3:6]
size = code[-1]
```
:::

::: exercise capital "Repair the first letter"
The name of the planet should start with a capital J. Build a new string from `"J"` and a slice of `planet`, and keep the name `planet`.

```starter
planet = "jupiter"

print(planet)
```
hint: You need everything except the first character. Which slice is that?
hint: Join the two parts with `+`.
```solution
planet = "jupiter"
planet = "J" + planet[1:]

print(planet)
```
In the next lesson you'll meet `capitalize`, which does this for any letter.

```tests
# `planet` is `Jupiter`
assert planet == "Jupiter", f"`planet` is `{planet}`."
# The rest comes from the old string
_other = _with('"jupiter"', '"jelly"')["planet"]
assert _other == "Jelly", f"When I put `jelly` in, I got `{_other}`. Use a slice of `planet`."
```
```wrong
planet = "jupiter"
planet = "Jupiter"
```
:::

::: exercise phone "Hide a phone number"
Make a string called `safe` that has a `*` for every digit of `phone`, except for the last three. It must work for a number of any length.

```starter
phone = "0612345678"

safe = phone

print(safe)
```
hint: Which slice gives the last three characters?
hint: The number of stars is `len(phone) - 3`.
```solution
phone = "0612345678"

safe = "*" * (len(phone) - 3) + phone[-3:]

print(safe)
```
The brackets are needed: without them Python would repeat the star `len(phone)` times and then try to take 3 away from a string.

```tests
# The last three digits can be seen
assert safe.endswith("678"), f"`safe` is `{safe}`."
# The other digits are stars
assert safe == "*******678", f"`safe` is `{safe}`."
# It works for a shorter number
_other = _with("0612345678", "55123")["safe"]
assert _other == "**123", f"For the number 55123 I got `{_other}`."
```
```wrong
phone = "0612345678"
safe = "*******" + phone[7:]
```
:::

::: exercise around "The other way round"
Two parts of this word are in the wrong order: `lightmoon` should be `moonlight`. Use two slices of `word` to put it right, and call the result `better`.

```starter
word = "lightmoon"

better = word

print(better)
```
hint: How many letters are in "light"? That's where to cut.
hint: `word[:5]` is the first part and `word[5:]` is the second. Join them the other way round.
```solution
word = "lightmoon"

better = word[5:] + word[:5]

print(better)
```
You could also count from the end: `word[-4:] + word[:-4]`.

```tests
# `better` is `moonlight`
assert better == "moonlight", f"`better` is `{better}`."
# It's made from slices of `word`
_other = _with('"lightmoon"', '"worksfire"')["better"]
assert _other == "fireworks", f"When I put `worksfire` in, I got `{_other}`."
```
```wrong
word = "lightmoon"
better = word[4:] + word[:4]
```
```wrong
word = "lightmoon"
better = "moonlight"
```
:::

## Quiz

```quiz
? What does this print?
| word = "garden"
| print(word[2])
- `a` :: That's index 1. Counting starts at 0.
+ `r` :: Position 0 is `g`, 1 is `a` and 2 is `r`.
- `ga` :: One index gives one character. `word[:2]` gives `ga`.

? What does this print?
| word = "garden"
| print(word[1:4])
- `gar` :: That's `word[0:3]`.
+ `ard` :: It starts at position 1 and stops before position 4.
- `arde` :: Position 4 isn't included.

? What does this print?
| word = "garden"
| print(word[-2:])
+ `en` :: It starts two from the end and goes on to the end.
- `e` :: That's `word[-2]`, without the colon.
- `gard` :: That's `word[:-2]`, everything except the last two.

? `name` is `"Lee"`. Which one stops with an error?
- `name[-1]` :: That's the last character, `e`.
- `name[:10]` :: A slice may go past the end. You get the whole string.
+ `name[3]` :: The positions are 0, 1 and 2, so there's nothing at 3.

? How do you change `"cat"` into `"cut"`?
- `word[1] = "u"` :: A string can't be changed, so this stops with a `TypeError`.
+ `word = word[0] + "u" + word[2]` :: This builds a new string and gives it the old name.
- `word[1] + "u"` :: This makes `"au"`, and nothing keeps the result.
```
