---
id: 4.5
title: Text, Unicode and bytes
summary: Why "é" sometimes turns into "Ã©", and how to stop it.
before: strings (lesson 1.7) and reading files (lesson 4.3)
related: 1.7, 4.3, 7.6, 7.1
source: GE093 | Python documentation | Python Software Foundation | Unicode guide | https://docs.python.org/3/howto/unicode.html
source: GE093 | Python documentation | Python Software Foundation | library, open() and str.encode() | https://docs.python.org/3/library/functions.html#open
---

## What it is and when to use it

A computer stores only numbers. So every letter needs a number, and everyone has to agree on which one. That agreement is **Unicode**. It has a number for nearly every sign of nearly every language, and for emoji too. `A` is 65, `é` is 233, `€` is 8364.

A file or a network doesn't store those numbers directly, but small numbers from 0 to 255, called **bytes**. The way to turn text into bytes is an **encoding**. There are many, but one has won: **UTF-8**. Nearly every website uses it.

In Python, these are two types:

- `str` is text. This is what you work with.
- `bytes` is what's stored or sent: files, photos, answers from the internet.

You need this lesson the day you see `CafÃ©` on your screen, or a `UnicodeDecodeError`. That happens when text is read with another encoding than it was written with.

## The syntax

```syntax
data = "café".encode("utf-8")
text = data.decode("utf-8")
raw = b"GIF89a"
---
.encode("utf-8") :: From text to bytes.
.decode("utf-8") :: From bytes back to text. Use the same encoding.
b"GIF89a" :: Bytes, written in your code. Only plain letters, digits and signs fit in here.
```

```values "Text and bytes"
word = "né"
data = word.encode("utf-8")
---
data :: b'n\xc3\xa9' :: `n` is one byte, `é` is two: c3 and a9
len(word) :: 2 :: letters
len(data) :: 3 :: bytes
data[0] :: 110 :: one byte is a number
data.decode("utf-8") :: 'né' :: back to text
ord("é") :: 233 :: the Unicode number of a sign
chr(8364) :: '€' :: the sign with this number
"\u20ac" :: '€' :: the same sign, by its number in hexadecimal
```

### For files

```still "Always say which encoding"
with open("menu.txt", encoding="utf-8") as file:
    text = file.read()

with open("photo.jpg", "rb") as file:
    data = file.read()
```

The `b` in `"rb"` means bytes. Use it for everything that isn't text: photos, music, PDFs, ZIP files. There's no `encoding` then, because nothing is turned into text.

If you leave out `encoding`, Python 3.14 uses what the computer prefers. On many Windows PCs that isn't UTF-8, so a program that works for you goes wrong for someone else. From Python 3.15 on, UTF-8 is the default everywhere.

## Examples

### One letter isn't always one byte

```python "How big is it?"
for text in ["A", "é", "€", "🙂"]:
    data = text.encode("utf-8")
    print(text, ord(text), len(data), data)
```
```output
A 65 1 b'A'
é 233 2 b'\xc3\xa9'
€ 8364 3 b'\xe2\x82\xac'
🙂 128578 4 b'\xf0\x9f\x99\x82'
```

Plain English letters take one byte. The others take two, three or four. That's why you can't just cut bytes in the middle.

### How the strange signs come about

```python "Written as one, read as another"
data = "Café Zoë".encode("utf-8")

print(data.decode("utf-8"))
print(data.decode("latin-1"))
```
```output
Café Zoë
CafÃ© ZoÃ«
```

Now you know what to look for. If you see `Ã` followed by a strange sign, someone read UTF-8 as if it were an old encoding. The file is fine. Read it again with `encoding="utf-8"`.

### An error the other way around

```python wrong "Not UTF-8"
data = "Café".encode("latin-1")
print(data)
print(data.decode("utf-8"))
```
```output
b'Caf\xe9'
Traceback (most recent call last):
  File "main.py", line 3, in <module>
    print(data.decode("utf-8"))
          ~~~~~~~~~~~^^^^^^^^^
UnicodeDecodeError: 'utf-8' codec can't decode byte 0xe9 in position 3: unexpected end of data
```

UTF-8 has strict rules, so Python notices that this isn't it. Often that means the file comes from an old Windows program. Try `encoding="cp1252"`, the most common one for that.

### A realistic one: a file from an unknown program

```python "Try UTF-8 first"
from pathlib import Path

def read_text(path):
    data = Path(path).read_bytes()
    try:
        return data.decode("utf-8-sig"), "utf-8"
    except UnicodeDecodeError:
        return data.decode("cp1252"), "cp1252"

Path("new.txt").write_bytes("Zoë: 3 €".encode("utf-8"))
Path("old.txt").write_bytes("Zoë: 3 €".encode("cp1252"))

for name in ["new.txt", "old.txt"]:
    text, encoding = read_text(name)
    print(f"{name}: {text} ({encoding})")
```
```output
new.txt: Zoë: 3 € (utf-8)
old.txt: Zoë: 3 € (cp1252)
```

This works because old text is almost never correct UTF-8 by accident. It's still a guess: if someone can tell you the encoding, use that. `utf-8-sig` is UTF-8 that also skips an invisible mark that some Windows programs, such as Excel, put at the start of a file.

> **Try this:** save a text of your own with `cp1252`, with an emoji in it. What happens?

## Common mistakes

### Mixing text and bytes

```python wrong "Two different things"
data = b"tea"
print("Drink: " + data)
```
```output
Traceback (most recent call last):
  File "main.py", line 2, in <module>
    print("Drink: " + data)
          ~~~~~~~~~~^~~~~~
TypeError: can only concatenate str (not "bytes") to str
```

Make text of it first:

