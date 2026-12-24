# Syllabus

Status: **approved on 24 December 2026**. `PROGRESS.md` says which lessons are finished.

Target version: **Python 3.14**, which is what the in-browser runner (Pyodide 314) and this PC both use. Anything that needs 3.15 is marked as such.

How to read the tables:

- **Runs**: *browser* = editable and runnable on the page. *local* = expected output plus steps to run it on your own computer.
- **Visual**: the lesson has a step-by-step animation.
- Every lesson gets the full set from the brief: plain-English intro, explained syntax, 3+ runnable examples, common mistakes, 3-5 checked exercises with hints and solutions, a quiz, sources and related lessons.

## Order rules

Nothing is used before it is taught. Five places need care, because many of the books get them wrong:

1. **Reading error messages comes third**, before variables. Beginners meet errors on day one.
2. **`import` is taught in module 2**, so later examples can use `random` and `math`. Writing your own modules waits until module 4.
3. **References and copying (3.6) come before default-argument traps (3.11)**, because the trap makes no sense without them.
4. **The `@` line is explained in 5.4**, where properties first need it. Writing your own decorators waits until 6.5.
5. **Basic type hints (5.9) come before dataclasses (5.10)**, which depend on them.

## 1. Basics

Lead books: Automate the Boring Stuff (3rd ed.), Think Python (3rd ed.), OpenStax Introduction to Python Programming, The Coder's Apprentice

| # | Lesson | Covers | Runs | Visual |
|---|---|---|---|---|
| 1.1 | Setting up and running Python | using this site, installing Python, the prompt, running a file | browser + local | |
| 1.2 | Your first program | `print`, comments, order of execution | browser | |
| 1.3 | Reading error messages | syntax, runtime and logic errors; finding the line | browser | |
| 1.4 | Variables | assignment, names, reassigning, multiple assignment | browser | yes |
| 1.5 | Numbers and arithmetic | `int`, `float`, `//`, `%`, `**`, precedence, rounding, why 0.1 + 0.2 is not 0.3 | browser | |
| 1.6 | Strings | quotes, escapes, joining, repeating, length | browser | |
| 1.7 | Indexing and slicing | positions, negative indexes, steps, immutability | browser | yes |
| 1.8 | String methods | `strip`, `split`, `replace`, `find`, chaining | browser | |
| 1.9 | Formatting with f-strings | values, decimals, alignment, thousands | browser | |
| 1.10 | Input and converting types | `input`, `int()`, `float()`, `str()` | browser | |
| 1.11 | True, False and comparisons | comparisons, `and`/`or`/`not`, truthiness, `None`, `is` versus `==` | browser | |

## 2. Control flow and functions

Lead books: Automate the Boring Stuff, Think Python, Composing Programs, Programming with Python (Weise), The Recursive Book of Recursion

| # | Lesson | Covers | Runs | Visual |
|---|---|---|---|---|
| 2.1 | Making decisions with `if` | `if`, `elif`, `else`, nesting, conditional expressions | browser | |
| 2.2 | Repeating with `while` | conditions, counters, sentinels, infinite loops | browser | yes |
| 2.3 | Repeating with `for` | `range`, looping over text, running totals | browser | yes |
| 2.4 | Controlling loops | `break`, `continue`, loop `else`, nested loops | browser | |
| 2.5 | Choosing with `match` | matching plain values, `\|`, `_` | browser | |
| 2.6 | Using ready-made code | `import`, `math`, `random`, `help()` | browser | |
| 2.7 | Writing functions | `def`, parameters, arguments, calling | browser | |
| 2.8 | Return values | `return`, early return, `None`, printing versus returning | browser | |
| 2.9 | Default and keyword arguments | defaults, keywords, `/` and `*` markers | browser | |
| 2.10 | Scope and the call stack | local, global, the LEGB rule, `global` | browser | yes |
| 2.11 | Breaking a problem into functions | planning, docstrings, small testable pieces | browser | |
| 2.12 | Recursion, a first look | base case, call stack, recursion versus loops | browser | yes |

## 3. Data structures and comprehensions

Lead books: Think Python, Python Like You Mean It, Beyond the Basic Stuff, official tutorial

