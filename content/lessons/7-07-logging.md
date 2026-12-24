---
id: 7.7
title: Logging
summary: Let your program keep a diary, so that you can find out later what happened.
before: files (lesson 4.3), modules (lesson 4.8) and errors (lesson 4.1)
related: 4.1, 4.8, 7.8, 10.15
source: GE093 | Python documentation | Python Software Foundation | Logging guide | https://docs.python.org/3/howto/logging.html
source: GE011 | Automate the Boring Stuff with Python | Al Sweigart | chapter 5, Debugging (Logging) | https://automatetheboringstuff.com/3e/chapter5.html
source: GE120 | Research Software Engineering with Python | Damien Irving and others | chapter 12.4, Reporting Errors | https://third-bit.com/py-rse/errors.html#errors-logging
---

## What it is and when to use it

`print("got here")` is fine while you're trying something out. But a program that runs every night, or on a server, has nobody looking at the screen. When it goes wrong, you want to know: what was it doing, when, and with which data?

The module `logging` writes messages with a time and a **level**: how serious is it? You choose where they go, such as a file, and from which level on. You can leave the messages in your program, and make them quieter or louder with one setting.

- `print` is for the result: what the user asked for.
- `logging` is for the story of how it got there.

## The syntax

```syntax
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)
log.info("read %d lines from %s", 120, "sales.csv")
---
logging.basicConfig( :: Sets it up. Do this once, at the start of your program, and not in a module.
level=logging.INFO :: Show `INFO` and everything more serious. The rest is skipped.
format= :: What each line looks like. `asctime` is the time.
log = logging.getLogger(__name__) :: Each module gets a logger with its own name.
log.info("read %d lines from %s", 120, "sales.csv") :: The message, and the values for the `%` places. They're only filled in if the message is really shown.
```

### The five levels

| Level | For |
|---|---|
| `DEBUG` | details that you only need when looking for a mistake |
| `INFO` | the normal steps: started, 120 lines read, done |
| `WARNING` | something odd, but it goes on |
| `ERROR` | something failed |
| `CRITICAL` | the program can't go on |

Without any setup, you only see `WARNING` and higher.

### Useful extras

| Code | What it does |
|---|---|
| `basicConfig(filename="app.log")` | writes to a file, at the end |
| `log.exception("saving failed")` | in an `except`: the message plus the whole traceback |
| `logging.getLogger("urllib3").setLevel(logging.WARNING)` | makes one noisy library quieter |

## Examples

On this page, the time is left out of the format, because it would be different every time you run it. In your own programs, always keep it in.

### From quiet to loud

```python "The same program, two levels"
import logging

def convert(texts):
    numbers = []
    for text in texts:
        logging.debug("looking at %r", text)
        try:
            numbers.append(float(text))
        except ValueError:
            logging.warning("skipped %r", text)
    logging.info("%d of %d were numbers", len(numbers), len(texts))
    return numbers

for level in [logging.INFO, logging.DEBUG]:
    logging.basicConfig(level=level, format="%(levelname)s: %(message)s", force=True)
    print(convert(["3", "x"]))
```
```output
WARNING: skipped 'x'
INFO: 1 of 2 were numbers
[3.0]
DEBUG: looking at '3'
DEBUG: looking at 'x'
WARNING: skipped 'x'
INFO: 1 of 2 were numbers
[3.0]
```

`force=True` replaces the earlier setup. In a real program you set it up once, so you don't need that.

### To a file

```python "A diary on disk"
import logging

logging.basicConfig(filename="app.log", level=logging.INFO, encoding="utf-8",
                    format="%(levelname)s %(name)s: %(message)s")
log = logging.getLogger("shop")

log.info("started")
for product, price in {"tea": 2.5, "pie": 0}.items():
    if not price:
        log.warning("%s has no price", product)
log.info("done")

with open("app.log", encoding="utf-8") as file:
    print(file.read())
```
```output
INFO shop: started
WARNING shop: pie has no price
INFO shop: done
```

On the screen, nothing appears. The file keeps growing, each time you run the program. For a program that runs for months, use `logging.handlers.RotatingFileHandler`, which starts a new file when one is full.

### An error, with everything about it

