---
id: 4.3
title: Reading and writing text files
summary: Keep data after the program stops, and work with files that others made.
before: loops, strings and handling exceptions
related: 4.4, 4.5, 4.6, 4.7, 2.6, 6.7
source: GE093 | Python documentation | Python Software Foundation | tutorial, section 7.2, Reading and Writing Files | https://docs.python.org/3/tutorial/inputoutput.html#reading-and-writing-files
source: GE100 | Python for Everybody | Charles Severance | chapter 7, Files | https://www.py4e.com/html3/07-files
source: GE011 | Automate the Boring Stuff with Python | Al Sweigart | chapter 10, Reading and Writing Files | https://automatetheboringstuff.com/3e/chapter10.html
---

## What it is and when to use it

Variables disappear when a program ends. A file stays. So files are for everything that has to survive: notes, results, settings, logs. They're also how programs pass data to each other.

A **text file** holds plain text: `.txt`, `.csv`, `.md`, `.py`. You can open it in any editor. A Word document or a photo is something else, and needs special tools.

## The syntax

```syntax
with open("notes.txt", encoding="utf-8") as file:
    for line in file:
        print(line.rstrip("\n"))
---
open("notes.txt" :: Finds the file. A plain name means: in the folder where the program runs.
encoding="utf-8" :: How letters are stored. Always write it. [[4.5|Lesson 4.5]] explains why.
with :: Closes the file at the end of the block, even if there's an error.
as file :: The name for the open file.
for line in file: :: One line at a time, so even a huge file fits.
.rstrip("\n") :: Every line ends with an invisible newline character. This takes it off.
```

### Open it for what?

The second argument is the **mode**:

| Mode | What it does | If the file exists |
|---|---|---|
| `"r"` | read (this is the default) | opens it |
| `"w"` | write | **empties it first** |
| `"a"` | add to the end | keeps what's there |
| `"x"` | write a new file | stops with an error |

With `"r"`, a missing file is a `FileNotFoundError`. The other modes make the file.

### Read and write

| Code | What it does |
|---|---|
| `file.read()` | the whole file as one string |
| `for line in file` | line by line |
| `file.read().splitlines()` | a list of lines, without the newlines |
| `file.write(text)` | writes a string, without a newline |
| `print(text, file=file)` | writes it with a newline, like on the screen |

## Examples

The code boxes on this page have a folder of their own. You can make, read and delete files in it. Nothing on your computer changes.

```given shopping.txt "A shopping list"
milk
bread

apples
```

### Read a file

```python "Three ways"
with open("shopping.txt", encoding="utf-8") as file:
    text = file.read()
print(repr(text))

with open("shopping.txt", encoding="utf-8") as file:
    print(file.read().splitlines())

with open("shopping.txt", encoding="utf-8") as file:
    for line in file:
        if line.strip():
            print("-", line.strip())
```
```output
'milk\nbread\n\napples\n'
['milk', 'bread', '', 'apples']
- milk
- bread
- apples
```

`repr` makes the `\n` at the end of each line visible. The empty line in the file is only a `\n`.

### Write a file

```python "Make it, then look inside"
scores = {"Ana": 12, "Bo": 9}

with open("scores.txt", "w", encoding="utf-8") as file:
    for name, points in scores.items():
        file.write(f"{name} {points}\n")

with open("scores.txt", encoding="utf-8") as file:
    print(file.read(), end="")
```
```output
Ana 12
Bo 9
```

`write` doesn't add a newline by itself, so there's a `\n` in the string.

### Add to a file

```python "A small diary"
def note(text):
    with open("diary.txt", "a", encoding="utf-8") as file:
        file.write(text + "\n")

note("Monday: rain")
note("Tuesday: sun")

with open("diary.txt", encoding="utf-8") as file:
    print(file.read(), end="")
```
```output
Monday: rain
Tuesday: sun
```

With `"w"` instead of `"a"`, only Tuesday would be left.

### A realistic one: a program that remembers

```python "Best score so far"
def read_best():
    try:
        with open("best.txt", encoding="utf-8") as file:
            return int(file.read())
    except FileNotFoundError:
        return 0                   # the first time, there's no file yet

def save_if_better(score):
    best = read_best()
    if score > best:
        with open("best.txt", "w", encoding="utf-8") as file:
            file.write(str(score))
        print(f"{score}: a new record! It was {best}.")
    else:
        print(f"{score}: the record is still {best}.")

for score in [120, 90, 145]:
    save_if_better(score)
```
```output
120: a new record! It was 0.
90: the record is still 120.
145: a new record! It was 120.
```

On your own computer, the record is still there tomorrow.

> **Try this:** save the name of the player on a second line of the file, and read both.

## Common mistakes

### The file isn't where Python looks

```python wrong "It can't find it"
with open("shoping.txt", encoding="utf-8") as file:
    print(file.read())
```
```output
Traceback (most recent call last):
  File "main.py", line 1, in <module>
    with open("shoping.txt", encoding="utf-8") as file:
         ~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
FileNotFoundError: [Errno 2] No such file or directory: 'shoping.txt'
```

Either the name is wrong, or the file is in another folder. A plain name is looked up in the folder where you **started** the program, which isn't always the folder of the `.py` file. This shows you where that is:

```still "Where am I?"
from pathlib import Path
print(Path.cwd())
```

### Emptying a file by accident

```python wrong "It's gone"
with open("shopping.txt", "w", encoding="utf-8") as file:
    pass

with open("shopping.txt", encoding="utf-8") as file:
    print(repr(file.read()))
```
```output
''
```

`"w"` empties the file as soon as it's opened, before you write anything. To add something, use `"a"`. To be sure that you never overwrite a file, use `"x"`.

### Reading twice