| # | Lesson | Covers | Runs | Visual |
|---|---|---|---|---|
| 3.1 | Lists | creating, indexing, changing, slicing, `in` | browser | yes |
| 3.2 | List methods | `append`, `insert`, `pop`, `sort`, `sorted`, `reverse` | browser | |
| 3.3 | Looping over collections | `enumerate`, `zip`, `min`/`max`/`sum`, why not to change a list while looping | browser | yes |
| 3.4 | Tuples and unpacking | tuples, swapping, star unpacking | browser | |
| 3.5 | Dictionaries | keys, `get`, looping, counting, grouping | browser | yes |
| 3.6 | References and copying | names versus objects, aliasing, shallow and deep copies | browser | yes |
| 3.7 | Sets | unique items, union, intersection, difference | browser | yes |
| 3.8 | Nested data | lists of dicts, tables, safe access | browser | |
| 3.9 | Comprehensions | list, dict and set forms, filters, when not to use one | browser | yes |
| 3.10 | Functions as values | `lambda`, `key=`, `map`, `filter`, `any`, `all` | browser | |
| 3.11 | Flexible arguments | `*args`, `**kwargs`, the mutable default trap | browser | yes |
| 3.12 | Matching the shape of data | `match` with sequences, dictionaries and guards | browser | |

## 4. Files, errors, modules, packages and environments

Lead books: Automate the Boring Stuff, Hitchhiker's Guide to Python, Research Software Engineering with Python, Python for Everybody

| # | Lesson | Covers | Runs | Visual |
|---|---|---|---|---|
| 4.1 | Handling exceptions | `try`, `except`, `else`, `finally`, catching the right type | browser | yes |
| 4.2 | Raising exceptions | `raise`, checking inputs, `assert`, re-raising | browser | |
| 4.3 | Reading and writing text files | `open`, `with`, modes, line by line | browser | |
| 4.4 | Paths and folders | `pathlib`, searching, moving, deleting safely | browser | |
| 4.5 | Text, Unicode and bytes | encodings, UTF-8, `bytes`, garbled text | browser | |
| 4.6 | CSV files | `csv` reader, writer and dictionaries | browser | |
| 4.7 | JSON data | loading, saving, dates and other awkward values | browser | |
| 4.8 | Writing your own modules | `import` forms, `__name__ == "__main__"`, the search path | browser | |
| 4.9 | Packages | folders as packages, `__init__.py`, relative imports, circular imports | browser | |
| 4.10 | Virtual environments and installing packages | `venv`, `pip`, requirements files, `uv` | local | yes |
| 4.11 | Laying out a project | `src` layout, `pyproject.toml`, installing your own package | local | |
| 4.12 | Command-line programs | `sys.argv`, `argparse`, exit codes | browser + local | |

## 5. Object-oriented Python

Lead books: Beyond the Basic Stuff, Think Python, Building Skills in Object-Oriented Design (V4), Programming with Python (Weise)

| # | Lesson | Covers | Runs | Visual |
|---|---|---|---|---|
| 5.1 | Classes and objects | `class`, `__init__`, `self`, when a class helps | browser | yes |
| 5.2 | Methods and attributes | instance versus class attributes, the shared-list trap | browser | yes |
| 5.3 | Printing and comparing objects | `__repr__`, `__str__`, `__eq__`, hashing | browser | |
| 5.4 | Properties | the `@` line, validation, read-only and computed attributes, `_private` names | browser | |
| 5.5 | Class methods and static methods | alternative constructors, when to use each | browser | |
| 5.6 | Inheritance | subclasses, overriding, `super()`, lookup order | browser | yes |
| 5.7 | Composition | "has a" versus "is a", delegation | browser | |
| 5.8 | Making objects feel built in | `__len__`, `__getitem__`, `__contains__`, `__add__`, `__lt__` | browser | |
| 5.9 | Type hints, the basics | annotating functions and variables, what they do and don't do | browser | |
| 5.10 | Data classes | `@dataclass`, defaults, `field`, frozen, ordering | browser | |
| 5.11 | Enumerations | `Enum`, `auto`, flags | browser | |
| 5.12 | Your own exceptions | exception classes, small hierarchies, chaining | browser | |
| 5.13 | Interfaces | duck typing, abstract base classes, protocols | browser | |

## 6. Advanced Python

Lead books: Composing Programs, official topic guides, Intermediate Python, Python Module of the Week, FastAPI docs (async)