```python fixed "Decode it"
data = b"tea"
print("Drink: " + data.decode("utf-8"))
```
```output
Drink: tea
```

### `str()` on bytes

```python wrong "With a b and quotes"
data = "tea".encode("utf-8")
print(str(data))
```
```output
b'tea'
```

`str` only makes a text that shows the bytes. It doesn't decode them. Use `data.decode("utf-8")`.

### Making the error go away

```python wrong "A letter is lost"
data = "Zoë".encode("latin-1")
print(data.decode("utf-8", errors="ignore"))
```
```output
Zo
```

`errors="ignore"` throws away what it doesn't understand. The name is now wrong for good. Find out the right encoding instead:

```python fixed "The right encoding"
data = "Zoë".encode("latin-1")
print(data.decode("latin-1"))
```
```output
Zoë
```

### Two texts that look the same

```python wrong "Equal, but not equal"
a = "caf\u00e9"
b = "cafe\u0301"
print(a, b, a == b, len(a), len(b))
```
```output
café café False 4 5
```

There are two ways to write `é`: as one sign, or as an `e` with a loose accent after it. Files from a Mac often have the second one. Bring both to the same form before you compare:

```python fixed "Bring them to one form"
import unicodedata

a = unicodedata.normalize("NFC", "caf\u00e9")
b = unicodedata.normalize("NFC", "cafe\u0301")
print(a == b)
```
```output
True
```

## Exercises

::: exercise byte-length "Does it fit?"
An old system has room for 20 **bytes** in a name. Write `fits(name)`, which returns `True` if the name fits in UTF-8.

```starter
def fits(name):
    return len(name) <= 20

print(fits("Zoë"))
```
hint: First turn the name into bytes with `encode`.
```solution
def fits(name):
    return len(name.encode("utf-8")) <= 20

print(fits("Zoë"))
```

```tests
# A short name fits, and one of 21 plain letters doesn't
assert fits("Zoë") and not fits("a" * 21)
# Exactly 20 plain letters fit
assert fits("a" * 20)
# 15 letters can take 30 bytes
assert not fits("é" * 15), "15 times é takes 30 bytes, so that doesn't fit."
```
```wrong
def fits(name):
    return len(name) <= 20
```
:::

::: exercise repair "Repair the text"
`broken` was written as UTF-8, but read as `latin-1`. Write `repair(text)`, which gives the right text back.

```starter
def repair(text):
    return text

broken = "CrÃ¨me brÃ»lÃ©e"
print(repair(broken))
```
hint: Undo the mistake: turn the text back into the bytes it came from.
hint: Encode it with the wrong encoding, and decode it with the right one.
```solution
def repair(text):
    return text.encode("latin-1").decode("utf-8")

broken = "CrÃ¨me brÃ»lÃ©e"
print(repair(broken))
```
The reading went wrong in one step, so it can be undone in one step. That only works if no letters were lost on the way.

```tests
# The dessert is back
assert repair("CrÃ¨me brÃ»lÃ©e") == "Crème brûlée", f"I got {repair('CrÃ¨me brÃ»lÃ©e')!r}."
# It works for other words
assert repair("naïve".encode("utf-8").decode("latin-1")) == "naïve"
```
```wrong
def repair(text):
    return "Crème brûlée"
```
:::

::: exercise is-png "Is it really a PNG?"
The extension of a file can lie. A real PNG picture always starts with the bytes `b"\x89PNG"`. Write `is_png(path)`, which looks at the first bytes of the file.

```starter
from pathlib import Path

def is_png(path):
    return str(path).endswith(".png")

Path("photo.png").write_bytes(b"\x89PNG and the rest")
Path("fake.png").write_text("just text", encoding="utf-8")
print(is_png("photo.png"), is_png("fake.png"))
```
hint: Open it with mode `"rb"`, and read 4 bytes with `file.read(4)`.
hint: Bytes can be compared with `==`, just like strings.
```solution
from pathlib import Path

def is_png(path):
    with open(path, "rb") as file:
        return file.read(4) == b"\x89PNG"

Path("photo.png").write_bytes(b"\x89PNG and the rest")
Path("fake.png").write_text("just text", encoding="utf-8")
print(is_png("photo.png"), is_png("fake.png"))
```
`read(4)` reads only four bytes, so it's quick for a large file too.

```tests
# The real one
Path("_a.jpg").write_bytes(b"\x89PNG\r\n\x1a\n1234")
assert is_png("_a.jpg") is True, "This one has the wrong extension, but it's a real PNG."
# The fake one
Path("_b.png").write_bytes(b"GIF89a")
assert is_png("_b.png") is False, "This one starts with GIF89a."
# An empty file
Path("_c.png").write_bytes(b"")
assert is_png("_c.png") is False
```
```wrong
def is_png(path):
    with open(path, "rb") as file:
        return b"PNG" in file.read()[:2] or str(path).endswith(".png")
```
:::

## Quiz

```quiz
? What does this print?
| print(len("é".encode("utf-8")))
- `1` :: It's one letter, but in UTF-8 it takes more than one byte.
+ `2` :: `é` is stored as two bytes.
- `5` :: That's the number of characters in `utf-8`.

? You read a file and see `MÃ¼nchen`. What happened?
- The file is damaged :: The bytes are fine.
+ UTF-8 was read as an old encoding :: Read it again with `encoding="utf-8"`.
- The font is missing :: Then you'd see little squares.

? How do you open a photo to copy it?
- `open("a.jpg", encoding="utf-8")` :: A photo isn't text, so this gives an error.
+ `open("a.jpg", "rb")` :: Read the bytes as they are.
- `open("a.jpg", "r")` :: That also tries to make text of it.
```
