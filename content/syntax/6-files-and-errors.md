---
title: Files and errors
summary: Opening, reading and writing files, paths, CSV, JSON, and `try` and `raise`, all on one page.
related: 4.1, 4.2, 4.3, 4.4, 4.6, 4.7
source: GE093 | Python documentation | Python Software Foundation | tutorial, chapters 7 and 8 | https://docs.python.org/3/tutorial/inputoutput.html
---

## Errors

```syntax
try:
    value = int(text)
except ValueError as problem:
    print(problem)
except (KeyError, IndexError):
    print("not there")
else:
    print("fine")
finally:
    print("always")
---
try: :: The code that may fail.
except ValueError as problem: :: What to do about this kind. `as problem` gives the error a name.
except (KeyError, IndexError): :: The same answer to two kinds.
else: :: Only if nothing failed.
finally: :: In any case.
```

| Code | What it does |
|---|---|
| `raise ValueError("why")` | stops with this error |
| `raise` | inside `except`: passes the same error on |
| `raise NewError("why") from problem` | another error, and keeps the cause |
| `assert total >= 0, "why"` | stops if this isn't true |

Lessons [[4.1|4.1]] and [[4.2|4.2]].

## Open a file

```syntax
with open("notes.txt", "r", encoding="utf-8") as file:
    text = file.read()
---
with :: Closes the file at the end.
"r" :: The mode. See the table.
encoding="utf-8" :: How letters are stored. Not for mode `"rb"` or `"wb"`.
```

| Mode | Meaning |
|---|---|
| `"r"` | read (the default) |
| `"w"` | write, and empty the file first |
| `"a"` | add to the end |
| `"x"` | write, only if it doesn't exist yet |
| `"rb"`, `"wb"` | the same, for bytes: photos, ZIP files |

| Code | What it does |
|---|---|
| `file.read()` | all of it, as one string |
| `file.readline()` | the next line |
| `for line in file:` | line by line |
| `file.write(text)` | writes a string, without a newline |
| `print(text, file=file)` | writes it with a newline |

## Paths

```values "from pathlib import Path"
from pathlib import Path
path = Path("photos/beach.jpg")
---
str(Path("photos") / "beach.jpg") :: 'photos/beach.jpg' :: put together
path.name :: 'beach.jpg' :: name
path.stem :: 'beach' :: name without extension
path.suffix :: '.jpg' :: extension
str(path.parent) :: 'photos' :: folder
str(path.with_suffix(".png")) :: 'photos/beach.png' :: other extension
path.exists() :: False :: is it there?
```

| Code | What it does |
|---|---|
| `path.read_text(encoding="utf-8")` | read it in one go |
| `path.write_text(text, encoding="utf-8")` | write it in one go |
| `folder.iterdir()` | what's in the folder |
| `folder.glob("*.txt")` | what matches |
| `folder.rglob("*.txt")` | also in the folders inside |
| `path.mkdir(parents=True, exist_ok=True)` | make a folder |
| `path.copy(target)`, `path.move(target)` | copy, move (Python 3.14) |
| `path.unlink()` | delete a file |
| `Path.cwd()`, `Path.home()` | where the program runs, your own folder |

## CSV and JSON

```python "Both in a few lines"
import csv
import json

rows = [{"name": "Ana", "points": 12}, {"name": "Bo", "points": 9}]

with open("scores.csv", "w", encoding="utf-8", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=["name", "points"])
    writer.writeheader()
    writer.writerows(rows)

with open("scores.csv", encoding="utf-8", newline="") as file:
    print(list(csv.DictReader(file)))

with open("scores.json", "w", encoding="utf-8") as file:
    json.dump(rows, file)

with open("scores.json", encoding="utf-8") as file:
    print(json.load(file) == rows)
```
```output
[{'name': 'Ana', 'points': '12'}, {'name': 'Bo', 'points': '9'}]
True
```

CSV gives text back, and JSON gives numbers back. Lessons [[4.6|4.6]] and [[4.7|4.7]].

## Text and bytes

```values "Both ways"
data = "né".encode("utf-8")
---
data :: b'n\xc3\xa9' :: from text to bytes
data.decode("utf-8") :: 'né' :: from bytes to text
len("né") :: 2 :: letters
len(data) :: 3 :: bytes
```