```python "log.exception"
import logging

logging.basicConfig(format="%(levelname)s: %(message)s")
log = logging.getLogger("orders")

def total(order):
    return order["price"] * order["amount"]

for number, order in enumerate([{"price": 3, "amount": 2}, {"price": 3}], start=1):
    try:
        print(total(order))
    except KeyError:
        log.exception("order %d can't be calculated", number)
print("On to the next one")
```
```output
6
ERROR: order 2 can't be calculated
Traceback (most recent call last):
  File "main.py", line 11, in <module>
    print(total(order))
          ~~~~~^^^^^^^
  File "main.py", line 7, in total
    return order["price"] * order["amount"]
                            ~~~~~^^^^^^^^^^
KeyError: 'amount'
On to the next one
```

The program goes on, and the diary has the complete traceback. So the next morning you can still see what it was. Compare that with `except KeyError: pass`.

### A realistic one: important things on the screen, everything in the file

```python "Two places, two levels"
import logging

def set_up(path):
    root = logging.getLogger()
    root.setLevel(logging.DEBUG)

    to_file = logging.FileHandler(path, mode="w", encoding="utf-8")
    to_file.setFormatter(logging.Formatter("%(levelname)-7s %(name)s: %(message)s"))
    root.addHandler(to_file)

    to_screen = logging.StreamHandler()
    to_screen.setLevel(logging.WARNING)
    to_screen.setFormatter(logging.Formatter("! %(message)s"))
    root.addHandler(to_screen)

set_up("import.log")
log = logging.getLogger("import")

rows = [("Ana", "31"), ("Bo", ""), ("Cleo", "28")]
for name, age in rows:
    log.debug("row %s", (name, age))
    if not age:
        log.warning("%s has no age", name)
log.info("%d rows done", len(rows))

print("--- in the file:")
with open("import.log", encoding="utf-8") as file:
    print(file.read(), end="")
```
```output
! Bo has no age
--- in the file:
DEBUG   import: row ('Ana', '31')
DEBUG   import: row ('Bo', '')
WARNING import: Bo has no age
DEBUG   import: row ('Cleo', '28')
INFO    import: 3 rows done
```

A **logger** takes the messages, and **handlers** decide where they go. Each handler has its own level and its own format.

> **Try this:** add a third handler that only writes errors, to a file `errors.log`.

## Common mistakes

### Nothing appears

```python wrong "Where's my message?"
import logging

logging.info("started")
print("done")
```
```output
done
```

Without a setup, the level is `WARNING`, so `info` is skipped. Call `basicConfig(level=logging.INFO)` at the start.

### Setting it up too late

```python wrong "The first one wins"
import logging

logging.warning("before")
logging.basicConfig(level=logging.INFO)
logging.info("after")
```
```output
WARNING:root:before
```

The first message already caused a simple setup, and then `basicConfig` does nothing any more. Put it at the very beginning of your program.

### Secrets in the log

Log files are read by many people, and kept for a long time. Don't write passwords, keys, card numbers or medical data in them. `log.info("user %s signed in", user_id)` is enough. You don't need the password for that.

### Logging and raising, everywhere

If every function logs the error and raises it again, one problem fills five pages. Log it in the place where you *handle* it.

## Exercises

These exercises look at what your program wrote, by means of a small handler that collects the messages.

::: exercise right-level "The right level"
Rewrite `save` so that it uses `log` instead of `print`. "saving ..." is a detail, "saved" is a normal step, and "disk almost full" is something odd. Keep the texts the same.

```starter
import logging

log = logging.getLogger("backup")

def save(name, free):
    print(f"saving {name}")
    if free < 10:
        print(f"disk almost full: {free} GB")
    print(f"saved {name}")

save("photos", 5)
```
hint: `log.debug(...)`, `log.warning(...)` and `log.info(...)`.
```solution
import logging

log = logging.getLogger("backup")

def save(name, free):
    log.debug("saving %s", name)
    if free < 10:
        log.warning("disk almost full: %s GB", free)
    log.info("saved %s", name)

save("photos", 5)
```

```tests
class _Catch(logging.Handler):
    def __init__(self):
        super().__init__()
        self.seen = []
    def emit(self, record):
        self.seen.append((record.levelname, record.getMessage()))
_c = _Catch()
log.addHandler(_c)
log.setLevel(logging.DEBUG)
# With a full disk
save("photos", 5)
assert _c.seen == [("DEBUG", "saving photos"), ("WARNING", "disk almost full: 5 GB"), ("INFO", "saved photos")], f"The log has {_c.seen}."
# With enough room
_c.seen.clear()
save("music", 50)
assert _c.seen == [("DEBUG", "saving music"), ("INFO", "saved music")], f"With 50 GB free, the log has {_c.seen}."
# Nothing is printed any more
assert "saving photos" not in _output and "saved" not in _output, "Use log instead of print."
```
```wrong
import logging

log = logging.getLogger("backup")

def save(name, free):
    log.info("saving %s", name)
    if free < 10:
        log.info("disk almost full: %s GB", free)
    log.info("saved %s", name)
```
:::

