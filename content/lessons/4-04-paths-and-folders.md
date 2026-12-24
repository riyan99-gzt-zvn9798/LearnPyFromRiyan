---
id: 4.4
title: Paths and folders
summary: Find, copy, move and tidy up files with `pathlib`.
before: reading and writing text files (lesson 4.3)
related: 4.3, 4.6, 4.12, how-to/rename-many-files
source: GE011 | Automate the Boring Stuff with Python | Al Sweigart | chapters 10 and 11, Reading and Writing Files and Organizing Files | https://automatetheboringstuff.com/3e/chapter11.html
source: GE093 | Python documentation | Python Software Foundation | library, pathlib | https://docs.python.org/3/library/pathlib.html
---

## What it is and when to use it

A **path** says where a file is: `photos/2026/beach.jpg`. In Python, a path is an object of the type `Path`, from the module `pathlib`. It knows how to take a path apart, look what's in a folder, and copy, move or delete files. And it works the same on Windows, Mac and Linux.

You'd use it for everything that has to do with *many* files: go through a folder, rename a hundred photos, sort downloads, find the largest file.

## The syntax

```syntax
from pathlib import Path

folder = Path("photos")
photo = folder / "2026" / "beach.jpg"
---
from pathlib import Path :: You need this line in every program that uses `Path`.
Path("photos") :: Makes a path. It doesn't make the folder, and doesn't check if it exists.
folder / "2026" / "beach.jpg" :: `/` puts parts together. Python uses the right sign for your computer.
```

### Take a path apart

```values "The parts of a path"
from pathlib import Path
photo = Path("photos/2026/beach.jpg")
---
photo.name :: 'beach.jpg' :: the name of the file
photo.stem :: 'beach' :: without the extension
photo.suffix :: '.jpg' :: the extension, with the dot
str(photo.parent) :: 'photos/2026' :: the folder it's in
photo.parts :: ('photos', '2026', 'beach.jpg') :: all the parts
str(photo.with_suffix(".png")) :: 'photos/2026/beach.png' :: with another extension
str(photo.with_name("sea.jpg")) :: 'photos/2026/sea.jpg' :: with another name
```

On Windows, `str(path)` shows backslashes: `photos\2026`. In your code you can always write `/`.

### Look and change

| Code | What it does |
|---|---|
| `path.exists()` | is there something with this name? |
| `path.is_file()`, `path.is_dir()` | is it a file, or a folder? |
| `folder.iterdir()` | everything in the folder |
| `folder.glob("*.txt")` | what matches the pattern |
| `folder.rglob("*.txt")` | the same, also in the folders inside it |
| `folder.mkdir(exist_ok=True)` | make a folder, if it isn't there |
| `path.read_text(encoding="utf-8")` | open, read and close in one go |
| `path.write_text(text, encoding="utf-8")` | open, write and close |
| `path.copy(target)` | copy a file or a whole folder |
| `path.move(target)` | move it, or give it another name |
| `path.unlink()` | delete a file, **for good** |
| `path.stat().st_size` | the size in bytes |

In a pattern, `*` means "anything". `copy` and `move` are new in Python 3.14. In an older version, use `shutil.copy(path, target)` and `shutil.move(path, target)`, after `import shutil`.

### Where does a path start?

`photos/beach.jpg` is a **relative** path: it starts in the folder where the program runs. `Path.cwd()` tells you which folder that is. An **absolute** path starts at the top: `C:/Users/ana/photos` or `/home/ana/photos`. `Path.home()` is your own folder.

To find a file that's next to your program, wherever it's started from, use the path of the program itself:

```still "Next to the program"
here = Path(__file__).parent
text = (here / "settings.txt").read_text(encoding="utf-8")
```

## Examples

These files are in the folder of every code box on this page:

```given downloads/report.txt "A text file"
Sales went up.
```

```given downloads/notes.txt "Another one"
Call Bo back. Buy milk. Water the plants.
```

```given downloads/scores.csv "A CSV file"
name,points
Ana,12
```

```given downloads/old/plan.txt "A file in a folder inside the folder"
Plan of last year
```

### What's in there?

