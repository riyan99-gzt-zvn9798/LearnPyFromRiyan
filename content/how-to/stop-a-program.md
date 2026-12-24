---
title: How do I stop a program early?
summary: Use `return` in a function, `break` in a loop, and `sys.exit()` to end the whole program.
related: 2.4, 2.8, 2.6, 4.12
source: GE093 | Python documentation | Python Software Foundation | the sys.exit function | https://docs.python.org/3/library/sys.html#sys.exit
source: GE011 | Automate the Boring Stuff with Python, 3rd edition | Al Sweigart | chapter 3, the section on sys.exit | https://automatetheboringstuff.com/3e/chapter3.html
---

## Short answer

| You want to leave | Use |
|---|---|
| this loop | `break` |
| this function | `return` |
| the whole program | `sys.exit()` |

```python "End the program with a message"
import sys

files = 0
if files == 0:
    sys.exit("There's nothing to do.")

print("This line never runs.")
```
```output
There's nothing to do.
```

The text goes to the place where error messages go, and the program tells the terminal that it failed. Without a text, `sys.exit()` ends the program quietly, as a success.

## My program hangs

If it runs forever, press **Ctrl+C** in the terminal. On this site, press **Stop**.

If this happens often, look for a `while` loop in which nothing changes what the condition looks at. Lesson [[2.2|2.2]] shows how.

## Not with exit() or quit()

`exit()` and `quit()` were made for the prompt (`>>>`). In a program, use `sys.exit()`: the other two may be missing.
