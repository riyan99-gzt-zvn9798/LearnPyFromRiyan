---
id: 1.1
title: Setting up and running Python
summary: Run your first code on this page, then install Python and run a program on your own computer.
related: 1.2, 1.3, how-to/run-a-python-file
source: GE011 | Automate the Boring Stuff with Python, 3rd edition | Al Sweigart | chapter 1, Python Basics | https://automatetheboringstuff.com/3e/chapter1.html
source: GE142 | Think Python, 3rd edition | Allen B. Downey | chapter 1, Programming as a way of thinking | https://allendowney.github.io/ThinkPython/chap01.html
source: GE054 | Introduction to Python Programming | OpenStax | section 2.1, The Python shell | https://openstax.org/books/introduction-python-programming/pages/2-1-the-python-shell
source: GE130 | The Coder's Apprentice | Pieter Spronck | chapter 2, Using Python | http://www.spronck.net/pythonbook/
source: GE093 | Python documentation | Python Software Foundation | Using Python on Windows | https://docs.python.org/3/using/windows.html
source: GE093 | Python documentation | Python Software Foundation | Using Python on macOS | https://docs.python.org/3/using/mac.html
source: GE093 | Python documentation | Python Software Foundation | Using Python on Unix platforms | https://docs.python.org/3/using/unix.html
source: GE093 | Python documentation | Python Software Foundation | Using the Python interpreter | https://docs.python.org/3/tutorial/interpreter.html
---

## What it is and when to use it

Python is a language for telling a computer what to do. You write instructions as plain text, and a program called the **Python interpreter** reads them and carries them out. The text is your **code**. Carrying it out is called **running** it.

There are three places to run Python, and each is good at something different:

| Where | Good for |
|---|---|
| The boxes on this site | Learning. There's nothing to install. |
| The Python prompt | Trying one line and seeing the answer at once. |
| A file on your computer | Real programs that you keep and run again. |

You can do most of this course without installing anything. Install Python when you want to work with your own files, or make something you'll use away from this site.

## Run code on this page

This box holds a one-line program. Press **Run**.

```python "Your first program"
print("Python is running")
```
```output
Python is running
```

`print` shows something on the screen. The striped paper under the box is where the output appears.

Now click inside the box, change the words between the quotes, and press Run again. You can also press Ctrl and Enter together. If the code stops working, **Undo my changes** brings back the original.

The first run takes a few seconds, because your browser is fetching Python. After that it's quick.

## Install Python

