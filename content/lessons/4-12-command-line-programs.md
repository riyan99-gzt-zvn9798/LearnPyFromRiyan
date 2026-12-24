---
id: 4.12
title: Command-line programs
summary: Make tools that take options, explain themselves, and work together with others.
before: writing your own modules (lesson 4.8) and the terminal (lesson 1.2)
related: 1.2, 4.4, 4.8, 4.11, 7.7
source: GE120 | Research Software Engineering with Python | Damien Irving and others | chapter 5, Building Command-Line Tools with Python | https://third-bit.com/py-rse/scripting.html
source: GE093 | Python documentation | Python Software Foundation | Argparse tutorial | https://docs.python.org/3/howto/argparse.html
source: GE011 | Automate the Boring Stuff with Python | Al Sweigart | chapter 12, Designing and Deploying Command Line Programs | https://automatetheboringstuff.com/3e/chapter12.html
---

## What it is and when to use it

A command-line program gets its instructions right behind its name: `python resize.py photo.jpg --width 800`. It doesn't ask questions while it runs. That's an advantage: you can repeat it with one key, use it in a script, or let the computer run it every night.

You'd make one for tools that you or your colleagues use often: rename files, make a report, convert data.

## The syntax

### The simple way: `sys.argv`

`sys.argv` is a list with the words of the command. The first is the name of the program.

```still "python add.py 3 4"
import sys

print(sys.argv)          # ['add.py', '3', '4']
```

They're all strings. For one or two words, this is enough.

### The good way: `argparse`

```syntax
import argparse

parser = argparse.ArgumentParser(description="Greet someone.")
parser.add_argument("name", help="who to greet")
parser.add_argument("-n", "--times", type=int, default=1, help="how often")
parser.add_argument("--loud", action="store_true", help="use capitals")
args = parser.parse_args()
---
argparse.ArgumentParser :: Reads the command for you. The description is shown in the help.
"name" :: No dashes, so it's required. You type it in its place. The result is in `args.name`.
"-n", "--times" :: Dashes, so it's an option. You can type the short one or the long one.
type=int :: Makes a number of it, or gives a clear error.
default=1 :: The value if someone leaves it out.
action="store_true" :: A switch: `True` if it's there, `False` if not.
parser.parse_args() :: Reads `sys.argv`, and gives you an object with all the answers.
```

You get `--help` for free, and good error messages too.

### Exit codes

Every program ends with a number: 0 for "all went well", and anything else for "something went wrong". Other programs look at it. `sys.exit("text")` prints the text as an error and ends with 1.

## Examples

### A complete program

```local greet.py "Save it as greet.py"
"""Greet someone from the command line."""
import argparse


def greeting(name, times, loud):
    text = f"Hello, {name}!"
    if loud:
        text = text.upper()
    return "\n".join([text] * times)


def main():
    parser = argparse.ArgumentParser(description="Greet someone.")
    parser.add_argument("name", help="who to greet")
    parser.add_argument("-n", "--times", type=int, default=1, help="how often")
    parser.add_argument("--loud", action="store_true", help="use capitals")
    args = parser.parse_args()
    print(greeting(args.name, args.times, args.loud))


if __name__ == "__main__":
    main()
```
```output
usage: greet.py [-h] [-n TIMES] [--loud] name
greet.py: error: the following arguments are required: name
```

Without a name, it can't do anything, and it says so. This is how you use it:

```terminal "Try it"
$ python greet.py Ana
Hello, Ana!
$ python greet.py Ana --loud -n 2
HELLO, ANA!
HELLO, ANA!
$ python greet.py --help
usage: greet.py [-h] [-n TIMES] [--loud] name

Greet someone.

positional arguments:
  name               who to greet

options:
  -h, --help         show this help message and exit
  -n, --times TIMES  how often
  --loud             use capitals
$ python greet.py Ana -n many
usage: greet.py [-h] [-n TIMES] [--loud] name
greet.py: error: argument -n/--times: invalid int value: 'many'
```

The function `greeting` knows nothing about the command line. So you can test it, or use it somewhere else.

### Try it out in the browser

In a code box there's no command line. But you can give `parse_args` a list with the words yourself:

```python "A list instead of a command"
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("files", nargs="+")
parser.add_argument("--format", choices=["csv", "json"], default="csv")

args = parser.parse_args(["a.txt", "b.txt", "--format", "json"])
print(args.files)
print(args.format)
```
```output
['a.txt', 'b.txt']
json
```

`nargs="+"` means one or more, and gives a list. `choices` only allows these values. A list like this is also how you test your parser.

### Work together with other programs

In the terminal, `|` sends the output of one program to the next. Python reads that from `sys.stdin`, which works like an open file. And messages that aren't results go to `sys.stderr`, so that they don't end up in the next program.

