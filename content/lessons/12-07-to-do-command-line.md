---
id: 12.7
title: To-do list for the command line
summary: A real command, with help, options and clear errors, that you'll use every day.
before: JSON, paths and command-line programs (lessons 4.4, 4.7 and 4.12)
related: 4.4, 4.7, 4.12, 7.9, 7.14, 11.1
source: GE011 | Automate the Boring Stuff with Python, 3rd Edition | Al Sweigart | Chapter 12: Designing and Deploying Command Line Programs | https://automatetheboringstuff.com/3e/chapter12.html
source: GE081 | Practice Python Projects | Sundeep Agarwal | Python CLI application | https://learnbyexample.github.io/practice_python_projects/calculator/calc_py_cli.html
---

## What you'll make

```still "This is how it goes"
$ python todo.py add "paint the door" --due 2026-12-28
1. paint the door (2026-12-28)
$ python todo.py add "call Bo"
2. call Bo
$ python todo.py done 2
done: call Bo
$ python todo.py
1. paint the door (2026-12-28)
```

A program for the terminal doesn't ask questions. You say everything in one line, and it answers right away. That sounds old-fashioned, but it's fast, and other programs can use it as well.

The list is kept in a JSON file. This project runs on your own computer. The steps you do here, because they're about functions without a terminal.

## Step by step

One rule makes this easy: the functions in steps 1 to 3 get a list and give something back. They don't know about files or about the terminal.

### Step 1: add something

::: exercise todo-add "A new task"
A task is a dictionary: `{"id": 1, "text": "call Bo", "due": None, "done": False}`. Write `add(tasks, text, due=None)`. It puts a new task at the end of the list, and returns it. The number is one higher than the highest number in the list (also if some have been removed), and 1 for the first. For an empty text, it raises a `ValueError` with `what do you want to do?`

```starter
def add(tasks, text, due=None):
    task = {"id": len(tasks), "text": text, "due": due, "done": False}
    tasks.append(task)
    return task

tasks = []
print(add(tasks, "call Bo"))
```
hint: `max((task["id"] for task in tasks), default=0) + 1`
```solution
def add(tasks, text, due=None):
    text = text.strip()
    if not text:
        raise ValueError("what do you want to do?")
    number = max((task["id"] for task in tasks), default=0) + 1
    task = {"id": number, "text": text, "due": due, "done": False}
    tasks.append(task)
    return task

tasks = []
print(add(tasks, "call Bo"))
```

```tests
_t = []
# The first one
_a = add(_t, " call Bo ")
assert _a == {"id": 1, "text": "call Bo", "due": None, "done": False}, f"I got {_a}."
assert _t == [_a], "The task should be in the list."
# With a day
_b = add(_t, "paint", due="2026-12-28")
assert _b["id"] == 2 and _b["due"] == "2026-12-28"
# After removing one
del _t[0]
assert add(_t, "tea")["id"] == 3, "Number 1 was removed, and 2 is still there. The new one should be 3."
# Without a text
for _x in ["", "   "]:
    try:
        add(_t, _x)
    except ValueError as _problem:
        assert str(_problem) == "what do you want to do?"
    else:
        raise AssertionError("An empty text should give a ValueError.")
assert len(_t) == 2, "An empty task shouldn't be in the list."
```
```wrong
def add(tasks, text, due=None):
    if not text:
        raise ValueError("what do you want to do?")
    task = {"id": len(tasks) + 1, "text": text, "due": due, "done": False}
    tasks.append(task)
    return task
```
:::

### Step 2: done!

::: exercise todo-done "Tick it off"
Write `done(tasks, number)`. It sets `"done"` of that task to `True`, and returns the task. If the number isn't there, it raises a `LookupError` with `there's no task 9`. If it was done already, with `task 2 is done already`.

```starter
def done(tasks, number):
    tasks[number]["done"] = True
    return tasks[number]

tasks = [{"id": 2, "text": "call Bo", "due": None, "done": False}]
print(done(tasks, 2))
```
hint: Go through the list, and compare the `"id"`. The number isn't the place in the list.
```solution
def done(tasks, number):
    for task in tasks:
        if task["id"] == number:
            if task["done"]:
                raise LookupError(f"task {number} is done already")
            task["done"] = True
            return task
    raise LookupError(f"there's no task {number}")

tasks = [{"id": 2, "text": "call Bo", "due": None, "done": False}]
print(done(tasks, 2))
```

```tests
_t = [{"id": 2, "text": "a", "due": None, "done": False}, {"id": 5, "text": "b", "due": None, "done": False}]
# The number, and not the place
assert done(_t, 5) is _t[1] and [_x["done"] for _x in _t] == [False, True], f"After done(tasks, 5), the list is {_t}."
def _error(number):
    try:
        return f"no error, but {done(_t, number)}"
    except LookupError as _problem:
        return str(_problem).strip("'\"")