```python "Look around"
from pathlib import Path

downloads = Path("downloads")
for path in sorted(downloads.iterdir()):
    kind = "folder" if path.is_dir() else "file"
    print(f"{path.name:12} {kind}")

print([path.name for path in sorted(downloads.glob("*.txt"))])
print([path.name for path in sorted(downloads.rglob("*.txt"))])
```
```output
notes.txt    file
old          folder
report.txt   file
scores.csv   file
['notes.txt', 'report.txt']
['notes.txt', 'plan.txt', 'report.txt']
```

`iterdir`, `glob` and `rglob` give no particular order. `sorted` makes it the same every time.

### Make folders and files

```python "A place for backups"
from pathlib import Path

backup = Path("backup") / "week1"
backup.mkdir(parents=True, exist_ok=True)

source = Path("downloads/report.txt")
copy = source.copy(backup / source.name)

print(copy.exists(), copy.read_text(encoding="utf-8"))
```
```output
True Sales went up.
```

`parents=True` also makes `backup` itself, because it isn't there yet.

### Give files another name

```python "A date in front"
from pathlib import Path

for path in sorted(Path("downloads").glob("*.txt")):
    new = path.with_name(f"2026-12-{path.name}")
    path.move(new)
    print(path.name, "->", new.name)
```
```output
notes.txt -> 2026-12-notes.txt
report.txt -> 2026-12-report.txt
```

`sorted` has another advantage here: it makes the list before the first file changes.

### A realistic one: sort the downloads

```python "Every kind in its own folder"
from pathlib import Path

def tidy(folder, really=False):
    for path in sorted(folder.iterdir()):
        if not path.is_file():
            continue
        target = folder / path.suffix.lstrip(".") / path.name
        if target.exists():
            print("Skipped, there's one already:", target)
        elif really:
            target.parent.mkdir(exist_ok=True)
            path.move(target)
            print("Moved:", target)
        else:
            print("Would move:", target)

tidy(Path("downloads"))
print()
tidy(Path("downloads"), really=True)
```
```output
Would move: downloads/txt/notes.txt
Would move: downloads/txt/report.txt
Would move: downloads/csv/scores.csv

Moved: downloads/txt/notes.txt
Moved: downloads/txt/report.txt
Moved: downloads/csv/scores.csv
```

A program that moves or deletes files can do a lot of damage in a second. So it's a good habit to build in a **dry run**: first only say what you'd do. Check the list, and only then do it for real.

> **Try this:** put files without an extension in a folder called `other`. What does `path.suffix` give for those?

## Common mistakes

### Adding strings together

```python wrong "Where's the slash?"
folder = "photos"
name = "beach.jpg"
print(folder + name)
```
```output
photosbeach.jpg
```

```python fixed "Let Path do it"
from pathlib import Path

folder = Path("photos")
print(folder / "beach.jpg")
```
```output
photos/beach.jpg
```

### Backslashes in a string

```python wrong "It becomes something else"
print("C:\temp\new")
```
```output
C:	emp
ew
```

`\t` is a tab and `\n` is a new line. Write `/` instead, also on Windows, or put an `r` in front: `r"C:\temp\new"`.

### Saving in a folder that doesn't exist

```python wrong "No such folder"
from pathlib import Path

Path("results/today.txt").write_text("12", encoding="utf-8")
```
```output
Traceback (most recent call last):
  File "main.py", line 3, in <module>
    Path("results/today.txt").write_text("12", encoding="utf-8")
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^
  (lines inside Python's libraries left out)
FileNotFoundError: [Errno 2] No such file or directory: 'results/today.txt'
```

Python makes files, but not the folders around them. Do that first:

```python fixed "Make the folder first"
from pathlib import Path

target = Path("results/today.txt")
target.parent.mkdir(parents=True, exist_ok=True)
target.write_text("12", encoding="utf-8")
print(target.read_text(encoding="utf-8"))
```
```output
12
```

### Deleting for good

`unlink` doesn't use the recycle bin. What's gone is gone. While you're trying things out, move files to a folder called `trash` instead. The package `send2trash` can put files in the real recycle bin.

## Exercises

::: exercise count-by-kind "Count the files of each kind"
Write `count_kinds(folder)`. It returns a dictionary with the extensions of the files in the folder, and how many there are. Look in the folder itself, not in the folders inside it. For `downloads`, that's `{".csv": 1, ".txt": 2}`.

