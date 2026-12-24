---
title: How do I rename many files at once?
summary: Loop over `folder.glob(...)`, make the new name with `with_name`, and do a dry run first.
related: 4.4, 4.12
source: GE011 | Automate the Boring Stuff with Python | Al Sweigart | chapter 11, Organizing Files | https://automatetheboringstuff.com/3e/chapter11.html
source: GE093 | Python documentation | Python Software Foundation | library, pathlib | https://docs.python.org/3/library/pathlib.html#pathlib.Path.move
---

## Short answer

```given photos/IMG_7.jpg "Three photos (empty files, for the example)"
```

```given photos/IMG_12.jpg "The second one"
```

```given photos/IMG_9.jpg "The third one"
```

```python "Give them a number"
from pathlib import Path

REALLY = False        # look at the list first, then change this to True

photos = sorted(Path("photos").glob("*.jpg"), key=lambda path: int(path.stem.split("_")[1]))
for number, path in enumerate(photos, start=1):
    new = path.with_name(f"holiday-{number:03}.jpg")
    print(path.name, "->", new.name)
    if REALLY:
        if new.exists():
            raise FileExistsError(new)
        path.rename(new)
```
```output
IMG_7.jpg -> holiday-001.jpg
IMG_9.jpg -> holiday-002.jpg
IMG_12.jpg -> holiday-003.jpg
```

`{number:03}` writes 1 as `001`, so the files stay in order in every program. The `key` sorts by number. As text, `IMG_12` would come before `IMG_7`.

## Other names

```values "Making the new name"
from pathlib import Path
path = Path("photos/IMG 12.JPEG")
---
path.with_suffix(".jpg").name :: 'IMG 12.jpg' :: another extension
path.with_name(path.name.replace(" ", "-")).name :: 'IMG-12.JPEG' :: no spaces
path.with_name(path.name.lower()).name :: 'img 12.jpeg' :: small letters
path.with_name("2026-" + path.name).name :: '2026-IMG 12.JPEG' :: something in front
```

Make a copy of the folder before you do it for real. There's no undo.