# Not there
assert _error(9) == "there's no task 9" and _error(1) == "there's no task 1", f"For task 9 I got: {_error(9)}"
# Twice
assert _error(5) == "task 5 is done already", f"The second time I got: {_error(5)}"
assert _t[0]["done"] is False
```
```wrong
def done(tasks, number):
    task = [task for task in tasks if task["id"] == number][0]
    task["done"] = True
    return task
```
:::

### Step 3: show the list

::: exercise todo-show "The most urgent first"
Write `show(tasks, everything=False)`, which returns a list of lines. Tasks with a day come first, the earliest at the top. Then the ones without a day, in the order of their number. A line is `1. paint the door (2026-12-28)`, or without a day `2. call Bo`. Tasks that are done are left out. With `everything=True` they're there too, with ` [done]` at the end. The list of tasks itself keeps its order.

```starter
def show(tasks, everything=False):
    return [task["text"] for task in tasks]

tasks = [{"id": 1, "text": "call Bo", "due": None, "done": False}, {"id": 2, "text": "paint the door", "due": "2026-12-28", "done": False}]
print("\n".join(show(tasks)))
```
hint: `sorted(tasks, key=lambda task: (task["due"] is None, task["due"] or "", task["id"]))`. `False` comes before `True`.
```solution
def show(tasks, everything=False):
    lines = []
    for task in sorted(tasks, key=lambda task: (task["due"] is None, task["due"] or "", task["id"])):
        if task["done"] and not everything:
            continue
        line = f"{task['id']}. {task['text']}"
        if task["due"]:
            line += f" ({task['due']})"
        if task["done"]:
            line += " [done]"
        lines.append(line)
    return lines

tasks = [{"id": 1, "text": "call Bo", "due": None, "done": False}, {"id": 2, "text": "paint the door", "due": "2026-12-28", "done": False}]
print("\n".join(show(tasks)))
```

```tests
def _task(number, text, due=None, done=False):
    return {"id": number, "text": text, "due": due, "done": done}
_t = [_task(4, "d"), _task(1, "a"), _task(2, "b", "2027-01-05"), _task(3, "c", "2026-12-28"), _task(5, "e", "2026-01-01", True)]
# The order, without what's done
assert show(_t) == ["3. c (2026-12-28)", "2. b (2027-01-05)", "1. a", "4. d"], f"I got {show(_t)}."
# Everything
assert show(_t, everything=True)[0] == "5. e (2026-01-01) [done]" and len(show(_t, everything=True)) == 5, f"With everything=True I got {show(_t, everything=True)}."
# The same day
assert show([_task(2, "x", "2027-01-01"), _task(1, "y", "2027-01-01")]) == ["1. y (2027-01-01)", "2. x (2027-01-01)"], "On the same day, the lower number comes first."
# Nothing, and the list keeps its order
assert show([]) == [] and [_x["id"] for _x in _t] == [4, 1, 2, 3, 5], "The list of tasks itself shouldn't change."
```
```wrong
def show(tasks, everything=False):
    tasks.sort(key=lambda task: task["due"] or "")
    return [f"{t['id']}. {t['text']}" + (f" ({t['due']})" if t["due"] else "") + (" [done]" if t["done"] else "")
            for t in tasks if everything or not t["done"]]
```
:::

## The whole program

Now the terminal comes in. `argparse` reads the command line, checks it, and writes the help. With *subcommands*, each command has its own arguments, as in `git add` and `git commit`.

```project todo.py "The list and the commands"
"""A to-do list for the terminal."""
import argparse
import json
import os
import sys
from datetime import date
from pathlib import Path


def add(tasks, text, due=None):
    text = text.strip()
    if not text:
        raise ValueError("what do you want to do?")
    number = max((task["id"] for task in tasks), default=0) + 1
    task = {"id": number, "text": text, "due": due, "done": False}
    tasks.append(task)
    return task


def done(tasks, number):
    for task in tasks:
        if task["id"] == number:
            if task["done"]:
                raise LookupError(f"task {number} is done already")
            task["done"] = True
            return task
    raise LookupError(f"there's no task {number}")


def show(tasks, everything=False):
    lines = []
    for task in sorted(tasks, key=lambda task: (task["due"] is None, task["due"] or "", task["id"])):
        if task["done"] and not everything:
            continue
        line = f"{task['id']}. {task['text']}"
        if task["due"]:
            line += f" ({task['due']})"
        if task["done"]:
            line += " [done]"
        lines.append(line)
    return lines