```starter
from pathlib import Path

def count_kinds(folder):
    return {}

print(count_kinds(Path("downloads")))
```
hint: Loop over `folder.iterdir()` and skip what isn't a file.
hint: `counts[path.suffix] = counts.get(path.suffix, 0) + 1`
```solution
from pathlib import Path

def count_kinds(folder):
    counts = {}
    for path in folder.iterdir():
        if path.is_file():
            counts[path.suffix] = counts.get(path.suffix, 0) + 1
    return counts

print(count_kinds(Path("downloads")))
```

```tests
# The downloads
assert count_kinds(Path("downloads")) == {".csv": 1, ".txt": 2}, f"I got {count_kinds(Path('downloads'))}."
# Another folder
assert count_kinds(Path("downloads/old")) == {".txt": 1}, f"For downloads/old I got {count_kinds(Path('downloads/old'))}."
```
```wrong
from pathlib import Path

def count_kinds(folder):
    counts = {}
    for path in folder.rglob("*"):
        if path.is_file():
            counts[path.suffix] = counts.get(path.suffix, 0) + 1
    return counts
```
:::

::: exercise largest-file "The largest file"
Write `largest(folder)`. It returns the **name** of the largest file in the folder or in any folder inside it.

```starter
from pathlib import Path

def largest(folder):
    return ""

print(largest(Path("downloads")))
```
hint: `folder.rglob("*")` gives everything. Keep only what's a file.
hint: `path.stat().st_size` is the size. `max(files, key=...)` finds the largest.
```solution
from pathlib import Path

def largest(folder):
    files = [path for path in folder.rglob("*") if path.is_file()]
    return max(files, key=lambda path: path.stat().st_size).name

print(largest(Path("downloads")))
```

```tests
# In the downloads
assert largest(Path("downloads")) == "notes.txt", f"I got {largest(Path('downloads'))!r}."
# Also when it's in a folder inside
Path("downloads/old/_big.txt").write_text("x" * 500, encoding="utf-8")
assert largest(Path("downloads")) == "_big.txt", f"With a big file in downloads/old, I got {largest(Path('downloads'))!r}."
```
```wrong
from pathlib import Path

def largest(folder):
    files = [path for path in folder.iterdir() if path.is_file()]
    return max(files, key=lambda path: path.stat().st_size).name
```
:::

::: exercise safe-name "Never overwrite"
Write `free_name(path)`. If there's nothing with this name yet, return the path itself. If there is, return the first free one of `report-2.txt`, `report-3.txt` and so on, in the same folder.

```starter
from pathlib import Path

def free_name(path):
    return path

print(free_name(Path("downloads/report.txt")))
```
hint: Start with `number = 2`, and use `while candidate.exists():`.
hint: `path.with_name(f"{path.stem}-{number}{path.suffix}")`
```solution
from pathlib import Path

def free_name(path):
    candidate = path
    number = 2
    while candidate.exists():
        candidate = path.with_name(f"{path.stem}-{number}{path.suffix}")
        number += 1
    return candidate

print(free_name(Path("downloads/report.txt")))
```

```tests
# A free name stays the same
assert free_name(Path("downloads/new.txt")) == Path("downloads/new.txt")
# report.txt is taken
assert free_name(Path("downloads/report.txt")) == Path("downloads/report-2.txt"), f"I got {free_name(Path('downloads/report.txt'))}."
# And when report-2.txt is taken too
Path("downloads/report-2.txt").write_text("", encoding="utf-8")
assert free_name(Path("downloads/report.txt")) == Path("downloads/report-3.txt"), f"With report-2.txt there too, I got {free_name(Path('downloads/report.txt'))}."
```
```wrong
from pathlib import Path

def free_name(path):
    if path.exists():
        return path.with_name(f"{path.stem}-2{path.suffix}")
    return path
```
:::

## Quiz

```quiz
? What does this print?
| from pathlib import Path
| p = Path("music") / "song.mp3"
| print(p.stem)
- `song.mp3` :: That's `p.name`.
+ `song` :: The stem is the name without the extension.
- `.mp3` :: That's `p.suffix`.

? `Path("data").glob("*.csv")` finds what?
- All CSV files on the computer :: It only looks in `data`.
+ The CSV files in the folder `data` :: To look in the folders inside it too, use `rglob`.
- One file with the name `*.csv` :: The `*` stands for anything.

? What does `path.unlink()` do?
- It puts the file in the recycle bin :: It's gone for good.
+ It deletes the file for good :: So do a dry run first.
- It closes the file :: It has nothing to do with opening or closing.
```
