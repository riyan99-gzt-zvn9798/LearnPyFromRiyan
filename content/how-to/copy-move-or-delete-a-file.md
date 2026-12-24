---
title: How do I copy, move or delete a file?
summary: With `pathlib`: `path.copy(target)`, `path.move(target)` and `path.unlink()`.
related: 4.4, 4.1, how-to/check-if-a-file-exists
source: GE093 | Python documentation | Python Software Foundation | library, pathlib | https://docs.python.org/3/library/pathlib.html#copying-moving-and-deleting
source: GE011 | Automate the Boring Stuff with Python | Al Sweigart | chapter 11, Organizing Files | https://automatetheboringstuff.com/3e/chapter11.html
---

## Short answer

```given report.txt "A file to try it with"
March
```

```python "All three"
from pathlib import Path

report = Path("report.txt")
backup = report.copy("report backup.txt")
Path("archive").mkdir()
moved = report.move_into("archive")
print(moved.as_posix(), report.exists())

backup.unlink()
print(sorted(path.as_posix() for path in Path().rglob("*.txt")))
```
```output
archive/report.txt False
['archive/report.txt']
```

- `copy` and `move` replace a file that's there already, without asking. Check first with `target.exists()`.
- `copy_into` and `move_into` keep the name, and put the file in a folder.
- `unlink` deletes for good. The file doesn't go to the recycle bin. For that, there's the package `send2trash`.
- `unlink(missing_ok=True)` doesn't complain if the file isn't there.

These methods are in Python 3.14 and later. In older versions, use `shutil.copy2(source, target)` and `shutil.move(source, target)`.

## A whole folder

```python "With everything in it"
import shutil
from pathlib import Path

Path("photos/2026").mkdir(parents=True)
Path("photos/2026/cat.jpg").write_bytes(b"...")

shutil.copytree("photos", "photos backup")
print(Path("photos backup/2026/cat.jpg").exists())
shutil.rmtree("photos")
print(Path("photos").exists())
```
```output
True
False
```

Be careful with `rmtree`: everything in the folder is gone at once. Print the path first, and only then delete.
