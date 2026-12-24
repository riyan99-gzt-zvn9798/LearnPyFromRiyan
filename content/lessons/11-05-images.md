---
id: 11.5
title: Working with images
summary: Make pictures smaller, cut them, write on them, and do it for a whole folder at once.
before: files and folders (lessons 4.3 and 4.4), and tuples (lesson 3.4)
related: 3.4, 4.4, 4.10, 9.1, 11.4
source: GE011 | Automate the Boring Stuff with Python, 3rd Edition | Al Sweigart | Chapter 21: Making Graphs and Manipulating Images | https://automatetheboringstuff.com/3e/chapter21.html
---

## What it is and when to use it

Your phone makes photos of 5 MB, and your website wants pictures that are 800 wide. Or you want your name on 300 photos. In a photo program that's 300 times clicking. With **Pillow**, it's a loop.

Pillow is for the simple things: making smaller, cutting out, turning, writing text on it, changing the kind of file. For finding faces or counting cells under a microscope, there are other packages, such as OpenCV and scikit-image.

## Set it up

```still "In your virtual environment"
python -m pip install pillow
```

You install `pillow`, but you write `from PIL import Image`. That's the name of an older package that it comes from. The examples run here. In the code boxes, `picture.show()` puts the picture below the output. On your own computer, it opens in your photo program.

## How it works

A picture is a grid of dots: **pixels**. The place (0, 0) is at the top left, and `y` goes down. Each pixel has a colour: three numbers from 0 to 255, for red, green and blue. `(255, 0, 0)` is red, and `(255, 255, 255)` is white.

| Code | What it does |
|---|---|
| `Image.open("cat.jpg")` | open a file |
| `picture.size` | the width and the height |
| `picture.crop((l, t, r, b))` | cut out a piece: left, top, right, bottom |
| `picture.resize((w, h))` | another size |
| `picture.thumbnail((w, h))` | smaller, so that it fits, in place |
| `picture.rotate(90, expand=True)` | turn it to the left |
| `picture.convert("L")` | in shades of grey |
| `picture.save("cat.webp")` | save; the ending says as what |

Nearly all of these give you a *new* picture. Only `thumbnail` and `paste` change the picture itself.

## Examples

### Draw something

```python "Make a picture"
from PIL import Image, ImageDraw

picture = Image.new("RGB", (320, 180), "skyblue")
draw = ImageDraw.Draw(picture)
draw.rectangle((0, 130, 320, 180), fill="seagreen")
draw.ellipse((240, 20, 290, 70), fill="gold")
draw.polygon([(60, 130), (60, 80), (100, 50), (140, 80), (140, 130)], fill="peru", outline="saddlebrown")
draw.rectangle((90, 95, 110, 130), fill="saddlebrown")
picture.save("house.png")

print(picture.size, picture.getpixel((265, 45)))
picture.show()
```
```output
(320, 180) (255, 215, 0)
```

### Cut, shrink and turn

```python "One picture, four times"
from PIL import Image, ImageDraw, ImageOps

def make_example():
    picture = Image.new("RGB", (320, 180), "skyblue")
    draw = ImageDraw.Draw(picture)
    draw.rectangle((0, 130, 320, 180), fill="seagreen")
    draw.ellipse((240, 20, 290, 70), fill="gold")
    draw.polygon([(60, 130), (60, 80), (100, 50), (140, 80), (140, 130)], fill="peru")
    return picture

picture = make_example()
versions = [
    picture.crop((40, 40, 160, 160)),
    ImageOps.fit(picture, (120, 120)),
    ImageOps.mirror(picture.crop((40, 40, 160, 160))),
    ImageOps.grayscale(picture.crop((200, 0, 320, 120))).convert("RGB"),
]
strip = Image.new("RGB", (4 * 130 + 10, 140), "white")
for number, version in enumerate(versions):
    strip.paste(version, (10 + number * 130, 10))
print([version.size for version in versions])
strip.show()
```
```output
[(120, 120), (120, 120), (120, 120), (120, 120)]
```

`resize` makes it exactly the size that you say, and if the proportions are different, everything looks stretched. `ImageOps.fit` cuts off a bit instead, so that nothing is squeezed.

### Read and change pixels

With NumPy ([[9.1|lesson 9.1]]), a picture becomes a table of numbers, and you can calculate with all the pixels at once.