# ----- the file ---------------------------------------------------------------

def load(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return []


def save(path, tasks):
    """First writes a new file, and then swaps them. So you never have half a list."""
    new = path.with_suffix(".new")
    new.write_text(json.dumps(tasks, indent=2, ensure_ascii=False), encoding="utf-8")
    new.replace(path)


# ----- the terminal -----------------------------------------------------------

def a_day(text):
    try:
        return date.fromisoformat(text).isoformat()
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text!r} isn't a day such as 2026-12-28") from None


def read_arguments(words):
    parser = argparse.ArgumentParser(prog="todo", description="A to-do list for the terminal.")
    parser.set_defaults(command="list", everything=False)
    commands = parser.add_subparsers(dest="command")
    new = commands.add_parser("add", help="add a task")
    new.add_argument("text")
    new.add_argument("--due", type=a_day, help="the day on which it has to be done")
    ready = commands.add_parser("done", help="tick off a task")
    ready.add_argument("number", type=int)
    everything = commands.add_parser("list", help="show the list")
    everything.add_argument("--all", action="store_true", dest="everything", help="also what's done")
    return parser.parse_args(words)


def main(words=None):
    arguments = read_arguments(words)
    path = Path(os.environ.get("TODO_FILE", "todo.json"))
    tasks = load(path)
    try:
        if arguments.command == "add":
            task = add(tasks, arguments.text, arguments.due)
            print(*show([task]))
        elif arguments.command == "done":
            print("done:", done(tasks, arguments.number)["text"])
        else:
            print("\n".join(show(tasks, arguments.everything)) or "Nothing to do. Have a cup of tea.")
            return 0
    except (ValueError, LookupError) as problem:
        print(problem, file=sys.stderr)
        return 1
    save(path, tasks)
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

```terminal project "Try everything"
$ python todo.py
Nothing to do. Have a cup of tea.
$ python todo.py add "paint the door" --due 2026-12-28
1. paint the door (2026-12-28)
$ python todo.py add "call Bo"
2. call Bo
$ python todo.py add "buy tea" --due tomorrow
usage: todo add [-h] [--due DUE] text
todo add: error: argument --due: 'tomorrow' isn't a day such as 2026-12-28
$ python todo.py done 2
done: call Bo
$ python todo.py done 7
there's no task 7
$ python todo.py list --all
1. paint the door (2026-12-28)
2. call Bo [done]
$ python todo.py --help
usage: todo [-h] {add,done,list} ...

A to-do list for the terminal.

positional arguments:
  {add,done,list}
    add            add a task
    done           tick off a task
    list           show the list

options:
  -h, --help       show this help message and exit
```

- Errors go to `stderr`, and the program ends with 1 instead of 0. So another program can see that it went wrong ([[4.12|lesson 4.12]]).
- `main` gets the words as an argument. In a test, you call `main(["add", "tea"])`, and you don't need a terminal.
- The file is `todo.json`, in the folder where you are. With the environment variable `TODO_FILE` you can choose another one.

And the tests, for pytest:

```project test_todo.py "Tests for the whole program"
import pytest

import todo


@pytest.fixture(autouse=True)
def own_file(tmp_path, monkeypatch):
    monkeypatch.setenv("TODO_FILE", str(tmp_path / "todo.json"))


def test_a_whole_day(capsys):
    assert todo.main(["add", "tea"]) == 0
    assert todo.main(["add", "door", "--due", "2026-12-28"]) == 0
    capsys.readouterr()
    todo.main([])
    assert capsys.readouterr().out == "2. door (2026-12-28)\n1. tea\n"
    assert todo.main(["done", "1"]) == 0
    capsys.readouterr()
    todo.main(["list", "--all"])
    assert "1. tea [done]" in capsys.readouterr().out


def test_wrong_number(capsys):
    assert todo.main(["done", "3"]) == 1
    assert "there's no task 3" in capsys.readouterr().err


def test_wrong_day():
    with pytest.raises(SystemExit):
        todo.main(["add", "tea", "--due", "soon"])
```

```terminal project "Run the tests"
$ python -m pytest -q
...                                                                      [100%]
3 passed in 0.04s
```

```download 12-07-to-do-command-line "Both files"
Unpack them in a folder of their own.
```

## Go further

- Add `remove`, and `edit` to change the text or the day.
- Show in red what should have been done already, and mark what's for today.
- Make a real command of it, so that you can type `todo` anywhere. For that you need a `pyproject.toml` with `[project.scripts]` ([[4.11|lesson 4.11]]).
- Put your list in a folder that's on all your computers, and set `TODO_FILE` to it.
