---
title: How do I check if a file exists?
summary: Use `Path("name.txt").exists()`. If you're going to open it anyway, `try` is better.
related: 4.4, 4.1
source: GE093 | Python documentation | Python Software Foundation | library, pathlib | https://docs.python.org/3/library/pathlib.html#pathlib.Path.exists
---

## Short answer

```given data.txt "The file data.txt"
12
```

```python "Is it there?"
from pathlib import Path

print(Path("data.txt").exists())
print(Path("other.txt").exists())
print(Path("data.txt").is_file(), Path("data.txt").is_dir())
```
```output
True
False
True False
```

`exists()` is also true for a folder. `is_file()` is only true for a file.

## If you want to open it

Don't check first. Just try:

```python "Try it"
def read_number(name, default=0):
    try:
        with open(name, encoding="utf-8") as file:
            return int(file.read())
    except FileNotFoundError:
        return default

print(read_number("data.txt"), read_number("other.txt"))
```
```output
12 0
```

It's one step instead of two. Between a check and opening the file, another program could remove it.
