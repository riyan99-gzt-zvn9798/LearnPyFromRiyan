---
id: 1.8
title: String methods
summary: Clean up, search, replace and split text with the tools that every string has built in.
before: strings, indexing and slicing (lessons 1.6 and 1.7)
related: 1.6, 1.7, 1.9, 7.1, syntax/strings
source: GE011 | Automate the Boring Stuff with Python, 3rd edition | Al Sweigart | chapter 8, Strings and Text Editing | https://automatetheboringstuff.com/3e/chapter8.html
source: GE142 | Think Python, 3rd edition | Allen B. Downey | chapter 8, Strings and regular expressions, up to the section on string methods | https://allendowney.github.io/ThinkPython/chap08.html
source: GE054 | Introduction to Python Programming | OpenStax | section 8.3, Searching and testing strings | https://openstax.org/books/introduction-python-programming/pages/8-3-searching-testing-strings
source: GE054 | Introduction to Python Programming | OpenStax | section 8.5, Splitting and joining strings | https://openstax.org/books/introduction-python-programming/pages/8-5-splitting-joining-strings
source: GE130 | The Coder's Apprentice | Pieter Spronck | chapter 10, Strings | http://www.spronck.net/pythonbook/
source: GE093 | Python documentation | Python Software Foundation | String methods | https://docs.python.org/3/library/stdtypes.html#string-methods
---

## What it is and when to use it

Every string comes with a set of tools. They're called **methods**: functions that belong to a value. You write the string, a dot, and the name of the method, as in `name.upper()`.

You'll need them whenever text comes from somewhere else, because people and files are messy:

- someone types `"  ANA@Example.com "` and you want a clean email address
- you want to know if a word is in a text, and where
- a line holds several pieces of information, and you need them apart

One rule covers them all: **a method never changes the string**. It gives you a new one, and the old one stays as it was.

## The syntax

### Call a method

```syntax
clean = name.strip()
---
clean :: A name for the result. Without it, the result is lost.
name :: The string to work on.
.strip :: The method. The dot connects it to the string.
() :: Runs the method. Any extra information goes between these brackets.
```

### Change how it looks

```values "Capitals and spaces"
name = "  ana de Silva "
---
name.strip() :: 'ana de Silva' :: removes spaces and new lines at both ends
name.upper() :: '  ANA DE SILVA ' :: all capitals
name.lower() :: '  ana de silva ' :: all small letters
name.title() :: '  Ana De Silva ' :: a capital for every word
"ana de Silva".capitalize() :: 'Ana de silva' :: one capital, at the start
```

`lstrip` and `rstrip` clean only the left or the right end.

### Search and replace

```values "Finding and replacing"
text = "red bus, red car"
---
text.replace("red", "blue") :: 'blue bus, blue car' :: replaces every match
text.replace("red", "blue", 1) :: 'blue bus, red car' :: only the first
text.count("red") :: 2 :: how often it appears
text.find("car") :: 13 :: the position where it starts
text.find("van") :: -1 :: not found
"car" in text :: True :: is it in there?
text.startswith("red") :: True :: does it begin like this?
text.endswith("bus") :: False :: does it end like this?
"0457".isdecimal() :: True :: are there only digits?
```

`True` and `False` are Python's words for yes and no. They get a lesson of their own, [[1.11|1.11]]. `in` isn't a method but an operator, like `+`.

### Take apart and put together

```values "Splitting, joining and trimming"
"one two  three".split() :: ['one', 'two', 'three'] :: splits at spaces
"10:45:30".split(":") :: ['10', '45', '30'] :: splits at the text you give
"-".join(["10", "45"]) :: '10-45' :: glues pieces together
"photo.jpg".removesuffix(".jpg") :: 'photo' :: takes this off the end
"www.site.org".removeprefix("www.") :: 'site.org' :: takes this off the start
```

`split` gives you a **list**: several values in square brackets. Lists come in module 3. For now it's enough to give each piece a name, as in the third example below.

## Examples

### Clean up what someone typed

```python "Spaces and capitals don't matter any more"
typed = "  Ana@Example.COM "
email = typed.strip().lower()

print(email)
print("Before:", len(typed), "characters")
print("After:", len(email), "characters")
```
```output
ana@example.com
Before: 18 characters
After: 15 characters
```

You can put one method after another. Python works from left to right: `strip` gives a new string, and `lower` works on that one. This is called **chaining**.

### Replace a word

```python "The original stays the same"
rule = "No dogs on the grass. No dogs in the pond."
new_rule = rule.replace("dogs", "football")

print(new_rule)
print(rule)
print("Number of dogs:", rule.count("dogs"))
```
```output
No football on the grass. No football in the pond.
No dogs on the grass. No dogs in the pond.
Number of dogs: 2
```

