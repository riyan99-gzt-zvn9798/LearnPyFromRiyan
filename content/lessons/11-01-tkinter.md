---
id: 11.1
title: Desktop apps with Tkinter
summary: Give your program a window, with buttons, text fields and lists.
before: functions (module 2), and classes (lessons 5.1 and 5.2) for the last example
related: 2.7, 5.2, 7.13, 11.2, 11.3
source: GE081 | Practice Python Projects | Sundeep Agarwal | Tkinter introduction | https://learnbyexample.github.io/practice_python_projects/mcq/tkinter_intro.html
source: GE006 | A Practical Introduction to Python Programming | Brian Heinold | GUI Programming with Tkinter | https://www.brianheinold.net/python/python_book.html
---

## What it is and when to use it

**Tkinter** makes windows with buttons, text fields, menus and lists. It comes with Python, so there's nothing to install, and your program works on Windows, Mac and Linux.

You'd use it for small tools: a form for a colleague who doesn't like the terminal, a converter, a program that shows pictures one after the other. It's not made for something that has to look very modern, or for phones. For that there's [[11.3|Kivy]], or a website ([[10.2|module 10]]).

## Set it up

On Windows and Mac, Tkinter came with Python. Check it with this command. A small window appears:

```still "In a terminal"
python -m tkinter
```

On Linux, you may have to install it first, for instance with `sudo apt install python3-tk`.

A browser can't open such windows, so you run the examples on this page on your own computer. The exercises do run here.

## How it works

Every program with a window has the same four steps:

1. Make the window.
2. Make the **widgets**: labels, buttons, fields. For each one, you say what it belongs to.
3. Give each widget a place. That's what `grid` is for, with rows and columns.
4. Start the **main loop**. From then on, the program waits until someone clicks or types, and calls your functions.

That last step is new. Your program doesn't run from top to bottom any more. It *reacts*.

| Widget | What it's for |
|---|---|
| `ttk.Label` | a text or a picture |
| `ttk.Button` | something to click |
| `ttk.Entry` | one line of text |
| `tk.Text` | many lines |
| `ttk.Checkbutton` | on or off |
| `ttk.Combobox` | choose from a list |
| `tk.Listbox` | a list with lines |
| `ttk.Frame` | a box for other widgets |

Take the ones from `ttk` if there is one: they look like the rest of your computer.

## Examples

### A button that counts

```window counter.py tk-counter.png "Click, and something happens"
import tkinter as tk
from tkinter import ttk

window = tk.Tk()
window.title("Counter")

count = tk.IntVar(value=0)


def add():
    count.set(count.get() + 1)


frame = ttk.Frame(window, padding=20)
frame.grid()
ttk.Label(frame, text="Visitors:").grid(row=0, column=0)
ttk.Label(frame, textvariable=count, font=("", 24)).grid(row=0, column=1, padx=10)
button = ttk.Button(frame, text="One more", command=add)
button.grid(row=1, column=0, columnspan=2, pady=(10, 0))

window.mainloop()
---
for _ in range(3): button.invoke()
wait()
assert count.get() == 3
---
A small window called Counter, with the text Visitors, the number 3 in large letters, and below it a button with the text One more.
```

- `count` is a variable of Tkinter. The label with `textvariable=count` always shows its value. You change the variable, and the window changes along.
- `command=add` says which function to call after a click. Without brackets: you hand over the function, and don't call it yourself.

### A form

```window tip.py tk-tip.png "Work out the tip"
import tkinter as tk
from tkinter import ttk


def tip_text(bill, percent):
    """The answer as text, also if something is wrong. It knows nothing about windows."""
    try:
        amount = float(bill.replace(",", "."))
    except ValueError:
        return "Type an amount, such as 42.50"
    if amount < 0:
        return "The bill can't be below zero"
    tip = amount * percent / 100
    return f"Tip {tip:.2f}, together {amount + tip:.2f}"


def work_out(event=None):
    answer.set(tip_text(bill.get(), percent.get()))


window = tk.Tk()
window.title("Tip")
window.columnconfigure(0, weight=1)

frame = ttk.Frame(window, padding=20)
frame.grid(sticky="ew")
frame.columnconfigure(1, weight=1)

bill, percent, answer = tk.StringVar(), tk.IntVar(value=10), tk.StringVar()

ttk.Label(frame, text="The bill").grid(row=0, column=0, sticky="w")
field = ttk.Entry(frame, textvariable=bill)
field.grid(row=0, column=1, sticky="ew", padx=(10, 0))

ttk.Label(frame, text="Tip").grid(row=1, column=0, sticky="w")
choices = ttk.Frame(frame)
choices.grid(row=1, column=1, sticky="w", padx=(10, 0), pady=10)
for value in [5, 10, 15]:
    ttk.Radiobutton(choices, text=f"{value}%", variable=percent, value=value, command=work_out).grid(row=0, column=value)

button = ttk.Button(frame, text="Work it out", command=work_out)
button.grid(row=2, column=1, sticky="e")
ttk.Label(frame, textvariable=answer).grid(row=3, column=0, columnspan=2, sticky="w", pady=(10, 0))

window.bind("<Return>", work_out)
field.focus()
window.mainloop()
---
bill.set("42,50"); percent.set(15); button.invoke(); wait()
assert answer.get() == "Tip 6.38, together 48.88", answer.get()
shot()
bill.set("many"); work_out(); assert "amount" in answer.get()
bill.set("-3"); work_out(); assert "zero" in answer.get()
---
A window called Tip. The bill is 42,50, the choice 15 percent is marked, and at the bottom it says: Tip 6.38, together 48.88.
```

