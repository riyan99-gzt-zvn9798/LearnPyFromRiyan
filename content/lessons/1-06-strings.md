---
id: 1.6
title: Strings
summary: Write text in Python, with quotes, line breaks and special characters, and join or repeat it.
before: variables and numbers (lessons 1.4 and 1.5)
related: 1.7, 1.8, 1.9, syntax/strings
source: GE142 | Think Python, 3rd edition | Allen B. Downey | chapter 1, Programming as a way of thinking | https://allendowney.github.io/ThinkPython/chap01.html
source: GE011 | Automate the Boring Stuff with Python, 3rd edition | Al Sweigart | chapter 8, Strings and Text Editing | https://automatetheboringstuff.com/3e/chapter8.html
source: GE054 | Introduction to Python Programming | OpenStax | section 1.4, String basics | https://openstax.org/books/introduction-python-programming/pages/1-4-string-basics
source: GE054 | Introduction to Python Programming | OpenStax | section 3.1, Strings revisited | https://openstax.org/books/introduction-python-programming/pages/3-1-strings-revisited
source: GE130 | The Coder's Apprentice | Pieter Spronck | chapter 10, Strings | http://www.spronck.net/pythonbook/
source: GE093 | Python documentation | Python Software Foundation | An informal introduction to Python, the section on text | https://docs.python.org/3/tutorial/introduction.html#text
---

## What it is and when to use it

A **string** is a piece of text: a name, a sentence, a web address, a whole letter. It's called that because it's a string of characters, one after another. A character can be a letter, a digit, a space, a comma or an emoji. Python's name for the type is `str`.

You mark the beginning and the end of a string with quotes. Everything between them is text, and Python doesn't try to understand it.

You'll use strings for anything people read or type. Things that look like numbers can be strings as well. A phone number or a postcode is text: you never do sums with it, and a zero at the front matters.

## The syntax

### Three kinds of quotes

```syntax
city = "Lima"
street = 'Harbour Lane'
note = """Ring twice.
Then wait."""
---
"Lima" :: Double quotes. This course uses them nearly everywhere.
'Harbour Lane' :: Single quotes mean exactly the same. Start and end with the same kind.
"""Ring twice. :: Three quotes in a row let the text run over several lines.
```

### Characters you can't just type