### Split a line into parts

```python "Three values from one line"
line = "Okafor, Mina, 18 Harbour Lane"
last, first, street = line.split(", ")

print("Name:", first, last)
print("Street:", street)
```
```output
Name: Mina Okafor
Street: 18 Harbour Lane
```

There are three pieces, so there must be three names on the left. With one more comma in the line, Python would stop with a `ValueError`.

### Find a place to cut

```python "Everything before and after the first dash"
flight = "KL-1023-AMS"
dash = flight.find("-")

print("The dash is at", dash)
print("Airline:", flight[:dash])
print("The rest:", flight[dash + 1:])
```
```output
The dash is at 2
Airline: KL
The rest: 1023-AMS
```

`find` gives a position, and a slice uses it. This works when the parts don't have a fixed length, so you can't count the positions in advance.

### A realistic one: a web address from a title

```python "Make a page name out of a title"
title = "  Summer Sale: Shoes & Bags  "

address = title.strip().lower()
address = address.replace(":", "")
address = address.replace("&", "and")
address = address.replace(" ", "-")

print("example.com/" + address)
```
```output
example.com/summer-sale-shoes-and-bags
```

Each line takes the result of the one before it and improves one thing. That's easier to read, and easier to correct, than one long chain.

> **Try this:** use the title `50% Off: Hats`. Which extra line do you need?

## Common mistakes

### Not keeping the result

```python wrong "Nothing seems to happen"
name = "ana"
name.upper()
print(name)
```
```output
ana
```

`upper` made a new string, but nobody gave it a name, so it's gone. Give the result a name. It can be the old one:

```python fixed "Keep the new string"
name = "ana"
name = name.upper()
print(name)
```
```output
ANA
```

### Leaving out the brackets

```python wrong "This is the method itself, not its result"
name = "ana"
shout = name.upper
print(shout + "!")
```
```output
Traceback (most recent call last):
  File "main.py", line 3, in <module>
    print(shout + "!")
          ~~~~~~^~~~~
TypeError: unsupported operand type(s) for +: 'builtin_function_or_method' and 'str'
```

Without brackets the method doesn't run. The message says that `+` can't join a method to a string.

```python fixed "Brackets make it run"
name = "ana"
shout = name.upper()
print(shout + "!")
```
```output
ANA!
```

### Expecting strip to remove a word

```python wrong "Too much is gone"
file = "map.pdf"
print(file.strip(".pdf"))
```
```output
ma
```

`strip(".pdf")` doesn't look for the ending `.pdf`. It removes the characters `.`, `p`, `d` and `f` from both ends, in any order, until it meets another one. So the `p` of `map` went too. Use `removesuffix`:

```python fixed "Only the ending"
file = "map.pdf"
print(file.removesuffix(".pdf"))
```
```output
map
```

### Forgetting that find can fail

```python wrong "There's no @ in this address"
email = "ana.example.com"
at = email.find("@")
print("Name:", email[:at])
```
```output
Name: ana.example.co
```

When there's nothing to find, `find` gives -1. As a position that means "the last character", so the slice quietly gives a wrong answer. Check first:

```python fixed "Look before you cut"
email = "ana.example.com"
print("Has an @:", "@" in email)
print("Position:", email.find("@"))
```
```output
Has an @: False
Position: -1
```

In module 2 you'll learn how to make a program do something different when the answer is no.

### Forgetting about capitals

```python wrong "Python and python are different"
text = "Python is fun. I like python."
print(text.count("python"))
```
```output
1
```

Searching is exact, so a capital counts as a different letter. Make everything small first:

```python fixed "Count in small letters"
text = "Python is fun. I like python."
print(text.lower().count("python"))
```
```output
2
```

## Exercises

::: exercise tidy-name "Tidy up a name"
Make a string called `name` from `typed`, without the spaces around it and with a capital for each word: `Mina Okafor`.

```starter
typed = "   mina OKAFOR "

name = typed

print(name)
```
hint: You need two methods. One takes off the spaces and the other changes the capitals.
hint: Chain them: `typed.strip()` and then `.title()`.
```solution
typed = "   mina OKAFOR "

name = typed.strip().title()

print(name)
```
The order makes no difference here. `title` isn't perfect: it would turn `o'neill's` into `O'Neill'S`.

```tests
# `name` is `Mina Okafor`
assert name == "Mina Okafor", f"`name` is `{name}`, with a length of {len(name)}."
# It works for other names
_other = _with('"   mina OKAFOR "', '" cy LEE"')["name"]
assert _other == "Cy Lee", f"For ` cy LEE` I got `{_other}`."
```
```wrong
typed = "   mina OKAFOR "
name = typed.title()
```
:::

