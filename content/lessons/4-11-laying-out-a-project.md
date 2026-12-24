---
id: 4.11
title: Laying out a project
summary: Put the files where other people, and tools, expect them.
before: packages (lesson 4.9) and virtual environments (lesson 4.10)
related: 4.9, 4.10, 4.12, 7.9, 7.14
source: GE042 | The Hitchhiker's Guide to Python | Kenneth Reitz and others | Structuring Your Project | https://docs.python-guide.org/writing/structure/
source: GE120 | Research Software Engineering with Python | Damien Irving and others | chapter 14, Creating Packages with Python | https://third-bit.com/py-rse/packaging.html
source: GE093 | Python documentation | Python Software Foundation | tutorial, chapter 12, Virtual Environments and Packages | https://docs.python.org/3/tutorial/venv.html
---

## What it is and when to use it

One small program is one file. Leave it that way. But when you add tests, a README, settings and a second module, a heap of files in one folder gets confusing. Python projects have a usual layout. If you follow it, people find their way, and tools such as pytest work without settings.

You'd use it for everything that you want to keep for more than a week, share with someone, or install as a command.

## The syntax

The usual layout:

```still "A project called tipsy"
tipsy/
    pyproject.toml      what the project is, and what it needs
    README.md           what it does and how to use it
    .gitignore          what Git should leave alone, such as .venv
    src/
        tipsy/          the package itself
            __init__.py
            __main__.py
            bill.py
    tests/
        test_bill.py
```

The name appears twice: once for the project, and once for the package in it. The package is in `src`, so that you can't import it by accident just because you're in the right folder. You have to *install* it, exactly like the people who'll use it. That way you find out if something's missing.

### pyproject.toml

This file describes the project. It's written in TOML, a simple format with `[sections]` and `name = value`.

```syntax
[project]
name = "tipsy"
version = "0.1.0"
description = "Split a restaurant bill"
requires-python = ">=3.12"
dependencies = ["humanize>=4"]

[project.scripts]
tipsy = "tipsy.__main__:main"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
---
[project] :: Everything about the project itself.
name = "tipsy" :: The name with which people install it.
requires-python = ">=3.12" :: Which Python it needs.
dependencies = ["humanize>=4"] :: The packages it needs. They're installed along with it.
[project.scripts] :: Commands you get in the terminal after installing.
tipsy = "tipsy.__main__:main" :: The command `tipsy` runs the function `main` in `tipsy/__main__.py`.
[build-system] :: Which tool makes a package of it. Copy this part. You rarely change it.
```

### Install your own project

```still "In the folder of the project, with the environment on"
python -m pip install -e .
```

The dot means "this folder", and `-e` means "editable": Python looks at your files directly, so every change works at once. You do this one time. From then on, `import tipsy` works everywhere in this environment.

## Examples

These are the files of a small but complete project:

```given pyproject.toml "pyproject.toml"
[project]
name = "tipsy"
version = "0.1.0"
description = "Split a restaurant bill"
requires-python = ">=3.12"
dependencies = []

[project.scripts]
tipsy = "tipsy.__main__:main"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```

```given src/tipsy/__init__.py "src/tipsy/__init__.py"
"""Split a restaurant bill."""
```

```given src/tipsy/bill.py "src/tipsy/bill.py"
def per_person(total, people, tip=0.1):
    """What everyone pays, tip included."""
    if people < 1:
        raise ValueError("people must be 1 or more")
    return round(total * (1 + tip) / people, 2)
```

```given src/tipsy/__main__.py "src/tipsy/__main__.py"
import sys

from tipsy.bill import per_person


def main():
    total, people = float(sys.argv[1]), int(sys.argv[2])
    print(f"Everyone pays {per_person(total, people):.2f}")


if __name__ == "__main__":
    main()
```

```given tests/test_bill.py "tests/test_bill.py"
from tipsy.bill import per_person


def test_tip_is_added():
    assert per_person(100, 4) == 27.5


def test_without_tip():
    assert per_person(90, 3, tip=0) == 30
```

### Install it and use it

