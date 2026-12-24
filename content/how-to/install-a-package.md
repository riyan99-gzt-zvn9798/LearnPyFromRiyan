---
title: How do I install a package?
summary: In the terminal, make an environment with `python -m venv .venv`, switch it on, and type `python -m pip install NAME`.
related: 4.10, 4.11
source: GE093 | Python documentation | Python Software Foundation | tutorial, chapter 12, Virtual Environments and Packages | https://docs.python.org/3/tutorial/venv.html
---

## Short answer

In the terminal, in the folder of your project:

| When | On Windows |
|---|---|
| once per project | `python -m venv .venv` |
| in every new terminal | `.venv\Scripts\activate` |
| then | `python -m pip install rich` |

| When | On a Mac or Linux |
|---|---|
| once per project | `python3 -m venv .venv` |
| in every new terminal | `source .venv/bin/activate` |
| then | `python -m pip install rich` |

`rich` is an example. The names are on [pypi.org](https://pypi.org).

## Did it work?

```local installed.py "Ask Python"
import importlib.metadata

for name in ["pip", "surely-not-installed"]:
    try:
        importlib.metadata.version(name)
        print(name, "is installed")
    except importlib.metadata.PackageNotFoundError:
        print(name, "isn't installed")
```
```output
pip is installed
surely-not-installed isn't installed
```

## It says "No module named ..."

- Is the environment on? The line in your terminal should start with `(.venv)`.
- Is the name right? Sometimes the package has another name than the module: `pip install pillow`, but `import PIL`.
- Does your editor use another Python? In VS Code, choose the interpreter in `.venv` with **Python: Select Interpreter**.

Lesson [[4.10|4.10]] explains why each project has its own environment.
