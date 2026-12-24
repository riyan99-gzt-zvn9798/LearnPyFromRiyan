---
id: 4.10
title: Virtual environments and installing packages
summary: Use code that others wrote, and give every project its own set.
before: running a program from the terminal (lesson 1.2) and packages (lesson 4.9)
related: 1.2, 4.9, 4.11, 7.12
source: GE093 | Python documentation | Python Software Foundation | tutorial, chapter 12, Virtual Environments and Packages | https://docs.python.org/3/tutorial/venv.html
source: GE042 | The Hitchhiker's Guide to Python | Kenneth Reitz and others | Virtual Environments | https://docs.python-guide.org/dev/virtualenvs/
---

## What it is and when to use it

Python comes with a lot, but not with everything. On the website [PyPI](https://pypi.org) there are hundreds of thousands of extra packages, free to use: for charts, websites, spreadsheets, games. The program **pip** gets them for you.

There's one problem. Project A was made with version 1 of a package, and project B needs version 2. On one computer, only one of them can be installed. A **virtual environment** solves that: it's a folder with its own Python and its own packages, for one project. What you install there doesn't touch anything else.

So the rule is simple: **one project, one environment**. Make it before you install anything.

You do all this in the terminal, not in Python itself.

## The syntax

Four steps, in the folder of your project:

| Step | On Windows |
|---|---|
| 1. make it | `python -m venv .venv` |
| 2. switch it on | `.venv\Scripts\activate` |
| 3. install | `python -m pip install rich` |
| 4. switch it off | `deactivate` |

| Step | On a Mac or Linux |
|---|---|
| 1. make it | `python3 -m venv .venv` |
| 2. switch it on | `source .venv/bin/activate` |
| 3. install | `python -m pip install rich` |
| 4. switch it off | `deactivate` |

```syntax
python -m venv .venv
---
python -m venv :: Run Python's module `venv`.
.venv :: The name of the folder it makes. Everyone uses this name. It starts with a dot, so many programs hide it.
```

When it's on, your terminal shows `(.venv)` at the start of the line. You have to switch it on again in every new terminal window. Editors such as VS Code can do that for you: choose the Python in `.venv` as the interpreter.

If PowerShell refuses to run `activate` because running scripts is disabled, use the ordinary Command Prompt. Or skip step 2, and write the whole path to the right Python: `.venv\Scripts\python my_program.py`.

### More about pip

| Command | What it does |
|---|---|
| `python -m pip install rich` | the newest version |
| `python -m pip install "rich==14.0.0"` | exactly this version |
| `python -m pip install "rich>=14,<15"` | any version 14 |
| `python -m pip install --upgrade rich` | replace it by the newest one |
| `python -m pip list` | what's installed here |
| `python -m pip show rich` | more about one package |
| `python -m pip uninstall rich` | remove it |

`python -m pip` and `pip` do the same. The long form makes sure that you use the pip of *this* Python.

## See it happen

Each environment has its own drawer of packages. Python only looks in the one that's switched on.

```visual "Two projects, two versions"
shop = {"django": "4.2"}
blog = {"django": "6.0"}
active = shop
version = active["django"]
active = blog
version = active["django"]
active["rich"] = "14.0"
---
- The environment of the first project, with Django 4.2 in it.
- The second project has its own, with a newer version.
- `activate` in the shop: that one is now the active environment.
- `import django` finds version 4.2.
- `activate` in the blog. Nothing was removed or changed. Python only looks in another place.
- The same `import` now finds version 6.0.
- `pip install` puts new packages in the active environment. The shop doesn't get them.
```

This is only a picture of the idea, with dictionaries. In reality, they're folders.

## Examples

### Make one and look inside

```terminal web "A new environment"
$ python -m venv .venv
$ .venv\Scripts\activate
$ python -c "import sys; print(sys.prefix != sys.base_prefix)"
True
$ python -m pip list
Package Version
------- -------
pip     ...
```

The line in the middle asks Python: "are you in a virtual environment?" At first, there's only pip in it.

### Install a package and use it

`humanize` makes numbers and times easier to read for people.

```terminal web "Get a package"
$ python -m pip install humanize
Collecting humanize
...
Successfully installed humanize-...
$ python -c "import humanize; print(humanize.intcomma(1234567), humanize.naturalsize(3000000))"
1,234,567 3.0 MB
```

The name you install and the name you import aren't always the same. You install `beautifulsoup4` and import `bs4`. You install `pillow` and import `PIL`. The page of the package on PyPI tells you.

### Write down what you need

Someone else, or you on another computer, needs the same packages. Put them in a file called `requirements.txt`:

```given requirements.txt "One package per line"
humanize>=4,<5
```

```terminal web "Install what's in the list"
$ python -m pip install -r requirements.txt
...
$ python -m pip freeze
humanize==4...
```

`pip freeze` shows exactly which versions you have now. Save that list too, with `python -m pip freeze > requirements-lock.txt`, if the program must behave exactly the same everywhere.

Don't copy the folder `.venv` to another computer, and don't put it in Git. It's made for this computer and this place. It's easy to make again from the list.

### A realistic one: the same with uv

`uv` is a newer tool that does all of this, and much faster. It's a separate program that you [install once](https://docs.astral.sh/uv/getting-started/installation/). Then you hardly have to think about environments any more:

```still "A project with uv"
uv init weather          # make a project in a new folder
cd weather
uv add humanize          # make .venv, install, and write it down
uv run main.py           # run in the right environment
```

`uv add` writes the package in `pyproject.toml` ([[4.11|the next lesson]]), and the exact versions in `uv.lock`. Someone who gets your project only types `uv run main.py`, and everything is installed.

Which one should you use? Learn `venv` and `pip` first. They're always there, and you'll meet them in nearly every guide. For your own projects, `uv` is less work.

> **Try this:** make an environment, install `cowsay`, and find out on PyPI how to let the cow say something.

## Common mistakes

### It's installed, but Python can't find it

```python wrong "No such module"
import humanise
```
```output
Traceback (most recent call last):
  File "main.py", line 1, in <module>
    import humanise
ModuleNotFoundError: No module named 'humanise'
```

There are three usual reasons:

1. The name is wrong, as it is here: it's `humanize`, with a z.
2. The environment isn't switched on. Look for `(.venv)` in your terminal.
3. pip belonged to another Python than the one you run. `python -m pip install ...` prevents that.

This shows which Python you're really using:

```still "Which Python is this?"
import sys
print(sys.executable)
```

### Typing pip at the wrong place

```python wrong "This isn't Python"
pip install humanize
```
```output
  File "main.py", line 1
    pip install humanize
        ^^^^^^^
SyntaxError: invalid syntax
```

`pip` is a command for the terminal, not Python code. If you see `>>>`, type `exit` first.

### Installing without an environment

It works, at first. After a year you have eighty packages, and no idea which project needs what. On many Linux and Mac computers you even get `error: externally-managed-environment`. That's a protection: the system itself uses that Python. Make an environment, and it works.

### Any name will do

Everybody can put a package on PyPI, also people with bad plans. Some choose a name that looks like a famous one, and wait for typing mistakes. So check the name, and look at the page first: who made it, and are there many versions?

## Exercises

You can't install packages in the environment of this page, so these exercises are about reading and checking.

::: exercise parse-requirements "Read a requirements file"
Write `package_names(text)`. It gets the text of a `requirements.txt` file and returns the names of the packages, in the same order. Skip empty lines and comments (lines that start with `#`). The version part starts at the first `=`, `<`, `>`, `~` or `!`.

```starter
def package_names(text):
    return text.splitlines()

print(package_names("rich==14.0.0\n# for tests\npytest>=8\n\nhumanize"))
```
hint: Loop over the lines, `strip` them, and skip what you don't need.
hint: Go through the signs `"=<>~!"` and keep what's in front of each: `name.split(sign)[0]`.
```solution
def package_names(text):
    names = []
    for line in text.splitlines():
        name = line.strip()
        if not name or name.startswith("#"):
            continue
        for sign in "=<>~!":
            name = name.split(sign)[0]
        names.append(name.strip())
    return names

print(package_names("rich==14.0.0\n# for tests\npytest>=8\n\nhumanize"))
```

```tests
# Three packages
_got = package_names("rich==14.0.0\n# for tests\npytest>=8\n\nhumanize")
assert _got == ["rich", "pytest", "humanize"], f"I got {_got}."
# Spaces and other signs
_got = package_names("  flask ~= 3.0\nnumpy!=2.0\ndjango<6,>=5")
assert _got == ["flask", "numpy", "django"], f"For flask, numpy and django I got {_got}."
```
```wrong
def package_names(text):
    return [line.split("==")[0] for line in text.splitlines() if line and line[0] != "#"]
```
:::

::: exercise version-order "Which version is newer?"
As text, `"1.9.0"` comes after `"1.10.0"`. But version 1.10 is the newer one. Write `newest(versions)`, which returns the newest of a list of versions such as `"1.10.0"`.

```starter
def newest(versions):
    return max(versions)

print(newest(["1.9.0", "1.10.0", "1.2.7"]))
```
hint: Compare numbers, not text. Turn `"1.10.0"` into `(1, 10, 0)`.
hint: `max(versions, key=...)` with a function that makes that tuple.
```solution
def newest(versions):
    return max(versions, key=lambda version: tuple(int(part) for part in version.split(".")))

print(newest(["1.9.0", "1.10.0", "1.2.7"]))
```

```tests
# 1.10.0 is newer than 1.9.0
assert newest(["1.9.0", "1.10.0", "1.2.7"]) == "1.10.0", f"I got {newest(['1.9.0', '1.10.0', '1.2.7'])}."
# The first number counts most
assert newest(["2.0.0", "10.0.1", "9.9.9"]) == "10.0.1", f"I got {newest(['2.0.0', '10.0.1', '9.9.9'])}."
```
```wrong
def newest(versions):
    return max(versions, key=lambda version: int(version.split(".")[1]))
```
:::

::: exercise missing-packages "What still has to be installed?"
Write `missing(needed, installed)`. `needed` is a list of names. `installed` is a dictionary with names and versions. Return a sorted list of what isn't there yet. PyPI sees no difference between capitals and small letters, or between `-` and `_`. So `Flask_Login` is the same as `flask-login`.

```starter
def missing(needed, installed):
    return [name for name in needed if name not in installed]

print(missing(["Rich", "flask_login", "numpy"], {"rich": "14.0.0", "Flask-Login": "0.6.3"}))
```
hint: Write a small function that brings a name to one form: small letters, and `_` replaced by `-`.
hint: Use that function on both sides.
```solution
def tidy(name):
    return name.lower().replace("_", "-")

def missing(needed, installed):
    present = {tidy(name) for name in installed}
    return sorted(name for name in needed if tidy(name) not in present)

print(missing(["Rich", "flask_login", "numpy"], {"rich": "14.0.0", "Flask-Login": "0.6.3"}))
```

```tests
# Only numpy is missing
_got = missing(["Rich", "flask_login", "numpy"], {"rich": "14.0.0", "Flask-Login": "0.6.3"})
assert _got == ["numpy"], f"I got {_got}."
# The result is sorted
_got = missing(["b", "a"], {})
assert _got == ["a", "b"], f"I got {_got}."
```
```wrong
def missing(needed, installed):
    present = {name.lower() for name in installed}
    return sorted(name for name in needed if name.lower() not in present)
```
:::

## Quiz

```quiz
? What's a virtual environment for?
- It makes Python faster :: It's about keeping things apart.
+ Every project gets its own packages and versions :: So one project can't break another.
- It protects you against bad packages :: A package in an environment can still do everything on your computer.

? You get `ModuleNotFoundError`, but you're sure you installed the package. What do you check first?
+ If the environment is switched on, and the name is right :: Most of the time it's one of these.
- If the computer is fast enough :: That has nothing to do with it.
- If the file is saved as `.txt` :: Then the program wouldn't start at all.

? What do you give to someone who wants to run your project?
- The folder `.venv` :: It only works on your computer, in that place.
+ The code and `requirements.txt` :: With the list, they make their own environment.
- Only the code :: Then they have to guess which packages it needs.
```