```terminal web "From files to a command"
$ python -m venv .venv
$ .venv\Scripts\activate
$ python -m pip install -e .
...
Successfully installed tipsy-0.1.0
$ tipsy 84 4
Everyone pays 23.10
$ python -m tipsy 84 4
Everyone pays 23.10
```

On a Mac or Linux, step 2 is `source .venv/bin/activate`.

You've made a command. That's how tools such as `pytest` and `ruff` work too.

### Run the tests

Lesson [[7.9|7.9]] is about writing tests. Running them is easy:

```terminal web "Do they still work?"
$ python -m pip install pytest
...
$ python -m pytest -q
..                                                                       [100%]
2 passed in ...
```

pytest finds the folder `tests` and the files that start with `test_` by itself. That's what a usual layout is good for.

### Read the settings in Python

TOML can be read by Python itself. That's handy if you want settings for your own program in such a file.

```python "What's in pyproject.toml?"
import tomllib

with open("pyproject.toml", "rb") as file:
    settings = tomllib.load(file)

project = settings["project"]
print(project["name"], project["version"])
print(project["scripts"])
```
```output
tipsy 0.1.0
{'tipsy': 'tipsy.__main__:main'}
```

`tomllib` wants the bytes, so open the file with `"rb"`.

### A realistic one: start a project with a script

You can make these folders by hand, or with `uv init --package tipsy`. Or you write a small program for it, that makes exactly what you like:

```python "Make the folders"
from pathlib import Path

def new_project(name):
    root = Path(name)
    package = root / "src" / name
    package.mkdir(parents=True)
    (root / "tests").mkdir()

    files = {
        root / "README.md": f"# {name}\n",
        root / ".gitignore": ".venv/\n__pycache__/\n",
        package / "__init__.py": "",
        root / "tests" / f"test_{name}.py": f"import {name}\n",
    }
    for path, text in files.items():
        path.write_text(text, encoding="utf-8")

new_project("garden")
for path in sorted(Path("garden").rglob("*")):
    if path.is_file():
        print(path)
```
```output
garden/.gitignore
garden/README.md
garden/src/garden/__init__.py
garden/tests/test_garden.py
```

> **Try this:** let `new_project` write a `pyproject.toml` too, with the right name in it.

## Common mistakes

### Starting with too much

Ten folders for forty lines of code only get in the way. Start with one file. Make a second one when the first gets too long, and this layout when you want to share or test it. You don't have to plan everything beforehand.

### The package can't be found

```terminal "Not installed yet"
$ python -c "import tipsy"
Traceback (most recent call last):
  File "<string>", line 1, in <module>
    import tipsy
ModuleNotFoundError: No module named 'tipsy'
```

The package is in `src`, and Python doesn't look there. Install the project with `python -m pip install -e .` in your environment.

You may see advice to add the folder to `sys.path` at the top of your program. That works for one file, and breaks as soon as something moves. Installing is better.

### Secrets in the project

Passwords and keys don't belong in the code, and certainly not on GitHub. Read them from an environment variable:

```python "A key from outside"
import os

key = os.environ.get("WEATHER_KEY", "")
print("Key found" if key else "Set WEATHER_KEY first")
```
```output
Set WEATHER_KEY first
```

Many projects keep them in a file called `.env`, and put that name in `.gitignore`.

## Exercises

::: exercise check-layout "Is everything there?"
Write `missing_parts(root)`. It gets the path of a project, and returns a list of what's missing from this list, in this order: `README.md`, `pyproject.toml`, `src`, `tests`.

```starter
from pathlib import Path

def missing_parts(root):
    return []

print(missing_parts(Path(".")))
```
hint: Go through the four names, and check `(root / name).exists()`.
```solution
from pathlib import Path

def missing_parts(root):
    parts = ["README.md", "pyproject.toml", "src", "tests"]
    return [part for part in parts if not (root / part).exists()]

print(missing_parts(Path(".")))
```

```tests
# This project has no README
assert missing_parts(Path(".")) == ["README.md"], f"I got {missing_parts(Path('.'))}."
# In an empty folder, everything is missing
Path("_empty").mkdir()
assert missing_parts(Path("_empty")) == ["README.md", "pyproject.toml", "src", "tests"], f"For an empty folder I got {missing_parts(Path('_empty'))}."
```
```wrong
from pathlib import Path

def missing_parts(root):
    parts = ["README.md", "pyproject.toml", "src", "tests"]
    return [part for part in parts if not Path(part).exists()]
```
:::

