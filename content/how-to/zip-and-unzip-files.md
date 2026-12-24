---
title: How do I make or open a zip file?
summary: `shutil.make_archive` for a whole folder, and `zipfile` to look into one.
related: 4.4, 4.12, how-to/list-all-files-in-a-folder
source: GE093 | Python documentation | Python Software Foundation | library, zipfile | https://docs.python.org/3/library/zipfile.html
source: GE011 | Automate the Boring Stuff with Python | Al Sweigart | chapter 11, Organizing Files | https://automatetheboringstuff.com/3e/chapter11.html
---

## Short answer

```given photos/cat.txt "A folder to pack"
a photo of a cat
```

```given photos/old/dog.txt "With another folder in it"
a photo of a dog
```

```python "Pack a folder, and unpack it"
import shutil
from pathlib import Path

shutil.make_archive("backup", "zip", "photos")
shutil.unpack_archive("backup.zip", "unpacked")
print([path.as_posix() for path in sorted(Path("unpacked").rglob("*.txt"))])
```
```output
['unpacked/cat.txt', 'unpacked/old/dog.txt']
```

You leave out the `.zip` in `make_archive`: it puts that there itself.

## Only some files, and look inside

```python "With zipfile"
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

folder = Path("photos")
with ZipFile("some.zip", "w", ZIP_DEFLATED) as packed:
    for path in sorted(folder.rglob("*.txt")):
        packed.write(path, path.relative_to(folder))

with ZipFile("some.zip") as packed:
    print(packed.namelist())
    print(packed.read("cat.txt").decode())
```
```output
['cat.txt', 'old/dog.txt']
a photo of a cat
```

- Without `ZIP_DEFLATED`, the files are put in it, but don't get any smaller.
- `relative_to` leaves out the name of the folder.

## From someone you don't know

A small zip file can contain gigabytes. If it comes from a stranger, first add up `info.file_size` for `info in packed.infolist()`, and only unpack it if that's reasonable.