| # | Lesson | Covers | Runs | Visual |
|---|---|---|---|---|
| 6.1 | Iterators | `iter`, `next`, `StopIteration`, writing an iterator class | browser | yes |
| 6.2 | Generators | `yield`, laziness, pipelines, `yield from` | browser | yes |
| 6.3 | Generator expressions and itertools | `chain`, `islice`, `groupby`, `product`, `batched` | browser | |
| 6.4 | Closures | inner functions, `nonlocal`, the loop-variable trap | browser | yes |
| 6.5 | Decorators | wrapping functions, `functools.wraps`, stacking | browser | yes |
| 6.6 | Decorators with arguments and functools | retry and timing decorators, `lru_cache`, `partial`, `reduce` | browser | |
| 6.7 | Context managers | `__enter__`, `__exit__`, `contextlib` | browser | |
| 6.8 | Type hints in depth | unions, generics, `TypedDict`, `Protocol`, running a type checker | browser + local | |
| 6.9 | Attribute lookup and descriptors | how `obj.x` works, `__getattr__`, descriptors, `__slots__` | browser | yes |
| 6.10 | Metaclasses and class creation | `type`, `__init_subclass__`, when to avoid metaclasses | browser | |
| 6.11 | How Python runs your code | bytecode, `dis`, reference counts, garbage collection | browser | yes |
| 6.12 | Concurrency: choosing a tool | waiting versus computing, the GIL, free-threaded Python | browser + local | yes |
| 6.13 | Threads and processes | pools, `concurrent.futures`, locks, race conditions | local | yes |
| 6.14 | Async programming | `async`, `await`, `gather`, task groups, timeouts | browser | yes |

## 7. Standard library, testing, debugging and clean code

Lead books: Python Module of the Week, Research Software Engineering with Python, Beyond the Basic Stuff, Clean Architectures in Python, Architecture Patterns with Python, Google Style Guide, Python Anti-Patterns

| # | Lesson | Covers | Runs | Visual |
|---|---|---|---|---|
| 7.1 | Regular expressions | patterns, groups, substitution, greedy matching | browser | yes |
| 7.2 | Dates and times | `datetime`, `timedelta`, formatting, time zones | browser | |
| 7.3 | The collections module | `Counter`, `defaultdict`, `deque`, `namedtuple` | browser | |
| 7.4 | Numbers done right | `decimal`, `fractions`, `statistics`, `random`, `secrets` | browser | |
| 7.5 | Databases with SQLite | tables, queries, parameters, SQL injection, transactions | browser | |
| 7.6 | Getting data from the web | HTTP requests, APIs, parsing HTML, being polite to sites | browser + local | |
| 7.7 | Logging | levels, handlers, logging versus printing | browser | |
| 7.8 | Debugging | a method, tracebacks, `breakpoint()`, `pdb` | browser + local | |
| 7.9 | Testing with pytest | first tests, assertions, running, `unittest` in brief | browser | |
| 7.10 | Better tests | fixtures, parametrising, fakes and mocks, test-first | browser | |
| 7.11 | Measuring and improving speed | `timeit`, profiling, what is worth fixing | browser | |
| 7.12 | Clean code | naming, PEP 8, formatters and linters, code smells, refactoring | browser + local | |
| 7.13 | Designing larger programs | layers, dependency injection, useful patterns | browser | yes |
| 7.14 | Version control with Git | commits, branches, undoing, GitHub | local | yes |

## 8. Algorithms and data structures

Lead books: Problem Solving with Algorithms and Data Structures, Data Structures and Information Retrieval in Python, The Recursive Book of Recursion, Software Design by Example

| # | Lesson | Covers | Runs | Visual |
|---|---|---|---|---|
| 8.1 | Big O | growth, counting steps, costs of list, dict and set operations | browser | yes |
| 8.2 | Searching | linear and binary search, `bisect` | browser | yes |
| 8.3 | Simple sorts | bubble, selection, insertion | browser | yes |
| 8.4 | Fast sorts | merge sort, quicksort, what `sorted` does | browser | yes |
| 8.5 | Stacks and queues | uses, `deque`, bracket matching | browser | yes |
| 8.6 | Linked lists | nodes, insertion, trade-offs | browser | yes |
| 8.7 | Hash tables | building a small dictionary, collisions | browser | yes |
| 8.8 | Recursion in depth and backtracking | permutations, mazes, sudoku | browser | yes |
| 8.9 | Trees | binary search trees, traversals | browser | yes |
| 8.10 | Heaps and priority queues | `heapq`, top-N, scheduling | browser | yes |
| 8.11 | Graphs | representation, breadth-first and depth-first search | browser | yes |
| 8.12 | Shortest paths | Dijkstra's algorithm | browser | yes |
| 8.13 | Dynamic programming | memoisation, tables, classic problems | browser | yes |