A backslash (`\`) gives the next character a special meaning. The two together are called an **escape sequence**, and they count as one character.

| You write | You get |
|---|---|
| `\n` | a new line |
| `\t` | a tab |
| `\"` | a double quote inside double quotes |
| `\'` | a single quote inside single quotes |
| `\\` | one backslash |

### Join, repeat and count

```values "What you can do with strings"
"sun" + "flower" :: 'sunflower' :: joins two strings
"ha" * 3 :: 'hahaha' :: repeats a string
len("sunflower") :: 9 :: counts the characters
len("") :: 0 :: an empty string has none
```

`+` and `*` do something different for strings than for numbers. Python looks at the type of the values to decide which it should be.

## Examples

### Quotes inside a string

```python "Pick the quotes you don't need inside"
print("It's raining.")
print('The sign says "Closed".')
print("The sign says \"It's closed\".")
```
```output
It's raining.
The sign says "Closed".
The sign says "It's closed".
```

If the text has an apostrophe, put double quotes round it. If it has double quotes, use single ones. If it has both, put a backslash before the quotes that would end the string too early.

### Joining strings

```python "Build a full name"
first = "Mina"
last = "Okafor"

joined = first + last
full = first + " " + last

print(joined)
print(full)
print(full, "has", len(full), "characters")
```
```output
MinaOkafor
Mina Okafor
Mina Okafor has 11 characters
```

`+` puts nothing between the two parts, so you have to add the space yourself. The space counts as a character too.

### Repeating strings

```python "Lines and patterns"
print("-" * 20)
print("=-" * 10)
print("Go " * 3 + "team!")
```
```output
--------------------
=-=-=-=-=-=-=-=-=-=-
Go Go Go team!
```

As with numbers, `*` comes before `+`.

### Several lines in one string

```python "Two ways to start a new line"
print("Bread\nMilk\nEggs")
print()
print("""Dear guest,

The pool closes at 21.
    Reception""")
```
```output
Bread
Milk
Eggs

Dear guest,

The pool closes at 21.
    Reception
```

`\n` is handy for a short text. Between triple quotes you type the text as it should look, with its empty lines and spaces.

### A realistic one: a title with a border that fits

```python "The border is as long as the title"
title = "Summer timetable"
line = "=" * len(title)

print(line)
print(title)
print(line)
print("Mon\t09:00")
print("Tue\t13:30")
```
```output
================
Summer timetable
================
Mon	09:00
Tue	13:30
```

`len` works out how many `=` signs are needed, so the border is right for any title. `\t` jumps to the next column, which lines up the times.

> **Try this:** change the title to something longer. Then put a space and a `|` on both sides of it, and make the border fit again.

## Common mistakes

### An apostrophe that ends the string

```python wrong "Python thinks the text stops after It"
print('It's raining.')
```
```output
  File "main.py", line 1
    print('It's raining.')
                        ^
SyntaxError: unterminated string literal (detected at line 1)
```

For Python, the string is `'It'`. What comes after makes no sense to it. Use double quotes round the text:

```python fixed "Double quotes outside"
print("It's raining.")
```
```output
It's raining.
```

### Adding numbers that are really text

```python wrong "5 plus 3 is not 53"
apples = "5"
pears = "3"
print(apples + pears)
```
```output
53
```

With quotes these are strings, and `+` joins them. Take the quotes away to get numbers. Lesson [[1.10|1.10]] shows how to turn text into a number when you didn't type it yourself.

```python fixed "Now they are numbers"
apples = 5
pears = 3
print(apples + pears)
```
```output
8
```

### Joining text and a number with +

```python wrong "Python won't guess what you mean"
seats = 12
print("Seats left: " + seats)
```
```output
Traceback (most recent call last):
  File "main.py", line 2, in <module>
    print("Seats left: " + seats)
          ~~~~~~~~~~~~~~~^~~~~~~
TypeError: can only concatenate str (not "int") to str
```

`+` needs two strings or two numbers. Python refuses to mix them, because it can't know if you want to join or to add. In `print` a comma does the job:

```python fixed "A comma instead of +"
seats = 12
print("Seats left:", seats)
```
```output
Seats left: 12
```

[[1.9|F-strings]] are an even better way to mix text and numbers.

### Backslashes in a Windows path

```python wrong "The path falls apart"
print("C:\new\table.txt")
```
```output
C:
ew	able.txt
```

`\n` became a new line and `\t` became a tab. Put an `r` in front of the string, for "raw", and every backslash stays a backslash:

```python fixed "A raw string"
print(r"C:\new\table.txt")
```
```output
C:\new\table.txt
```

Doubling them works too: `"C:\\new\\table.txt"`.

### Quotes copied from a web page or a document

```python wrong "These quotes are curly"
print(“Welcome”)
```
```output
  File "main.py", line 1
    print(“Welcome”)
          ^
SyntaxError: invalid character '“' (U+201C)
```

Word processors turn straight quotes into curly ones. They look nice, but Python doesn't accept them. Type the quotes again in your editor:

```python fixed "Straight quotes"
print("Welcome")
```
```output
Welcome
```

## Exercises

::: exercise speech "What did she say?"
Print this sentence, exactly as it is: `She said "wait", but it's too late.`

```starter
sentence = ""
print(sentence)
```
hint: The sentence has both kinds of quotes in it, so one kind needs a backslash.
hint: With double quotes round the sentence, write `\"` for the two double quotes inside.
```solution
sentence = "She said \"wait\", but it's too late."
print(sentence)
```
`'She said "wait", but it\'s too late.'` is just as good. So are triple quotes, which let you use both kinds inside.

```tests
# The sentence is exactly right
assert sentence == "She said \"wait\", but it's too late.", f"I got `{sentence}`."
# It's printed
assert _output.strip() == sentence, "Print the sentence."
```
```wrong
sentence = 'She said "wait", but its too late.'
print(sentence)
```
:::

::: exercise address "Join the parts"
Use `+` to make one string called `address` from the three variables. It should be `18 Harbour Lane, Westport`.

```starter
number = "18"
street = "Harbour Lane"
town = "Westport"

address = number + street + town

print(address)
```
hint: Run it. What's missing between the parts?
hint: The missing pieces are strings as well: `" "` and `", "`.
```solution
number = "18"
street = "Harbour Lane"
town = "Westport"

address = number + " " + street + ", " + town

print(address)
```
`number` can be joined because it's a string. With `18` and no quotes, you'd get a `TypeError`.

```tests
# `address` is `18 Harbour Lane, Westport`
assert address == "18 Harbour Lane, Westport", f"`address` is `{address}`."
# It uses the variables
_other = _with('"Westport"', '"Lima"')["address"]
assert _other == "18 Harbour Lane, Lima", f"With another town I got `{_other}`."
```
```wrong
number = "18"
street = "Harbour Lane"
town = "Westport"
address = "18 Harbour Lane, Westport"
print(address)
```
:::

::: exercise underline "Underline a title"
Make a string called `line` with exactly as many dashes as there are characters in `title`.

```starter
title = "Lost and found"
line = "---"

print(title)
print(line)
```
hint: You need two things: the length of the title, and a way to repeat a dash.
hint: `len(title)` is a number, so you can multiply a string by it.
```solution
title = "Lost and found"
line = "-" * len(title)

print(title)
print(line)
```
Because the length comes from the title, the line always fits.

```tests
# The line has 14 dashes
assert line == "-" * 14, f"`line` is `{line}`, with a length of {len(line)}."
# It fits another title too
_other = _with('"Lost and found"', '"Tea"')["line"]
assert _other == "---", f"For the title Tea I got `{_other}`."
```
```wrong
title = "Lost and found"
line = "--------------"
```
:::

::: exercise list "A list in one string"
Make one string called `text` that shows these three lines when you print it. Use only one pair of quotes, and don't use triple quotes.

- `To do:`
- `1. Post the letter`
- `2. Call Ben`

```starter
text = "To do: 1. Post the letter 2. Call Ben"
print(text)
```
hint: Which two characters start a new line inside a string?
hint: Put `\n` where each new line should start, with no space before or after it.
```solution
text = "To do:\n1. Post the letter\n2. Call Ben"
print(text)
```
A space after `\n` would appear at the start of the next line.

```tests
# It shows the three lines
assert text.split("\n") == ["To do:", "1. Post the letter", "2. Call Ben"], f"It shows `{' / '.join(text.splitlines())}`."
# It's written as one string without triple quotes
assert '"""' not in _source and "'''" not in _source, "Use `\\n` for this one."
```
```wrong
text = "To do: \n 1. Post the letter \n 2. Call Ben"
print(text)
```
:::

## Quiz

```quiz
? What does this print?
| print("4" + "2")
- `6` :: They're strings, because of the quotes. `+` joins strings.
+ `42` :: The two strings are joined, with nothing in between.
- `4 2` :: `+` never adds a space. The comma in `print` does.

? What does this print?
| print(len("a b\n"))
+ `4` :: The letters, the space and the new line. `\n` counts as one character.
- `5` :: `\n` takes two keys to type, but it's one character.
- `2` :: Spaces and new lines count as characters too.

? What does this print?
| print("ab" * 2 + "c")
+ `ababc` :: First the string is repeated, then the `c` is added.
- `abcabc` :: That would be `("ab" + "c") * 2`.
- `ab2c` :: `*` with a string and a number repeats the string.

? Which line prints `Don't panic` without an error?
- `print('Don't panic')` :: The apostrophe ends the string after `Don`.
+ `print("Don't panic")` :: With double quotes outside, the apostrophe is just another character.
- `print(Don't panic)` :: Text always needs quotes round it.

? You store a phone number that starts with a zero. Which type should you use?
- `int` :: Python doesn't even accept `0612` as a whole number, and you'd lose the zero.
- `float` :: A phone number isn't a measurement.
+ `str` :: You never do sums with a phone number, and as text it keeps its zero.
```