::: exercise turn-round "Last name first"
A list from the office has names like `Okafor, Mina`. Turn that into `Mina Okafor`, and call it `full`.

```starter
entry = "Okafor, Mina"

full = entry

print(full)
```
hint: Split the text at the comma and the space. You get two pieces.
hint: Give both pieces a name in one line: `last, first = entry.split(", ")`.
```solution
entry = "Okafor, Mina"

last, first = entry.split(", ")
full = first + " " + last

print(full)
```
If you split only at `","`, the first name keeps a space at the front. `strip` would take it off.

```tests
# `full` is `Mina Okafor`
assert full == "Mina Okafor", f"`full` is `{full}`."
# It works for other names
_other = _with("Okafor, Mina", "Lee, Cy")["full"]
assert _other == "Cy Lee", f"For `Lee, Cy` I got `{_other}`."
```
```wrong
entry = "Okafor, Mina"
last, first = entry.split(",")
full = first + " " + last
```
:::

::: exercise mail "Two parts of an email address"
Split the address into `user`, the part before the `@`, and `site`, the part after it.

```starter
email = "ana@example.com"

user = ""
site = ""

print("User:", user)
print("Site:", site)
```
hint: There are two ways: find the position of the `@` and cut there, or split at it.
hint: With `split`, you can write `user, site = ...` in one line.
```solution
email = "ana@example.com"

user, site = email.split("@")

print("User:", user)
print("Site:", site)
```
With `find` it takes three lines: `at = email.find("@")`, then `user = email[:at]`, then `site = email[at + 1:]`.

```tests
# `user` is `ana`
assert user == "ana", f"`user` is `{user}`."
# `site` is `example.com`
assert site == "example.com", f"`site` is `{site}`."
# It works for a longer name
_other = _with("ana@example.com", "mina.okafor@mail.org")
assert (_other["user"], _other["site"]) == ("mina.okafor", "mail.org"), f"For `mina.okafor@mail.org` I got `{_other['user']}` and `{_other['site']}`."
```
```wrong
email = "ana@example.com"
user = email[:3]
site = email[4:]
```
:::

::: exercise file-name "A safe file name"
Turn the title into a file name: no spaces around it, small letters, `_` in place of each space, no question mark, and `.txt` at the end. The result should be `where_is_my_bike.txt`.

```starter
title = " Where is my Bike? "

file = title

print(file)
```
hint: Do it in steps, and keep the result each time.
hint: To remove a character, replace it with an empty string: `replace("?", "")`.
hint: Take the spaces off the ends before you replace the others.
```solution
title = " Where is my Bike? "

file = title.strip().lower()
file = file.replace("?", "")
file = file.replace(" ", "_")
file = file + ".txt"

print(file)
```
The order matters: if you replace the spaces before `strip`, you get an underscore at both ends.

```tests
# `file` is `where_is_my_bike.txt`
assert file == "where_is_my_bike.txt", f"`file` is `{file}`."
# It works for another title
_other = _with(" Where is my Bike? ", "Who Called?")["file"]
assert _other == "who_called.txt", f"For `Who Called?` I got `{_other}`."
```
```wrong
title = " Where is my Bike? "
file = title.lower().replace("?", "").replace(" ", "_") + ".txt"
```
:::

## Quiz

```quiz
? What does this print?
| word = "tea"
| word.upper()
| print(word)
+ `tea` :: `upper` gives a new string, and this program doesn't keep it.
- `TEA` :: For that, the second line would have to be `word = word.upper()`.
- `Tea` :: `upper` changes every letter, and `word` isn't changed at all.

? What does this print?
| print(" a b ".strip())
- `ab` :: `strip` only works on the two ends. The space in the middle stays.
+ `a b` :: The spaces at both ends are gone, and the one in the middle isn't.
- `" a b "` :: The quotes only mark the text in the code, and the spaces at the ends are gone.

? What does this print?
| print("cocoa".replace("co", "t"))
- `tcoa` :: Without a number as third argument, every match is replaced.
+ `tta` :: Both times that `co` appears, it becomes `t`.
- `totoa` :: The `o` goes as well, because `co` is replaced as a whole.

? What does this print?
| print("window".find("d"))
- `4` :: Counting starts at 0, so the `d` is at position 3.
+ `3` :: `w`, `i` and `n` come before it.
- `True` :: `find` gives a position. `"d" in "window"` gives `True`.

? A line says `"12;40;7"`. How do you get the three parts?
- `line.split()` :: This splits at spaces, and there aren't any.
+ `line.split(";")` :: It cuts at every semicolon and gives you three strings.
- `line.strip(";")` :: This only removes semicolons at the two ends.
```
