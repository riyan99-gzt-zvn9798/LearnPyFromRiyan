---
id: 7.1
title: Regular expressions
summary: Find and replace text by describing what it looks like.
before: strings (lessons 1.6 and 1.7) and functions as values (lesson 3.10)
related: 1.7, 4.3, 7.12, how-to/find-all-numbers-in-a-text
source: GE093 | Python documentation | Python Software Foundation | Regular expression guide | https://docs.python.org/3/howto/regex.html
source: GE111 | Python 3 Module of the Week | Doug Hellmann | re, Regular Expressions | https://pymotw.com/3/re/index.html
source: GE011 | Automate the Boring Stuff with Python | Al Sweigart | chapter 9, Text Pattern Matching with Regular Expressions | https://automatetheboringstuff.com/3e/chapter9.html
---

## What it is and when to use it

`"cat" in text` finds the word cat. But how do you find "a date", "a price" or "a phone number"? You don't know the characters, only what they look like: two digits, a dash, two digits.

A **regular expression**, or regex, is a small language for such descriptions. `\d\d-\d\d` means: two digits, a dash, two digits. The module `re` finds the pieces of text that fit.

Use it for checking what someone typed, for pulling data out of messy text, and for replacing in a smart way.

Don't use it when a string method will do. `text.startswith("Mr")`, `text.replace(...)` and `text.split(",")` are easier to read. And don't use it for HTML, CSV or JSON. Those have their own modules, which know all the exceptions.

## The syntax

```syntax
import re

match = re.search(r"(\d+)-(\d+)", "seats 12-15")
if match:
    print(match.group(), match.group(1))
---
r"(\d+)-(\d+)" :: The pattern. The `r` in front makes sure that Python leaves the backslashes alone. Always write it.
re.search( :: Looks for the first place where the pattern fits.
if match: :: If nothing fits, you get `None`. So check first.
match.group() :: The whole piece that fits: `12-15`.
match.group(1) :: What's in the first pair of brackets: `12`.
```

### Which characters?

| Pattern | Fits |
|---|---|
| `a` | the letter a |
| `.` | any character, except a new line |
| `\d` | a digit |
| `\w` | a letter, a digit or `_` |
| `\s` | a space, tab or new line |
| `[aeiou]` | one of these |
| `[a-z]` | one from a to z |
| `[^,]` | anything but a comma |
| `cat\|dog` | cat or dog |

With a capital, it's the opposite: `\D` is anything but a digit.

### How many?

| Pattern | Means |
|---|---|
| `x*` | 0 or more |
| `x+` | 1 or more |
| `x?` | 0 or 1 |
| `x{3}` | exactly 3 |
| `x{2,4}` | 2 to 4 |
| `x*?`, `x+?` | as few as possible |

### Where?

| Pattern | Fits |
|---|---|
| `^` | the beginning of the text |
| `$` | the end |
| `\b` | the edge of a word |

A sign with a special meaning needs a backslash if you mean the sign itself: `\.` is a real dot, and `\$` a real dollar sign.

### What can you do with it?

| Function | Gives |
|---|---|
| `re.search(p, text)` | the first match, or `None` |
| `re.fullmatch(p, text)` | a match only if the **whole** text fits |
| `re.findall(p, text)` | a list of all the pieces |
| `re.finditer(p, text)` | all the match objects, one by one |
| `re.sub(p, new, text)` | the text, with everything replaced |
| `re.split(p, text)` | a list, cut where the pattern fits |

## See it happen

The pattern grows, one part at a time. The green cells are what fits so far.

```picture "Finding 12-15"
---
import re
text = "seat 12-15 b"
steps = []
for pattern in [r"\d", r"\d+", r"\d+-", r"\d+-\d", r"\d+-\d+"]:
    m = re.search(pattern, text)
    steps.append(row(list(text), title="pattern:  " + pattern, spots=False, wide=24, good=list(range(*m.span()))))
---
- `\d` is one digit. The first one is the 1.
- With a `+`, it takes as many digits as it can.
- After those, there must be a dash.
- And then another digit.
- As many as it can again. This is the whole match.
```

## Examples

### Find them all

```python "Prices in a text"
import re

text = "Tea 2.50, cake 18, and a pie for 12.75 euros."
print(re.findall(r"\d+\.\d+", text))
print(re.findall(r"\d+(?:\.\d+)?", text))
print(sum(float(price) for price in re.findall(r"\d+(?:\.\d+)?", text)))
```
```output
['2.50', '12.75']
['2.50', '18', '12.75']
33.25
```

