---
title: How do I run a Python file?
summary: Open a terminal in the file's folder and type `python`, a space, and the name of the file.
related: 1.1, 1.3
source: GE093 | Python documentation | Python Software Foundation | Using the Python interpreter | https://docs.python.org/3/tutorial/interpreter.html
source: GE093 | Python documentation | Python Software Foundation | Using Python on Windows | https://docs.python.org/3/using/windows.html
source: GE093 | Python documentation | Python Software Foundation | Using Python on macOS | https://docs.python.org/3/using/mac.html
---

## Short answer

Open a terminal in the folder where the file is, and type:

```terminal "Run a file"
$ python today.py
Two things to do today:
- water the plants
- call Ben
```

On a Mac or Linux, type `python3` in place of `python`. Don't type the `$`.

This is the file used here. It can be called anything, as long as the name ends in `.py`:

```local today.py "The file"
print("Two things to do today:")
print("- water the plants")
print("- call Ben")
```
```output
Two things to do today:
- water the plants
- call Ben
```

## Open a terminal in the right folder

- **Windows 11:** open the folder in File Explorer, right-click an empty spot and choose **Open in Terminal**.
- **Any computer:** open a terminal, type `cd` and a space, drag the folder into the window, and press Enter.

## Other ways

- **In IDLE,** open the file and press F5.
- **In Visual Studio Code,** install the Python extension and press the triangle at the top right.
- **On Windows,** `py today.py` works too.

Double-clicking a file also runs it on many computers, but the window closes as soon as the program ends, so you may not see the output.

## If it doesn't work

| What you see | What to do |
|---|---|
| `No such file or directory` | The terminal is in another folder, or the name is spelt differently. |
| `python` isn't found | Try `python3` or `py`. If neither works, install Python as in lesson [[1.1\|1.1]]. |
| `SyntaxError` and you see `>>>` | You're inside Python already. Type `exit`, then try again. |
| Nothing at all | The program ran, but it doesn't print anything. |