```python "Reading what comes in"
import io
import sys

sys.stdin = io.StringIO("tea\ncoffee\ntea\n")     # pretend that another program sends this

lines = [line.strip() for line in sys.stdin]
print(f"{len(lines)} lines read", file=sys.stderr)
for item in sorted(set(lines)):
    print(item)

sys.stdin = sys.__stdin__
```
```output
3 lines read
coffee
tea
```

In a code box, both kinds of output appear in the same place.

### A realistic one: count words in files

```given poem.txt "poem.txt"
the sea the sea
and the sky
```

```local wordcount.py "Save it as wordcount.py"
"""Count the most common words in text files."""
import argparse
import sys
from collections import Counter
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path, help="text files to read")
    parser.add_argument("-n", "--number", type=int, default=3, help="how many words to show")
    args = parser.parse_args()

    counts = Counter()
    failed = False
    for path in args.files:
        try:
            counts.update(path.read_text(encoding="utf-8").lower().split())
        except OSError as problem:
            print(f"{path}: {problem.strerror}", file=sys.stderr)
            failed = True

    for word, times in counts.most_common(args.number):
        print(f"{times:4} {word}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
```
```output
usage: wordcount.py [-h] [-n NUMBER] files [files ...]
wordcount.py: error: the following arguments are required: files
```

```terminal "One good file, and one that isn't there"
$ python wordcount.py poem.txt -n 2
   3 the
   2 sea
$ python wordcount.py poem.txt nothing.txt -n 1
nothing.txt: No such file or directory
   3 the
```

It does what it can, says what went wrong, and ends with code 1. A script that uses it can notice that. `description=__doc__` uses the text at the top of the file, so you write it only once.

> **Try this:** add an option `--min` that skips words shorter than so many letters.

## Common mistakes

### Forgetting that everything is text

```python wrong "3 and 4 make 34"
import sys

sys.argv = ["add.py", "3", "4"]        # as if you typed: python add.py 3 4
print(sys.argv[1] + sys.argv[2])
```
```output
34
```

Use `int(sys.argv[1])`, or `type=int` in `argparse`.

### Counting on something that isn't there

```python wrong "Nothing was typed"
import sys

sys.argv = ["add.py"]                  # as if you typed: python add.py
print(sys.argv[1])
```
```output
Traceback (most recent call last):
  File "main.py", line 4, in <module>
    print(sys.argv[1])
          ~~~~~~~~^^^
IndexError: list index out of range
```

A user who forgets something now sees a traceback. `argparse` gives them a sentence that they understand.

### `type=bool`

```python wrong "No is yes"
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("--loud", type=bool)
print(parser.parse_args(["--loud", "no"]).loud)
```
```output
True
```

`bool("no")` is `True`, because it isn't empty. For yes or no, use a switch:

```python fixed "A switch"
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("--loud", action="store_true")
print(parser.parse_args(["--loud"]).loud, parser.parse_args([]).loud)
```
```output
True False
```

### A dash in the name

`--dry-run` ends up in `args.dry_run`, with an underscore. A name can't have a dash in Python.

## Exercises

::: exercise make-parser "A parser for a timer"
Write `make_parser()`. It returns a parser for a timer program with:

- `minutes`: a whole number, required
- `--label`: text, `"timer"` if it's left out
- `--quiet`: a switch

```starter
import argparse

def make_parser():
    parser = argparse.ArgumentParser()
    return parser

args = make_parser().parse_args([])
print(args)
```
hint: Three calls of `parser.add_argument(...)`.
hint: `type=int`, `default="timer"` and `action="store_true"`.
```solution
import argparse

def make_parser():
    parser = argparse.ArgumentParser()
    parser.add_argument("minutes", type=int)
    parser.add_argument("--label", default="timer")
    parser.add_argument("--quiet", action="store_true")
    return parser

args = make_parser().parse_args(["5", "--quiet"])
print(args)
```

```tests
# Only the minutes
def _try(words):
    try:
        return vars(make_parser().parse_args(words))
    except SystemExit:
        raise AssertionError(f"The parser refuses {' '.join(words)!r}.") from None
assert _try(["5"]) == {"minutes": 5, "label": "timer", "quiet": False}, f"For the word 5 I got {_try(['5'])}."
# With both options
assert _try(["--label", "tea", "3", "--quiet"]) == {"minutes": 3, "label": "tea", "quiet": True}, f"I got {_try(['--label', 'tea', '3', '--quiet'])}."
# The minutes are required
try:
    make_parser().parse_args([])
except SystemExit:
    pass
else:
    assert False, "Without minutes, the parser should give an error."
```
```wrong
import argparse

def make_parser():
    parser = argparse.ArgumentParser()
    parser.add_argument("minutes")
    parser.add_argument("--label", default="timer")
    parser.add_argument("--quiet", action="store_true")
    return parser
```
:::