- `sticky="w"` glues a widget to the left (west), and `"ew"` stretches it from left to right.
- `columnconfigure(1, weight=1)` says that this column gets the extra room when someone makes the window wider.
- `bind("<Return>", ...)` reacts to a key. Such a function gets an `event`, and a button doesn't pass one. With `event=None`, the same function works for both.
- The calculation is in a function of its own. That one you can test without a window ([[7.13|lesson 7.13]]).

### A realistic one: a list that's kept

```window todo.py tk-todo.png "Things to do"
import json
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk


class TodoApp(ttk.Frame):
    """A list with things to do. After each change, it's saved in a file."""

    def __init__(self, window, path):
        super().__init__(window, padding=15)
        self.path = path
        self.new = tk.StringVar()

        self.field = ttk.Entry(self, textvariable=self.new)
        self.field.bind("<Return>", self.add)
        self.list = tk.Listbox(self, height=8, activestyle="none")
        bar = ttk.Scrollbar(self, command=self.list.yview)
        self.list.config(yscrollcommand=bar.set)
        self.list.bind("<<ListboxSelect>>", self.show_buttons)
        self.done = ttk.Button(self, text="Done", command=self.remove)

        self.field.grid(row=0, column=0, columnspan=2, sticky="ew")
        self.list.grid(row=1, column=0, sticky="nsew", pady=10)
        bar.grid(row=1, column=1, sticky="ns", pady=10)
        self.done.grid(row=2, column=0, sticky="w")
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        for item in self.load():
            self.list.insert("end", item)
        self.show_buttons()
        self.field.focus()

    def load(self):
        if not self.path.exists():
            return []
        return json.loads(self.path.read_text(encoding="utf-8"))

    def save(self):
        items = self.list.get(0, "end")
        self.path.write_text(json.dumps(items, ensure_ascii=False), encoding="utf-8")

    def add(self, event=None):
        text = self.new.get().strip()
        if text in self.list.get(0, "end"):
            messagebox.showinfo("Already there", f"{text} is on your list.")
        elif text:
            self.list.insert("end", text)
            self.save()
        self.new.set("")

    def remove(self):
        for index in self.list.curselection():
            self.list.delete(index)
        self.save()
        self.show_buttons()

    def show_buttons(self, event=None):
        """The button only works if a line is chosen."""
        self.done.config(state="normal" if self.list.curselection() else "disabled")


if __name__ == "__main__":
    window = tk.Tk()
    window.title("To do")
    window.minsize(260, 280)
    window.columnconfigure(0, weight=1)
    window.rowconfigure(0, weight=1)
    app = TodoApp(window, Path("todo.json"))
    app.grid(sticky="nsew")
    window.mainloop()
---
said = []
messagebox.showinfo = lambda title, text: said.append(text)
for text in ["Call Bo", "Paint the door", "Buy tea", "Buy tea", "  "]:
    app.new.set(text); app.add()
assert app.load() == ["Call Bo", "Paint the door", "Buy tea"] and said == ["Buy tea is on your list."]
assert str(app.done["state"]) == "disabled"
app.list.selection_set(1); app.show_buttons(); wait()
assert str(app.done["state"]) == "normal"
shot()
app.done.invoke()
assert app.load() == ["Call Bo", "Buy tea"]
---
A window called To do, with an empty text field, a list with Call Bo, Paint the door and Buy tea, of which the second line is chosen, and a button Done.
```

Once a program has more than a few widgets, put it in a class. Everything that the functions share is then in `self`, and you don't need global variables.

## Common mistakes

### `command=add()`

With brackets, Python calls the function right away, while it's making the button. After that, the button does nothing. Write `command=add`. If the function needs an argument, use `command=lambda: add(5)`.

### The window freezes

While your function is busy, the window can't react. So never use `time.sleep`. If something has to happen later or again and again, ask the window to call you back:

```window clock.py "A clock, with after"
import tkinter as tk
from datetime import datetime

window = tk.Tk()
label = tk.Label(window, font=("", 40), padx=30, pady=20)
label.grid()


def tick():
    label["text"] = f"{datetime.now():%H:%M:%S}"
    window.after(1000, tick)          # call me again in a second


tick()
window.mainloop()
---
first = label["text"]
wait(1.3)
assert label["text"] != first and len(first) == 8
```

Something that takes long, such as a large download, belongs in a thread ([[6.12|lesson 6.12]]). But only the main thread may touch the widgets.

### `pack` and `grid` in one box

There are two ways to give widgets a place. In the same frame, use only one of them, or you'll get an error. This page uses `grid` everywhere.

## Exercises