::: exercise log-failures "Go on, but write it down"
Write `run_all(jobs)`. `jobs` is a dictionary with names and functions. Call each function. If one fails, write it to `log` with level ERROR, with the name and the traceback, and go on with the next. Return the list of names that succeeded.

```starter
import logging

log = logging.getLogger("jobs")

def run_all(jobs):
    for name, job in jobs.items():
        job()
    return list(jobs)

print(run_all({"mail": lambda: None}))
```
hint: `log.exception("%s failed", name)` in the `except` block adds the traceback.
hint: Here `except Exception` is right: you don't know what a job can do wrong, and you don't hide it.
```solution
import logging

log = logging.getLogger("jobs")

def run_all(jobs):
    done = []
    for name, job in jobs.items():
        try:
            job()
        except Exception:
            log.exception("%s failed", name)
        else:
            done.append(name)
    return done

print(run_all({"mail": lambda: None}))
```

```tests
class _Catch(logging.Handler):
    def __init__(self):
        super().__init__()
        self.seen = []
    def emit(self, record):
        self.seen.append(record)
_c = _Catch()
log.addHandler(_c)
_jobs = {"mail": lambda: None, "backup": lambda: 1 / 0, "clean": lambda: None}
# It goes on after a failure
try:
    _got = run_all(_jobs)
except ZeroDivisionError:
    raise AssertionError("One failing job stops everything.") from None
assert _got == ["mail", "clean"], f"I got {_got}."
# The failure is in the log
assert len(_c.seen) == 1 and _c.seen[0].levelname == "ERROR" and "backup" in _c.seen[0].getMessage(), "There should be one ERROR in the log, with the name of the job."
# With its traceback
assert _c.seen[0].exc_info, "Use log.exception, so that the traceback is in the log too."
```
```wrong
import logging

log = logging.getLogger("jobs")

def run_all(jobs):
    done = []
    for name, job in jobs.items():
        try:
            job()
            done.append(name)
        except Exception as problem:
            log.error("%s failed: %s", name, problem)
    return done
```
:::

::: exercise count-levels "What's in the log file?"
Write `summary(lines)`. Each line looks like `2026-12-24 10:15:02 ERROR disk full`. Return a dictionary with how often each level occurs. Lines that don't have a level in the third place, such as the lines of a traceback, are skipped.

```starter
LEVELS = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}

def summary(lines):
    return {}

print(summary(["2026-12-24 10:15:02 ERROR disk full", "Traceback (most recent call last):"]))
```
hint: `line.split()` gives the words. There may be fewer than three.
```solution
LEVELS = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}

def summary(lines):
    counts = {}
    for line in lines:
        words = line.split()
        if len(words) > 2 and words[2] in LEVELS:
            counts[words[2]] = counts.get(words[2], 0) + 1
    return counts

print(summary(["2026-12-24 10:15:02 ERROR disk full", "Traceback (most recent call last):"]))
```

```tests
_lines = ["2026-12-24 10:15:01 INFO started", "2026-12-24 10:15:02 ERROR disk full", "Traceback (most recent call last):",
          '  File "a.py", line 3', "", "OSError: ERROR while writing", "2026-12-24 10:15:03 INFO after the ERROR"]
# Two levels
assert summary(_lines) == {"INFO": 2, "ERROR": 1}, f"I got {summary(_lines)}."
# Nothing
assert summary([]) == {}
```
```wrong
LEVELS = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}

def summary(lines):
    counts = {}
    for line in lines:
        for level in LEVELS:
            if level in line:
                counts[level] = counts.get(level, 0) + 1
    return counts
```
:::

## Quiz

```quiz
? The level is `WARNING`. Which messages appear?
- Only warnings :: Errors are more serious, so they appear too.
+ `WARNING`, `ERROR` and `CRITICAL` :: This level, and everything above it.
- `DEBUG`, `INFO` and `WARNING` :: Those below the level are the ones that are skipped.

? What does `log.exception("failed")` do more than `log.error("failed")`?
- It stops the program :: Logging never stops anything.
+ It adds the traceback :: So use it in an `except` block.
- It writes in red :: That depends on where the log goes.

? A program that people start by hand prints a report. What do you use for the report itself?
+ `print` :: It's the result that they asked for.
- `logging.info` :: Then it may end up in a file, or nowhere.
- `logging.critical`, so that it's always shown :: That level is for disasters.
```