::: exercise own-argv "Add up everything"
Write `total(argv)`. It gets a list like `sys.argv`, with the name of the program first, and returns the sum of the numbers after it. If one of them isn't a number, stop the program with `sys.exit` and the text `not a number: tea` (with the right word).

```starter
import sys

def total(argv):
    return 0

print(total(["sum.py", "3", "4.5"]))
```
hint: `argv[1:]` skips the name of the program.
hint: Catch the `ValueError`, and call `sys.exit(f"not a number: {word}")`.
```solution
import sys

def total(argv):
    result = 0
    for word in argv[1:]:
        try:
            result += float(word)
        except ValueError:
            sys.exit(f"not a number: {word}")
    return result

print(total(["sum.py", "3", "4.5"]))
```

```tests
# 3 and 4.5
assert total(["sum.py", "3", "4.5"]) == 7.5, f"I got {total(['sum.py', '3', '4.5'])}."
# No numbers at all
assert total(["sum.py"]) == 0
# A word that isn't a number
try:
    total(["sum.py", "3", "tea"])
except SystemExit as _stop:
    assert _stop.code == "not a number: tea", f"It stops with {_stop.code!r}."
else:
    assert False, "With the word tea, the program should stop."
```
```wrong
import sys

def total(argv):
    try:
        return sum(float(word) for word in argv[1:])
    except ValueError:
        sys.exit("not a number")
```
:::

::: exercise search-tool "A small search tool"
Write `run(words)`. It gets a list of words, as `parse_args` does, for this command: `search TEXT FILE [--ignore-case]`. It returns the list of lines in the file that contain the text. With `--ignore-case`, capitals don't matter. For `poem.txt`, `run(["sky", "poem.txt"])` gives `["and the sky"]`.

```starter
import argparse
from pathlib import Path

def run(words):
    parser = argparse.ArgumentParser(prog="search")
    parser.add_argument("text")
    args = parser.parse_args(words)
    return []

print(run(["sky"]))
```
hint: Add `file` with `type=Path`, and `--ignore-case` as a switch. You read that one with `args.ignore_case`.
hint: To ignore capitals, compare `text.lower()` with `line.lower()`.
```solution
import argparse
from pathlib import Path

def run(words):
    parser = argparse.ArgumentParser(prog="search")
    parser.add_argument("text")
    parser.add_argument("file", type=Path)
    parser.add_argument("--ignore-case", action="store_true")
    args = parser.parse_args(words)

    found = []
    for line in args.file.read_text(encoding="utf-8").splitlines():
        if args.ignore_case:
            match = args.text.lower() in line.lower()
        else:
            match = args.text in line
        if match:
            found.append(line)
    return found

print(run(["sky", "poem.txt"]))
```

```tests
# One line has sky in it
def _try(*words):
    try:
        return run(list(words))
    except SystemExit:
        raise AssertionError(f"The parser refuses {' '.join(words)!r}.") from None
assert _try("sky", "poem.txt") == ["and the sky"], f"I got {_try('sky', 'poem.txt')}."
# Capitals matter, unless you say so
assert _try("SEA", "poem.txt") == [], f"For SEA I got {_try('SEA', 'poem.txt')}."
assert _try("SEA", "poem.txt", "--ignore-case") == ["the sea the sea"], f"With --ignore-case I got {_try('SEA', 'poem.txt', '--ignore-case')}."
```
```wrong
import argparse
from pathlib import Path

def run(words):
    parser = argparse.ArgumentParser(prog="search")
    parser.add_argument("text")
    parser.add_argument("file", type=Path)
    parser.add_argument("--ignore-case", action="store_true")
    args = parser.parse_args(words)
    return [line for line in args.file.read_text(encoding="utf-8").splitlines() if args.text.lower() in line.lower()]
```
:::

## Quiz

```quiz
? You type `python tool.py a b`. What's `sys.argv[0]`?
- `"a"` :: That's `sys.argv[1]`.
+ `"tool.py"` :: The first one is always the program itself.
- `"python"` :: That's what runs the program. It isn't in the list.

? What does this print?
| import argparse
| p = argparse.ArgumentParser()
| p.add_argument("--size", type=int, default=10)
| print(p.parse_args(["--size", "3"]).size + 1)
- `31` :: `type=int` made a number of it.
+ `4` :: 3 as a number, plus 1.
- `11` :: The default is only for when the option is left out.

? Why do error messages go to `sys.stderr`?
- They're printed in red there :: Some terminals do that, but it isn't the reason.
+ So that they don't get mixed with the results :: Then the next program in the chain only gets data.
- Python requires it :: You can print them anywhere, but this is kinder.
```