```python "Lighter, and only the red"
import numpy as np
from PIL import Image

# A picture made of numbers: red from left to right, blue from top to bottom
high, wide = 100, 200
red = np.linspace(0, 255, wide).astype(np.uint8)
blue = np.linspace(0, 255, high).astype(np.uint8)
pixels = np.zeros((high, wide, 3), dtype=np.uint8)
pixels[:, :, 0] = red
pixels[:, :, 2] = blue[:, None]

print(pixels.shape, "average colour:", pixels.reshape(-1, 3).mean(axis=0).round())

lighter = np.clip(pixels.astype(int) + 80, 0, 255).astype(np.uint8)
both = np.concatenate([pixels, lighter], axis=1)
Image.fromarray(both).show()
```
```output
(100, 200, 3) average colour: [127.   0. 127.]
```

First the height, then the width, then the three colours. A `uint8` can't hold more than 255: 250 + 80 would start again at zero and become 74. That's why we calculate with `int`, cut it off with `clip`, and only then go back.

### A realistic one: a whole folder

```python "Small versions with a name on them"
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps, UnidentifiedImageError

def prepare(folder, target, size=(200, 200), text="© Ana"):
    """Makes small copies of all pictures. Returns what couldn't be opened."""
    target.mkdir(exist_ok=True)
    problems = []
    for path in sorted(folder.iterdir()):
        if path.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"}:
            continue
        try:
            with Image.open(path) as picture:
                small = ImageOps.exif_transpose(picture).convert("RGB")
        except (UnidentifiedImageError, OSError):
            problems.append(path.name)
            continue
        small.thumbnail(size)
        draw = ImageDraw.Draw(small)
        font = ImageFont.load_default(14)
        spot = (small.width - 6, small.height - 4)
        draw.text(spot, text, font=font, fill="white", anchor="rb", stroke_width=1, stroke_fill="black")
        small.save(target / f"{path.stem}.jpg", quality=80)
    return problems

photos = Path("photos")
photos.mkdir()
for name, wide, high, color in [("beach.png", 1200, 800, "khaki"), ("tower.jpg", 600, 1500, "slategray"), ("dot.PNG", 50, 50, "tomato")]:
    Image.new("RGB", (wide, high), color).save(photos / name)
(photos / "broken.jpg").write_text("this isn't a picture")
(photos / "notes.txt").write_text("skip me")

print("problems:", prepare(photos, Path("small")))
for path in sorted(Path("small").iterdir()):
    with Image.open(path) as picture:
        print(path.name, picture.size)
Image.open("small/beach.jpg").show()
```
```output
problems: ['broken.jpg']
beach.jpg (200, 133)
dot.jpg (50, 50)
tower.jpg (80, 200)
```

- `thumbnail` keeps the proportions, and never makes a picture larger. So `dot` stays 50 by 50.
- A phone often saves a photo lying down, with a note: "turn me". `exif_transpose` does what the note says. If you forget it, some photos lie on their side.
- One broken file shouldn't stop the other 299. So it goes on a list, and the work continues.
- The originals stay as they are. Always save to another folder.

## Common mistakes

### Saving a picture with see-through parts as JPEG

```python wrong "cannot write mode RGBA as JPEG"
from PIL import Image

logo = Image.new("RGBA", (50, 50), (255, 0, 0, 128))
logo.save("logo.jpg")
```
```output
Traceback (most recent call last):
  (lines inside Python's libraries left out)
KeyError: 'RGBA'

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  File "main.py", line 4, in <module>
    logo.save("logo.jpg")
    ~~~~~~~~~^^^^^^^^^^^^
  (lines inside Python's libraries left out)
OSError: cannot write mode RGBA as JPEG
```