```python wrong "The second time there's nothing"
with open("shopping.txt", encoding="utf-8") as file:
    print(len(file.read()))
    print(len(file.read()))
```
```output
19
0
```

Python remembers how far it has read. After the first `read`, it's at the end. Keep the text in a variable:

```python fixed "Read once, use it twice"
with open("shopping.txt", encoding="utf-8") as file:
    text = file.read()
print(len(text))
print(len(text))
```
```output
19
19
```

### Double empty lines

```python wrong "Two newlines"
with open("shopping.txt", encoding="utf-8") as file:
    for line in file:
        print(line)
```
```output
milk

bread



apples
```

The line ends with a newline, and `print` adds another one. Take the first one off with `line.rstrip("\n")`.

## Exercises

::: exercise count-lines "How many lines aren't empty?"
Write `count_lines(name)`. It returns how many lines in the file have something on them. For `shopping.txt`, that's 3.

```starter
def count_lines(name):
    return 0

print(count_lines("shopping.txt"))
```
hint: Open the file with `with open(name, encoding="utf-8") as file:` and loop over it.
hint: An empty line isn't really empty: it's `"\n"`. `line.strip()` makes it empty.
```solution
def count_lines(name):
    count = 0
    with open(name, encoding="utf-8") as file:
        for line in file:
            if line.strip():
                count += 1
    return count

print(count_lines("shopping.txt"))
```

```tests
# The shopping list has 3
assert count_lines("shopping.txt") == 3, f"I got {count_lines('shopping.txt')}."
# It works for another file
with open("_other.txt", "w", encoding="utf-8") as _file:
    _file.write("a\n\n   \nb")
assert count_lines("_other.txt") == 2, f"For a file with the lines 'a', '', '   ' and 'b' I got {count_lines('_other.txt')}."
```
```wrong
def count_lines(name):
    with open(name, encoding="utf-8") as file:
        return len([line for line in file if line != "\n"])
```
:::

::: exercise save-list "Save a list"
Write `save(name, items)`. It writes the items to a file, one per line. If the file exists already, the new list replaces the old one.

```starter
def save(name, items):
    pass

save("drinks.txt", ["tea", "coffee"])
with open("drinks.txt", encoding="utf-8") as file:
    print(file.read())
```
hint: Open it with mode `"w"`.
hint: Write `item + "\n"` for each item.
```solution
def save(name, items):
    with open(name, "w", encoding="utf-8") as file:
        for item in items:
            file.write(item + "\n")

save("drinks.txt", ["tea", "coffee"])
with open("drinks.txt", encoding="utf-8") as file:
    print(file.read())
```

```tests
# The file has one item per line
save("_a.txt", ["tea", "coffee"])
with open("_a.txt", encoding="utf-8") as _file:
    _text = _file.read()
assert _text.splitlines() == ["tea", "coffee"], f"The file holds {_text!r}."
# Saving again replaces the old list
save("_a.txt", ["milk"])
with open("_a.txt", encoding="utf-8") as _file:
    _text = _file.read()
assert _text.splitlines() == ["milk"], f"After saving a second list, the file holds {_text!r}."
```
```wrong
def save(name, items):
    with open(name, "a", encoding="utf-8") as file:
        for item in items:
            file.write(item + "\n")
```
:::

::: exercise clean-copy "A clean copy"
Write `clean_copy(source, target)`. It reads the file `source` and writes a new file `target` in which the empty lines are gone, and every line starts with a number: `1. milk`.

```starter
def clean_copy(source, target):
    pass

clean_copy("shopping.txt", "clean.txt")
```
hint: First read all the lines into a list. Then open the second file.
hint: `enumerate(lines, start=1)` numbers them.
```solution
def clean_copy(source, target):
    with open(source, encoding="utf-8") as file:
        lines = [line.strip() for line in file if line.strip()]
    with open(target, "w", encoding="utf-8") as file:
        for number, line in enumerate(lines, start=1):
            file.write(f"{number}. {line}\n")

clean_copy("shopping.txt", "clean.txt")
with open("clean.txt", encoding="utf-8") as file:
    print(file.read())
```

```tests
# The new file has three numbered lines
clean_copy("shopping.txt", "_clean.txt")
with open("_clean.txt", encoding="utf-8") as _file:
    _lines = _file.read().splitlines()
assert _lines == ["1. milk", "2. bread", "3. apples"], f"The new file has these lines: {_lines}"
# The old file didn't change
with open("shopping.txt", encoding="utf-8") as _file:
    assert _file.read() == "milk\nbread\n\napples\n", "Leave the first file as it was."
```
```wrong
def clean_copy(source, target):
    with open(source, encoding="utf-8") as file:
        lines = file.read().splitlines()
    with open(target, "w", encoding="utf-8") as file:
        for number, line in enumerate(lines, start=1):
            if line:
                file.write(f"{number}. {line}\n")
```
:::

## Quiz

```quiz
? What does this print?
| with open("a.txt", "w", encoding="utf-8") as f:
|     f.write("one")
|     f.write("two")
| with open("a.txt", encoding="utf-8") as f:
|     print(f.read())
- `one` and then `two` :: `write` doesn't put anything on a new line.
+ `onetwo` :: Without a `\n`, everything is on one line.
- `two` :: Only opening the file with `"w"` empties it, not every `write`.

? You want to add one line to a log file that already exists. Which mode?
- `"w"` :: That empties the file first.
+ `"a"` :: Append: it's written at the end.
- `"x"` :: That's only for a file that doesn't exist yet.

? What does `with` do for a file?
- It checks if the file exists :: If it doesn't, you get an error.
+ It closes the file at the end of the block, even after an error :: So nothing stays unsaved or locked.
- It makes reading faster :: It's about tidying up.
```