## 9. Data, charts, machine learning and language

Lead books: Python for Data Analysis (3rd ed.), Python Data Science Handbook, NumPy and pandas user guides, An Introduction to Statistical Learning, Natural Language Processing with Python, Scientific Visualization, From Python to NumPy

| # | Lesson | Covers | Runs | Visual |
|---|---|---|---|---|
| 9.1 | NumPy arrays | creating, shape, types, why arrays are fast | browser | yes |
| 9.2 | Selecting from arrays | slices, masks, fancy indexing, views versus copies | browser | yes |
| 9.3 | Array maths and broadcasting | element-wise maths, axes, broadcasting rules | browser | yes |
| 9.4 | Series and DataFrames | building, inspecting, index alignment | browser | |
| 9.5 | Loading and selecting data | reading files, `loc`, `iloc`, filtering, sorting | browser | |
| 9.6 | Cleaning data | missing values, types, text, duplicates | browser | |
| 9.7 | Grouping and summarising | `groupby`, `agg`, pivot tables | browser | yes |
| 9.8 | Joining and reshaping | `merge`, `concat`, `melt` | browser | yes |
| 9.9 | Dates in pandas | time series, resampling, rolling windows | browser | |
| 9.10 | Charts with Matplotlib | figures, axes, common chart types | browser | |
| 9.11 | Charts that explain | choosing a chart, labels, colour, misleading charts | browser | |
| 9.12 | Statistics for data work | spread, sampling, correlation, uncertainty | browser | yes |
| 9.13 | Machine learning: predicting numbers | features, training and test data, linear regression, error | browser | yes |
| 9.14 | Machine learning: predicting categories | classifiers, confusion matrix, overfitting | browser | |
| 9.15 | Machine learning: a full workflow | preparation, pipelines, cross-validation, clustering | browser | |
| 9.16 | Working with language | tokens, frequencies, TF-IDF, classifying text | browser | |

## 10. Web development

Lead books: Flask docs and Flask Mega-Tutorial; FastAPI docs and project template; Django 6.1 tutorial, MDN's Django course, Django Girls, Test-Driven Development with Python (3rd ed.)

Flask, FastAPI and Django all run in the code boxes, with their test clients. Only what needs a real server, such as `runserver` and the admin, is shown with expected output and pictures. The four Django lessons build one project, which can be downloaded at the end of each lesson.

| # | Lesson | Covers | Runs | Visual |
|---|---|---|---|---|
| 10.1 | How the web works | requests, responses, status codes, forms, cookies | browser | yes |
| 10.2 | Flask: first app | routes, URL parts, debug mode | browser | |
| 10.3 | Flask: templates and forms | Jinja, form handling, escaping | browser | |
| 10.4 | Flask: storing data | SQLite, SQLAlchemy, create/read/update/delete | browser | |
| 10.5 | Flask: users and security | password hashing, sessions, CSRF | browser + local | |
| 10.6 | Flask: structure and tests | app factory, blueprints, test client | browser | |
| 10.7 | FastAPI: first API | path and query parameters, automatic docs | browser | |
| 10.8 | FastAPI: validating data | Pydantic models, responses, errors | browser | |
| 10.9 | FastAPI: dependencies and databases | `Depends`, SQLAlchemy, layers | browser | |
| 10.10 | FastAPI: security and tests | tokens, test client | browser | |
| 10.11 | Django: first project | project, app, URLs, views | browser + local | |
| 10.12 | Django: models and admin | models, migrations, queries, admin | browser + local | |
| 10.13 | Django: templates and forms | templates, generic views, forms | browser + local | |
| 10.14 | Django: users and tests | accounts, permissions, tests | browser + local | |
| 10.15 | Putting a site online | settings, secrets, production servers, checklist | browser + local | |

## 11. Specialist guides

Shorter than lessons: what it is, setup, how it works, a few worked examples, one or two checked exercises, where to go next.

A guide on GTK (Linux desktop apps) was planned as 11.4. It wasn't written, because its programs can't be run on the Windows PC on which everything is tested. The guides behind it moved up one number.