These are about the part behind the window. So they run here, and are checked right away.

::: exercise convert-logic "Behind the window of a converter"
Write `to_miles(text)` for a window in which people type kilometres. It returns a text for the label: for `"10"` it's `10 km is 6.2 miles`, with one decimal for the miles. A comma as the decimal sign is fine, too. If it isn't a number, or below zero, it returns `Type a distance, such as 12.5`. The function must never stop with an error.

```starter
def to_miles(text):
    return f"{text} km is {float(text)} miles"

print(to_miles("10"))
```
hint: One kilometre is 0.621371 miles.
hint: `f"{number:g}"` writes 10.0 as `10`, and 12.5 as `12.5`.
```solution
def to_miles(text):
    try:
        distance = float(text.replace(",", "."))
    except ValueError:
        distance = -1
    if not distance >= 0:
        return "Type a distance, such as 12.5"
    return f"{distance:g} km is {distance * 0.621371:.1f} miles"

print(to_miles("10"))
```

```tests
# Whole numbers
assert to_miles("10") == "10 km is 6.2 miles", f"I got {to_miles('10')!r}."
assert to_miles("0") == "0 km is 0.0 miles"
# With a decimal sign, and spaces
assert to_miles("12.5") == to_miles("12,5") == "12.5 km is 7.8 miles", f"I got {to_miles('12,5')!r}."
assert to_miles(" 10 ") == "10 km is 6.2 miles"
# Everything else
for _t in ["", "far", "-3", "1.2.3", "nan"]:
    assert to_miles(_t) == "Type a distance, such as 12.5", f"For {_t!r} I got {to_miles(_t)!r}."
```
```wrong
def to_miles(text):
    try:
        distance = float(text.replace(",", "."))
    except ValueError:
        return "Type a distance, such as 12.5"
    return f"{distance:g} km is {distance * 0.621371:.1f} miles"
```
:::

::: exercise stopwatch-logic "A stopwatch, without a clock"
Write the class `Stopwatch` for a window with one button and one label. `press(now)` starts it, or stops it if it's running. `text(now)` gives the time on the label, as `0:07.5`: minutes, seconds with two digits, and tenths. After stopping and starting again, it goes on counting. The window passes the time in seconds, so you can test it without waiting.

```starter
class Stopwatch:
    def press(self, now):
        pass

    def text(self, now):
        return "0:00.0"

watch = Stopwatch()
watch.press(100)
print(watch.text(107.5))
```
hint: Keep two things: the seconds from earlier runs, and when the current one started (or `None`).
hint: `divmod(tenths, 600)` gives the minutes and what's left. Work with whole tenths of a second.
```solution
class Stopwatch:
    def __init__(self):
        self.before = 0
        self.started = None

    def seconds(self, now):
        return self.before + (now - self.started if self.started is not None else 0)

    def press(self, now):
        if self.started is None:
            self.started = now
        else:
            self.before = self.seconds(now)
            self.started = None

    def text(self, now):
        minutes, rest = divmod(int(self.seconds(now) * 10), 600)
        return f"{minutes}:{rest // 10:02}.{rest % 10}"

watch = Stopwatch()
watch.press(100)
print(watch.text(107.5))
```

```tests
_w = Stopwatch()
# Not started yet
assert _w.text(50) == "0:00.0"
# Running
_w.press(100)
assert _w.text(107.5) == "0:07.5" and _w.text(165.25) == "1:05.2", f"After 7.5 seconds it says {_w.text(107.5)}, and after 65.25 {_w.text(165.25)}."
# Stopped: the time stands still
_w.press(110)
assert _w.text(110) == _w.text(500) == "0:10.0", f"After stopping at 10 seconds, it says {_w.text(500)}."
# Going on
_w.press(600)
assert _w.text(605) == "0:15.0", f"5 seconds later, it should say 0:15.0, not {_w.text(605)}."
# Stopping a second time
_w.press(610)
assert _w.text(900) == "0:20.0", f"10 seconds, and then 10 more. After stopping again it should say 0:20.0, not {_w.text(900)}."
# Two watches
assert Stopwatch().text(605) == "0:00.0"
# Started at the moment 0
_z = Stopwatch(); _z.press(0)
assert _z.text(3) == "0:03.0", "It should also work if it's started when the clock says 0."
```
```wrong
class Stopwatch:
    def __init__(self):
        self.before = 0
        self.started = None

    def press(self, now):
        if self.started is None:
            self.started = now
        else:
            self.before = now - self.started
            self.started = None

    def text(self, now):
        seconds = self.before + (now - self.started if self.started is not None else 0)
        minutes, rest = divmod(int(seconds * 10), 600)
        return f"{minutes}:{rest // 10:02}.{rest % 10}"
```
:::

## Where to go next

- Make a window around the two exercises above.
- `tkinter.filedialog` lets people choose a file, and `tk.Canvas` is for drawing.
- The official documentation has a good overview, under [tkinter](https://docs.python.org/3/library/tkinter.html). Very complete, with Python examples, is [TkDocs](https://tkdocs.com/tutorial/).
- To give your program to someone without Python, look at PyInstaller. It makes one file that they can start.