The first pattern wants a dot, so it misses the cake. In the second one, the dot and what follows are optional. `(?:...)` is a group that only keeps things together, without being remembered. With ordinary brackets, `findall` would give only what's between the brackets.

### Take it apart

```python "Groups with names"
import re

line = "2026-12-24 ERROR disk full"
match = re.search(r"(?P<year>\d{4})-(?P<month>\d\d)-(?P<day>\d\d) (?P<level>\w+) (?P<text>.+)", line)

print(match["level"], "in month", int(match["month"]))
print(match.groupdict())
```
```output
ERROR in month 12
{'year': '2026', 'month': '12', 'day': '24', 'level': 'ERROR', 'text': 'disk full'}
```

`(?P<level>\w+)` is a group called `level`. In a long pattern, names are much clearer than numbers.

### Replace

```python "Hide, swap, and calculate"
import re

print(re.sub(r"\d", "#", "Card 4821, code 77"))
print(re.sub(r"(\w+), (\w+)", r"\2 \1", "Mora, Ana"))

def raise_price(match):
    return f"{float(match.group()) * 1.1:.2f}"

print(re.sub(r"\d+\.\d\d", raise_price, "tea 2.50, pie 12.00"))
```
```output
Card ####, code ##
Ana Mora
tea 2.75, pie 13.20
```

In the replacement, `\1` and `\2` are the groups. Instead of a text, you can also give a function. It gets each match, and returns what should be there.

### A realistic one: check a form

```python "Rules in one table"
import re

RULES = {
    "postcode": (r"\d{4} ?[A-Z]{2}", "four digits and two capitals"),
    "time": (r"([01]\d|2[0-3]):[0-5]\d", "from 00:00 to 23:59"),
    "username": (r"[a-z][a-z0-9_]{2,14}", "3 to 15 characters, starting with a letter"),
}

def problems(form):
    return [f"{field}: {text}" for field, (pattern, text) in RULES.items()
            if not re.fullmatch(pattern, form.get(field, ""))]

print(problems({"postcode": "1234 AB", "time": "23:59", "username": "ana_31"}))
print(problems({"postcode": "1234 ab", "time": "24:00", "username": "a"}))
```
```output
[]
['postcode: four digits and two capitals', 'time: from 00:00 to 23:59', 'username: 3 to 15 characters, starting with a letter']
```

For checking, use `fullmatch`. With `search`, `"xx1234 ABxx"` would be fine too, because it's in there somewhere.

> **Try this:** add a rule for a car's number plate in your country.

## Common mistakes

### It takes too much

```python wrong "From the first quote to the last"
import re

text = 'She said "yes" and then "no".'
print(re.findall(r'".*"', text))
```
```output
['"yes" and then "no"']
```

`*` and `+` are **greedy**: they take as much as they can. `.*` runs to the end of the line, and then goes back to the last quote. Put a `?` behind it, or say what may not be in there:

```python fixed "As little as possible"
import re

text = 'She said "yes" and then "no".'
print(re.findall(r'".*?"', text))
print(re.findall(r'"[^"]*"', text))
```
```output
['"yes"', '"no"']
['"yes"', '"no"']
```

### Forgetting that there may be no match

```python wrong "Nothing found"
import re

print(re.search(r"\d+", "no numbers here").group())
```
```output
Traceback (most recent call last):
  File "main.py", line 3, in <module>
    print(re.search(r"\d+", "no numbers here").group())
          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AttributeError: 'NoneType' object has no attribute 'group'
```

`search` gave `None`. Check it first. That's a good place for `:=`, which gives a name to a value in the middle of a line:

```python fixed "Check and use"
import re

if match := re.search(r"\d+", "no numbers here"):
    print(match.group())
else:
    print("no number")
```
```output
no number
```

### A dot that means anything

```python wrong "Is this a file name?"
import re

print(bool(re.fullmatch(r"\w+.txt", "notesXtxt")))
```
```output
True
```

`.` fits any character. A real dot is `\.`.

### A monster of a pattern

A pattern of a hundred characters is hard to read, and even harder to repair. Take the text apart in steps, or write the pattern over several lines with `re.VERBOSE`. Then spaces don't count, and you can add comments:

```python "With explanations"
import re

PRICE = re.compile(r"""
    (?P<currency>[$€£])   # the sign
    \s*
    (?P<amount>\d+(\.\d\d)?)   # with cents, or without
""", re.VERBOSE)

print(PRICE.search("Only € 12.50 today")["amount"])
```
```output
12.50
```

`re.compile` makes an object of the pattern, which you can use again and again.