Get Python from [python.org/downloads](https://www.python.org/downloads/), which is the official site. This course is written for Python 3.14, and a newer version is fine too.

### On Windows

1. Get the **Python install manager**, either from python.org or from the Microsoft Store. They're the same program.
2. Open the Start menu, type `terminal` and press Enter. A window opens where you type commands.
3. Type `python` and press Enter. If there's no Python yet, the install manager downloads the newest version.

### On a Mac

1. Download the macOS installer from python.org and open it.
2. Follow the steps. You'll be asked for an administrator's name and password.
3. At the end, a folder called Python 3.14 opens. Double-click **Install Certificates.command** in it, so that Python can open secure websites later.
4. Open the Terminal app. On a Mac, type `python3` wherever this course says `python`.

### On Linux

Python is almost always there already. Open a terminal and type `python3 --version`. As on a Mac, the command is `python3`.

### Check that it worked

Type this in the terminal. The `$` stands for the terminal's own prompt, so don't type it.

```terminal "Ask Python for its version"
$ python --version
Python 3.14.8
```

Any version that starts with 3.14 or higher will do. If you see 2.7, or the command isn't found, try `python3`. On Windows, `py` works as well.

## The syntax

### Print something

```syntax
print("Python is running")
---
print :: The name of the instruction. It shows something on the screen.
("Python is running") :: The brackets hold what you want to show.
"Python is running" :: Text always goes between quotes. The quotes themselves aren't shown.
```

### Run a file from the terminal

```syntax
python greeting.py
---
python :: Starts the Python interpreter. On a Mac or Linux, type `python3`.
greeting.py :: The file to run. Python files end in `.py`.
```

## Examples

### Three lines in a box

```python "A program with more than one line"
print("Kitchen light: on")
print("Heating: off")
print("Front door: locked")
```
```output
Kitchen light: on
Heating: off
Front door: locked
```

Python starts at the top and runs one line after another.

### Python as a calculator

```python "Python works out the answer first"
print(19 + 23)
print(12 * 30)
print(100 - 45)
```
```output
42
360
55
```

There are no quotes here, because these are numbers and not text. `*` means "times". Python works out each sum, and `print` shows the result.

### Talk to Python at the prompt

Type `python` in the terminal with nothing after it. Python tells you its version and then shows `>>>`. That's the **prompt**: Python is waiting for you to type a line.

```terminal "At the prompt, answers appear by themselves"
$ python
>>> 12 * 30
360
>>> print("Good evening")
Good evening
>>> "Good evening"
'Good evening'
>>> exit
```

You don't need `print` here. The prompt shows the value of whatever you type, which makes it handy for a quick check. Text appears with quotes round it, so you can tell it from a number. Type `exit` to go back to the terminal.

### Save a program in a file

The prompt forgets everything when you close it. To keep a program, save it in a file.

You need an **editor**, which is a program for writing plain text. IDLE comes with Python: type `python -m idlelib` in the terminal, then choose **New File** from its File menu. Many people like Visual Studio Code, which is also free. A word processor such as Word won't do, because it adds formatting that Python can't read.

1. Make a new file and type the program below, or copy it.
2. Save it as `evening.py` in a folder that's easy to find.
3. Open a terminal in that folder. On Windows 11, right-click an empty spot in the folder and choose **Open in Terminal**. Anywhere else, type `cd`, a space and the name of the folder.
4. Type `python evening.py` and press Enter.

```local evening.py "A program to save and run on your computer"
print("Kitchen light: off")
print("Minutes until bedtime:", 2 * 45)
```
```output
Kitchen light: off
Minutes until bedtime: 90
```

In the terminal it looks like this:

```terminal "Run the file"
$ python evening.py
Kitchen light: off
Minutes until bedtime: 90
```

In IDLE you can press F5 to do the same.

> **Try this:** change the file so that it prints a third line. Save it, then run it again. If the new line doesn't show up, the file wasn't saved.

## Common mistakes

### Expecting a file to show answers by itself

```python wrong "This program prints nothing"
12 * 30
```
```output

```

The prompt shows the value of every line you type. A file doesn't, and neither do the boxes on this site. Python works out the answer and throws it away. Use `print`:

```python fixed "Ask for the answer"
print(12 * 30)
```
```output
360
```

### Typing a terminal command into Python

```python wrong "This is a command for the terminal, not Python code"
python evening.py
```
```output
  File "main.py", line 1
    python evening.py
           ^^^^^^^
SyntaxError: invalid syntax
```

`python evening.py` starts Python, so it belongs in the terminal. If you see `>>>`, you're already inside Python. Type `exit` first, then run the command.

### Forgetting the quotes

```python wrong "Python thinks these words are code"
print(Good evening)
```
```output
  File "main.py", line 1
    print(Good evening)
          ^^^^^^^^^^^^
SyntaxError: invalid syntax. Perhaps you forgot a comma?
```

Without quotes, Python tries to read the words as code, and two words side by side mean nothing to it. The last line offers a guess, but a comma isn't what's missing here.

```python fixed "Quotes mark the text"
print("Good evening")
```
```output
Good evening
```

### The terminal says it can't open the file

The message ends in `No such file or directory`. Python started, but the file isn't in the folder where the terminal is. Check three things:

- **The folder.** Open the terminal in the folder where you saved the file.
- **The name.** The spelling has to match exactly.
- **The ending.** Windows may hide a second one, so that `evening.py` is really `evening.py.txt`. In File Explorer, choose View, then Show, then File name extensions.

## Exercises

Write your answer in the box and press "Check my answer". Your code is saved in this browser.

::: exercise change-text "Change the message"
Change this program so that it prints `The shop is open`.

```starter
print("The shop is closed")
```
hint: Leave `print`, the brackets and the quotes as they are.
hint: Only one word between the quotes has to change.
```solution
print("The shop is open")
```
Everything between the quotes appears exactly as you typed it, including capital letters and spaces.

```tests
# It prints `The shop is open`
assert _output.strip() == "The shop is open", f"It printed `{_output.strip()}`."
```
```wrong
print("The shop is Open")
```
:::

::: exercise second-line "Add a line"
Keep the first line, and add a second one that prints `Tuesday: chess`.

```starter
print("Monday: swimming")
```
hint: Each instruction goes on a line of its own.
hint: The new line looks just like the first, with other words between the quotes.
```solution
print("Monday: swimming")
print("Tuesday: chess")
```
Each `print` starts a new line of output.

```tests
# The first line is still `Monday: swimming`
assert _output.splitlines()[:1] == ["Monday: swimming"], "Keep the first line as it was."
# The second line is `Tuesday: chess`
assert _output.splitlines()[1:] == ["Tuesday: chess"], f"After the first line it printed `{' / '.join(_output.splitlines()[1:]) or 'nothing'}`."
```
```wrong
print("Monday: swimming Tuesday: chess")
```
:::

::: exercise let-python-count "Let Python do the sum"
One ticket costs 12. Write a program that prints the price of 7 tickets. Don't work it out yourself: let Python do it.

```starter
# Write your line below this one.
```
hint: The sign for "times" is `*`.
hint: Put the sum between the brackets of `print`, without quotes.
```solution
print(12 * 7)
```
With quotes, `print("12 * 7")` would show the sum itself instead of its answer.

```tests
# It prints 84
assert _output.strip() == "84", f"It printed `{_output.strip() or 'nothing'}`."
# Python works out the answer
assert "84" not in _source and "*" in _source, "Give Python the sum, not the answer."
```
```wrong
print("12 * 7")
```
```wrong
print(84)
```
:::

## Quiz

```quiz
? What does this print?
| print(20 + 5)
- `20 + 5` :: That would need quotes round the sum. Without them, Python works it out first.
+ `25` :: Python works out the sum, and `print` shows the answer.
- `print(25)` :: `print` is the instruction. It isn't part of the output.

? You see `>>>` in the terminal. What does it mean?
+ Python is waiting for a line of code :: That's the Python prompt. Type a line and press Enter, or type `exit` to leave.
- The program has finished :: When a program finishes, you go back to the terminal's own prompt.
- Something went wrong :: It isn't an error. It's how Python says it's ready.

? You save a file with one line in it: `7 * 8`. What do you see when you run it?
- `56` :: The prompt would show that. A file only shows what you print.
+ Nothing :: Python works out the answer, but nobody asked it to print anything.
- An error :: The line is fine. It just has no visible effect.

? Where do you type `python evening.py`?
- After `>>>` :: At that prompt you're already inside Python, and this isn't Python code.
- On the first line of `evening.py` :: The file holds the program. This command starts it.
+ In the terminal :: The command starts Python and tells it which file to run.
```