| # | Guide | Runs | Main sources |
|---|---|---|---|
| 11.1 | Desktop apps with Tkinter | local | A Practical Introduction to Python Programming, Practice Python Projects |
| 11.2 | Games with Pygame | local | Making Games with Python & Pygame |
| 11.3 | Touch and mobile apps with Kivy | local | Kivy Programming Guide |
| 11.4 | Office files and email automation | browser + local | Automate the Boring Stuff |
| 11.5 | Working with images | browser | Automate the Boring Stuff |
| 11.6 | Network programming with sockets | local | Learning to Program; official docs |
| 11.7 | Science maths with SciPy and SymPy | browser | Scientific Python Lectures |
| 11.8 | Simulation and complex systems | browser | Modeling and Simulation in Python, Think Complexity |
| 11.9 | Sound and signals | browser | Think DSP, PySDR |
| 11.10 | Maps and geographic data | browser + local | Geocomputation with Python |
| 11.11 | Biology with Biopython | browser + local | Biopython Tutorial |
| 11.12 | GPU computing with PyOpenCL | local | PyOpenCL documentation |
| 11.13 | Other web frameworks: Pyramid and Tornado | local | Pyramid Quick Tutorial; Tornado official docs, because its only listed book has been deleted |

## 12. Projects

Each project has a goal, three steps that are checked automatically, the whole program and ideas for extending it. The larger ones can be downloaded.

Idea sources: The Big Book of Small Python Projects, Practice Python Projects, Invent Your Own Computer Games, Cracking Codes with Python, Python Programming Exercises Gently Explained, Software Design by Example, Architecture Patterns with Python

| # | Project | Size | Needs | Runs |
|---|---|---|---|---|
| 12.1 | Number guessing game | small | module 2 | browser |
| 12.2 | Tip and bill splitter | small | module 2 | browser |
| 12.3 | Hangman | small | module 3 | browser |
| 12.4 | Quiz game | small | module 3 | browser |
| 12.5 | Secret message tool (ciphers) | small | module 3 | browser |
| 12.6 | Expense tracker | medium | module 4 | browser |
| 12.7 | To-do list for the command line | medium | module 4 | steps in the browser, whole program local |
| 12.8 | Text adventure | medium | module 5 | browser |
| 12.9 | Contact book with a database | medium | module 7 | browser |
| 12.10 | Log file analyser | medium | module 7 | browser |
| 12.11 | Unbeatable tic-tac-toe | medium | module 8 | browser |
| 12.12 | Maze maker and solver | medium | module 8 | browser |
| 12.13 | Sales data report | medium | module 9 | browser |
| 12.14 | Spam filter | large | module 9 | browser |
| 12.15 | Small programming language | large | modules 5-8 | browser |
| 12.16 | Static site generator | large | modules 4-7 | browser + local |
| 12.17 | Blog with Flask | large | module 10 | steps in the browser, whole program local |
| 12.18 | Task API with FastAPI | large | module 10 | steps in the browser, whole program local |
| 12.19 | Library catalogue with Django | large | module 10 | steps in the browser, whole program local |

## Other sections

- **How-to**: about 60 short recipes ("How do I read a CSV?", "How do I remove duplicates?"), each linking to its lesson. Written alongside the module they belong to.
- **Syntax reference**: one searchable page per area (values and operators, strings, control flow, functions, collections, files and errors, classes, advanced features), checked against the official language reference.

## Left out on purpose

- Python 2 and moving code from 2 to 3 (only a short note on recognising old code)
- Hadoop, Jython and web2py: dated, and little used today
- Narrow Django add-ons (autocomplete, cloud storage, rich-text editor)

## How the site will be built

| Option | For | Against |
|---|---|---|
| **Lesson files turned into plain pages by a Python script (my pick)** | plain HTML, CSS and JavaScript as asked; the same files feed the page, the search and the automatic checks, so shown output can't drift from real output | pages must be rebuilt after an edit |
| Hand-written HTML pages | no build step | 150+ pages would drift apart; hard to check |
| A site framework such as Docusaurus or Astro | many features ready made | needs Node, which isn't on this PC, and adds upkeep |

Limits to know about:

- Python loads from the Pyodide download server the first time, so running code needs an internet connection.
- `input()` can't pause a program on a plain static host such as GitHub Pages. Code boxes will have an "Input" area where answers are typed before pressing Run.
- Progress is saved in the browser on that device. There will be export and import buttons to move it.

## How books are read from here

Before writing each lesson I read the matching chapters of its 2-4 lead books in full, note them in `sources.md`, then write in my own words and check the facts against the official documentation.
