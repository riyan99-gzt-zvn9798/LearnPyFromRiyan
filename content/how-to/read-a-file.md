---
title: How do I read a text file?
summary: Use `with open("name.txt", encoding="utf-8") as file:` and then `file.read()`, or loop over the lines.
related: 4.3, 4.4, how-to/write-to-a-file
source: GE093 | Python documentation | Python Software Foundation | tutorial, section 7.2, Reading and Writing Files | https://docs.python.org/3/tutorial/inputoutput.html#reading-and-writing-files
---

## Short answer

```given notes.txt "The file notes.txt"
Call Bo
Buy milk
```

```python "Everything at once, or line by line"
with open("notes.txt", encoding="utf-8") as file:
    text = file.read()
print(text)

with open("notes.txt", encoding="utf-8") as file:
    for line in file:
        print("-", line.rstrip("\n"))
```
```output
Call Bo
Buy milk

- Call Bo
- Buy milk
```

For a large file, use the loop. It holds one line at a time.

## In one line

```python "With pathlib"
from pathlib import Path

lines = Path("notes.txt").read_text(encoding="utf-8").splitlines()
print(lines)
```
```output
['Call Bo', 'Buy milk']
```

## If the file may not be there

```python "Go on without it"
try:
    with open("ideas.txt", encoding="utf-8") as file:
        ideas = file.read()
except FileNotFoundError:
    ideas = ""
print(repr(ideas))
```
```output
''
```

If Python can't find a file that *is* there, your program probably runs in another folder than you think. `print(Path.cwd())` shows which one. See lesson [[4.4|4.4]].