::: exercise bump-version "The next version"
Versions have three numbers: major, minor and patch. You raise the **patch** for a repair, the **minor** for something new (and the patch goes back to 0), and the **major** if old programs may break (and the others go back to 0).

Write `next_version(version, change)`, where `change` is `"patch"`, `"minor"` or `"major"`.

```starter
def next_version(version, change):
    return version

print(next_version("1.4.2", "minor"))
```
hint: `major, minor, patch = [int(part) for part in version.split(".")]`
hint: Three cases, and each gives a different f-string.
```solution
def next_version(version, change):
    major, minor, patch = [int(part) for part in version.split(".")]
    if change == "major":
        return f"{major + 1}.0.0"
    if change == "minor":
        return f"{major}.{minor + 1}.0"
    return f"{major}.{minor}.{patch + 1}"

print(next_version("1.4.2", "minor"))
```

```tests
# The three kinds of change
assert next_version("1.4.2", "patch") == "1.4.3", f"patch gives {next_version('1.4.2', 'patch')}."
assert next_version("1.4.2", "minor") == "1.5.0", f"minor gives {next_version('1.4.2', 'minor')}."
assert next_version("1.4.2", "major") == "2.0.0", f"major gives {next_version('1.4.2', 'major')}."
# After 9 comes 10
assert next_version("0.9.9", "patch") == "0.9.10"
```
```wrong
def next_version(version, change):
    major, minor, patch = [int(part) for part in version.split(".")]
    if change == "major":
        return f"{major + 1}.{minor}.{patch}"
    if change == "minor":
        return f"{major}.{minor + 1}.{patch}"
    return f"{major}.{minor}.{patch + 1}"
```
:::

::: exercise read-toml "What does it need?"
Write `needs(path)`. It reads a `pyproject.toml` file and returns a tuple with the Python version it needs, and how many packages. If something isn't in the file, use `"any"` and 0.

```starter
import tomllib

def needs(path):
    return ("any", 0)

print(needs("pyproject.toml"))
```
hint: Open the file with `"rb"`, and use `tomllib.load(file)`.
hint: `project.get("requires-python", "any")`
```solution
import tomllib

def needs(path):
    with open(path, "rb") as file:
        project = tomllib.load(file).get("project", {})
    return (project.get("requires-python", "any"), len(project.get("dependencies", [])))

print(needs("pyproject.toml"))
```

```tests
# This project
assert needs("pyproject.toml") == (">=3.12", 0), f"I got {needs('pyproject.toml')}."
# A project with two packages, and no Python version
open("_p.toml", "w", encoding="utf-8").write('[project]\nname = "x"\ndependencies = ["rich", "flask>=3"]\n')
assert needs("_p.toml") == ("any", 2), f"I got {needs('_p.toml')}."
# A file without a project part
open("_q.toml", "w", encoding="utf-8").write('[tool.other]\na = 1\n')
assert needs("_q.toml") == ("any", 0), f"I got {needs('_q.toml')}."
```
```wrong
import tomllib

def needs(path):
    with open(path, "rb") as file:
        project = tomllib.load(file)["project"]
    return (project["requires-python"], len(project["dependencies"]))
```
:::

## Quiz

```quiz
? Why is the package in the folder `src`?
- Python only looks for packages in `src` :: It doesn't look there by itself at all.
+ You can only import it after installing it :: So you test what the users will get.
- It loads faster :: It makes no difference.

? What does `python -m pip install -e .` do?
- It puts your project on PyPI :: That's publishing, with another tool.
+ It installs the project in this folder, and follows your changes :: `-e` is for editable.
- It installs everything on your computer :: The dot means this folder.

? Where does the list of packages that your project needs go?
+ In `pyproject.toml`, under `dependencies` :: Then they're installed along with your project.
- In `README.md` :: That's for people. pip doesn't read it.
- In `__init__.py` :: That's code that runs when the package is imported.
```