## Exercises

::: exercise find-times "Find the times"
Write `times(text)`. It returns a list with all the times in the text, such as `9:30` and `18:05`: one or two digits, a colon, two digits.

```starter
import re

def times(text):
    return re.findall(r"", text)

print(times("From 9:30 to 18:05, lunch at 12."))
```
hint: One or two digits is `\d{1,2}`.
```solution
import re

def times(text):
    return re.findall(r"\b\d{1,2}:\d\d\b", text)

print(times("From 9:30 to 18:05, lunch at 12."))
```

```tests
# Two times
assert times("From 9:30 to 18:05, lunch at 12.") == ["9:30", "18:05"], f"I got {times('From 9:30 to 18:05, lunch at 12.')}."
# Nothing that looks a bit like it
assert times("ratio 3:1, page 12") == [], f"For 'ratio 3:1, page 12' I got {times('ratio 3:1, page 12')}."
```
```wrong
import re

def times(text):
    return re.findall(r"\d+:\d+", text)
```
:::

::: exercise clean-phone "Clean up phone numbers"
Write `clean(number)`. It removes everything that isn't a digit, but keeps a `+` at the very beginning. `clean("+31 (0)6-12 34")` gives `"+310612 34"` without the space, so `"+31061234"`.

```starter
import re

def clean(number):
    return number

print(clean("+31 (0)6-12 34"))
```
hint: `re.sub(r"\D", "", number)` removes everything that isn't a digit.
hint: Check for the plus separately: `number.strip().startswith("+")`.
```solution
import re

def clean(number):
    digits = re.sub(r"\D", "", number)
    return "+" + digits if number.strip().startswith("+") else digits

print(clean("+31 (0)6-12 34"))
```

```tests
# With a plus
assert clean("+31 (0)6-12 34") == "+31061234", f"I got {clean('+31 (0)6-12 34')!r}."
# Without one
assert clean("06 - 12.34") == "061234", f"I got {clean('06 - 12.34')!r}."
# A plus in the middle doesn't count
assert clean("12+34") == "1234", f"For '12+34' I got {clean('12+34')!r}."
```
```wrong
import re

def clean(number):
    return re.sub(r"[^\d+]", "", number)
```
:::

::: exercise swap-dates "From day-first to year-first"
Write `fix_dates(text)`. It changes every date such as `24/12/2026` in the text to `2026-12-24`. The day and the month can have one digit. In the new form, they always have two.

```starter
import re

def fix_dates(text):
    return text

print(fix_dates("From 1/2/2026 to 24/12/2026."))
```
hint: Three groups: `(\d{1,2})/(\d{1,2})/(\d{4})`.
hint: For the extra zero you need a function as the replacement. It gets a match, and `f"{int(day):02}"` gives two digits.
```solution
import re

def fix_dates(text):
    def turn(match):
        day, month, year = match.groups()
        return f"{year}-{int(month):02}-{int(day):02}"
    return re.sub(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b", turn, text)

print(fix_dates("From 1/2/2026 to 24/12/2026."))
```

```tests
# Two dates in a sentence
assert fix_dates("From 1/2/2026 to 24/12/2026.") == "From 2026-02-01 to 2026-12-24.", f"I got {fix_dates('From 1/2/2026 to 24/12/2026.')!r}."
# Other things with a slash stay
assert fix_dates("1/2 cup, 3/4/5") == "1/2 cup, 3/4/5", f"I got {fix_dates('1/2 cup, 3/4/5')!r}."
```
```wrong
import re

def fix_dates(text):
    return re.sub(r"(\d+)/(\d+)/(\d+)", r"\3-\2-\1", text)
```
:::

## Quiz

```quiz
? What does this print?
| import re
| print(re.findall(r"\d+", "a1b22c333"))
- `['1', '2', '2', '3', '3', '3']` :: That's what `\d` without the `+` gives.
+ `['1', '22', '333']` :: Each time, as many digits as possible.
- `[1, 22, 333]` :: You always get text.

? Which one checks that a text consists of **only** four digits?
- `re.search(r"\d{4}", text)` :: This also accepts `abc12345`.
+ `re.fullmatch(r"\d{4}", text)` :: The whole text has to fit.
- `re.findall(r"\d\d\d\d", text)` :: This gives pieces that are somewhere in the text.

? What does the `?` do in `".*?"`?
- It makes the quotes optional :: It's behind the `*`, not behind a quote.
+ It makes `.*` take as little as possible :: So it stops at the first closing quote.
- It stands for one character :: That's the dot.
```