A PNG can be see-through (that's the A, *alpha*), and a JPEG can't. Use PNG or WebP, or first put it on a white background with `convert("RGB")`.

### Using JPEG for a drawing

JPEG throws away what you hardly see in a photo. In drawings and texts, you get ugly spots around the letters. Use PNG for those. And each time you save a JPEG again, it gets a bit worse. So keep the original.

### Forgetting the result

`picture.rotate(90)` doesn't change `picture`. You need `picture = picture.rotate(90)`.

## Exercises

::: exercise fit-inside "How large will it be?"
Write `fit(size, box)`, without Pillow. `size` is the width and height of a picture, and `box` is the space that you have. Return the new size as whole numbers, so that it fits and keeps its proportions. A picture that's small enough stays as it is. No side gets smaller than 1.

```starter
def fit(size, box):
    return box

print(fit((1200, 800), (300, 300)))
```
hint: By how much do you have to multiply? `min(box_width / width, box_height / height, 1)`.
hint: `max(1, round(...))` for both sides.
```solution
def fit(size, box):
    width, height = size
    scale = min(box[0] / width, box[1] / height, 1)
    return max(1, round(width * scale)), max(1, round(height * scale))

print(fit((1200, 800), (300, 300)))
```

```tests
# Lying, and standing
assert fit((1200, 800), (300, 300)) == (300, 200), f"I got {fit((1200, 800), (300, 300))}."
assert fit((800, 1200), (300, 300)) == (200, 300), f"I got {fit((800, 1200), (300, 300))}."
# A box that isn't square
assert fit((1000, 500), (400, 100)) == (200, 100), f"I got {fit((1000, 500), (400, 100))}."
# Never larger
assert fit((50, 40), (300, 300)) == (50, 40), "A small picture should stay small."
# A very thin one
assert fit((5000, 3), (100, 100)) == (100, 1), f"I got {fit((5000, 3), (100, 100))}. A side can't be 0."
```
```wrong
def fit(size, box):
    width, height = size
    scale = min(box[0] / width, box[1] / height)
    return max(1, round(width * scale)), max(1, round(height * scale))
```
:::

::: exercise contact-sheet "All on one sheet"
Write `sheet(pictures, columns, size)`. It returns a new white picture on which all the pictures are in a grid, from left to right and then the next row. Each gets a square of `size` by `size`, and is made to fit with `ImageOps.fit`. The sheet is just high enough.

```starter
from PIL import Image, ImageOps

def sheet(pictures, columns, size):
    return Image.new("RGB", (size, size), "white")

colors = ["red", "gold", "green", "blue", "purple"]
result = sheet([Image.new("RGB", (90, 60), c) for c in colors], columns=3, size=40)
print(result.size)
result.show()
```
hint: The number of rows is `-(-len(pictures) // columns)`: divide, and round up.
hint: `row, column = divmod(number, columns)`, and `paste(small, (column * size, row * size))`.
```solution
from PIL import Image, ImageOps

def sheet(pictures, columns, size):
    rows = -(-len(pictures) // columns)
    result = Image.new("RGB", (columns * size, rows * size), "white")
    for number, picture in enumerate(pictures):
        row, column = divmod(number, columns)
        result.paste(ImageOps.fit(picture, (size, size)), (column * size, row * size))
    return result

colors = ["red", "gold", "green", "blue", "purple"]
result = sheet([Image.new("RGB", (90, 60), c) for c in colors], columns=3, size=40)
print(result.size)
result.show()
```

```tests
_c = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (9, 9, 9), (90, 0, 90)]
_p = [Image.new("RGB", (30 + 20 * _i, 50), _x) for _i, _x in enumerate(_c)]
_s = sheet(_p, 3, 10)
# The size of the sheet
assert _s.size == (30, 20), f"5 pictures in 3 columns of 10 should give 30 by 20, not {_s.size}."
# The order
assert [_s.getpixel((5 + 10 * (_i % 3), 5 + 10 * (_i // 3))) for _i in range(5)] == _c, "The pictures aren't in the right places."
# An empty place is white
assert _s.getpixel((25, 15)) == (255, 255, 255), "The empty place at the end should be white."
# Exactly full
assert sheet(_p[:4], 2, 10).size == (20, 20) and sheet(_p[:1], 1, 7).size == (7, 7)
# The originals stay the same
assert _p[4].size == (110, 50), "The pictures themselves shouldn't change."
```
```wrong
from PIL import Image, ImageOps

def sheet(pictures, columns, size):
    rows = len(pictures) // columns + 1
    result = Image.new("RGB", (columns * size, rows * size), "white")
    for number, picture in enumerate(pictures):
        row, column = divmod(number, columns)
        result.paste(ImageOps.fit(picture, (size, size)), (column * size, row * size))
    return result
```
:::

## Where to go next

- The [Pillow documentation](https://pillow.readthedocs.io/) has a tutorial, and a list with all the filters.
- Make a program for the terminal out of the last example ([[4.12|lesson 4.12]]), so that you can use it on any folder.
- For reading text in a picture, look at `pytesseract`. For measuring and counting things, at `scikit-image`.
