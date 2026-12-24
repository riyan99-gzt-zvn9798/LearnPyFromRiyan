---
title: How do I list all the files in a folder?
summary: Use `Path(folder).iterdir()`, or `glob("*.txt")` for only some of them.
related: 4.4, how-to/rename-many-files
source: GE093 | Python documentation | Python Software Foundation | library, pathlib | https://docs.python.org/3/library/pathlib.html#pathlib.Path.iterdir
---

## Short answer

```given notes/tea.txt "A folder with some files"
green
```

```given notes/cake.txt "Another file"
apple
```

```given notes/old/pie.md "And one in a folder below it"
cherry
```

```python "Everything in it"
from pathlib import Path

for path in sorted(Path("notes").iterdir()):
    print(path.name, "(folder)" if path.is_dir() else f"{path.stat().st_size} bytes")
```
```output
cake.txt 6 bytes
old (folder)
tea.txt 6 bytes
```

The order isn't fixed, so use `sorted` if it matters. `path.name` is the name, and `path` itself is the whole way to it. `Path()` is the folder in which your program runs.

## Only some of them, also in the folders below

```python "With a pattern"
from pathlib import Path

folder = Path("notes")
print([path.name for path in sorted(folder.glob("*.txt"))])
print([path.as_posix() for path in sorted(folder.rglob("*")) if path.is_file()])
```
```output
['cake.txt', 'tea.txt']
['notes/cake.txt', 'notes/old/pie.md', 'notes/tea.txt']
```

`glob` looks in the folder itself, and `rglob` in everything below it as well. A `*` stands for any text without a `/`.
