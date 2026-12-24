---
title: How do I replace text in a file?
summary: Read the whole file, use `replace`, and write it back.
related: 4.3, 7.1, how-to/read-a-file, how-to/write-to-a-file
source: GE093 | Python documentation | Python Software Foundation | library, pathlib | https://docs.python.org/3/library/pathlib.html#pathlib.Path.write_text
---

## Short answer

```given letter.txt "A letter"
Dear NAME,
your order is on its way. Thank you, NAME!
```

```python "Read, change, write"
from pathlib import Path

path = Path("letter.txt")
text = path.read_text(encoding="utf-8")
path.write_text(text.replace("NAME", "Ana"), encoding="utf-8")
print(path.read_text(encoding="utf-8"))
```
```output
Dear Ana,
your order is on its way. Thank you, Ana!
```

You can't change a file in the middle, unless the new text is exactly as long as the old one. So you always write the whole file.

## In many files, and only if there's something to change

```python "With a count"
from pathlib import Path

Path("a.txt").write_text("tea and cake")
Path("b.txt").write_text("only pie")

for path in sorted(Path().glob("?.txt")):
    text = path.read_text(encoding="utf-8")
    if count := text.count("tea"):
        path.write_text(text.replace("tea", "coffee"), encoding="utf-8")
        print(f"{path}: {count} changed")
```
```output
a.txt: 1 changed
```

Try it with a copy of your folder first.

## Whole words only

`"steam".replace("tea", "coffee")` gives `scoffeem`. With a pattern, you can say that it has to be a word on its own:

```python "Between word edges"
import re

print(re.sub(r"\btea\b", "coffee", "tea with steam and a teapot"))
```
```output
coffee with steam and a teapot
```
