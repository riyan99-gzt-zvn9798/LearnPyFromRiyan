---
title: How do I write to a file?
summary: Open it with mode `"w"` to write it new, or with `"a"` to add to the end.
related: 4.3, 4.6, 4.7, how-to/read-a-file
source: GE093 | Python documentation | Python Software Foundation | tutorial, section 7.2, Reading and Writing Files | https://docs.python.org/3/tutorial/inputoutput.html#reading-and-writing-files
---

## Short answer

```python "Write, and add"
with open("log.txt", "w", encoding="utf-8") as file:
    print("started", file=file)
    file.write("step 1\n")

with open("log.txt", "a", encoding="utf-8") as file:
    print("finished", file=file)

with open("log.txt", encoding="utf-8") as file:
    print(file.read(), end="")
```
```output
started
step 1
finished
```

`print(..., file=file)` adds a newline, and `file.write(...)` doesn't.

**Careful:** `"w"` empties a file that already exists. Use `"x"` if you want an error in that case.

## A list, one item per line

```python "Join the lines"
names = ["Ana", "Bo", "Cleo"]

with open("names.txt", "w", encoding="utf-8") as file:
    file.write("\n".join(names) + "\n")

with open("names.txt", encoding="utf-8") as file:
    print(file.read().splitlines() == names)
```
```output
True
```

## Which kind of file?

- A table that should open in Excel: [[4.6|a CSV file]].
- Lists and dictionaries that you want back as they were: [[4.7|JSON]].
