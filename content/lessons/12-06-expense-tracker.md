---
id: 12.6
title: Expense tracker
summary: Type what you spend, keep it in a file, and see where your money goes.
before: dictionaries (module 3), and files, CSV and exceptions (module 4)
related: 4.1, 4.2, 4.6, 7.2, 9.7, 12.2, 12.9
source: GE011 | Automate the Boring Stuff with Python, 3rd Edition | Al Sweigart | Chapter 18: CSV, JSON, and XML Files | https://automatetheboringstuff.com/3e/chapter18.html
---

## What you'll make

```still "This is how it goes"
> 2026-12-03, tea and cake, food, 7.50
saved
> 2026-12-04, train to Oslo, travel
I need four parts: day, what, category, amount
> report 2026-12
travel    ####################     59.00
food      #######                  21.30
together                           80.30
```

What you type is kept in a CSV file, so it's still there tomorrow, and you can open it in Excel as well.

Three parts, each with one job: **read** a line that someone typed, **keep** it in a file, and **show** a report. If you ever want to put it in a database, you only change the middle one.

## Step by step

### Step 1: a line that someone typed

Whatever you get from outside, you check at the door. If something is wrong, you say exactly what. After that, the rest of the program can trust it.

If you raise your own error within an `except`, Python shows both. With `raise ValueError(...) from None`, you only see yours.

::: exercise expense-parse "Check at the door"
Write `parse(line)`. From `"2026-12-03, tea and cake, food, 7.50"`, it makes `{"day": "2026-12-03", "what": "tea and cake", "category": "food", "cents": 750}`. The category always in small letters. If something is wrong, it raises a `ValueError` with one of these texts:

- `I need four parts: day, what, category, amount`
- `not a day: yesterday`
- `not an amount: free` (also for 0 and for amounts below zero)

```starter
from datetime import date

def parse(line):
    day, what, category, amount = line.split(",")
    return {"day": day, "what": what, "category": category, "cents": float(amount) * 100}

print(parse("2026-12-03, tea and cake, food, 7.50"))
```
hint: `parts = [part.strip() for part in line.split(",")]`, and then look at how many there are.
hint: `date.fromisoformat("yesterday")` gives a `ValueError`. You'll read more about `date` in [[7.2|lesson 7.2]].
hint: `round(float(amount) * 100)` is good enough here. `float` also understands `nan`, so check with `not cents > 0`, after catching a `ValueError`.
```solution
from datetime import date

def parse(line):
    parts = [part.strip() for part in line.split(",")]
    if len(parts) != 4 or not all(parts):
        raise ValueError("I need four parts: day, what, category, amount")
    day, what, category, amount = parts
    try:
        date.fromisoformat(day)
    except ValueError:
        raise ValueError(f"not a day: {day}") from None
    try:
        cents = round(float(amount) * 100)
    except (ValueError, OverflowError):
        cents = 0
    if cents <= 0:
        raise ValueError(f"not an amount: {amount}")
    return {"day": day, "what": what, "category": category.lower(), "cents": cents}

print(parse("2026-12-03, tea and cake, food, 7.50"))
```

```tests
def _error(line):
    try:
        return f"no error, but {parse(line)}"
    except ValueError as _problem:
        return str(_problem)
# A good line
assert parse("2026-12-03, tea and cake, Food, 7.50") == {"day": "2026-12-03", "what": "tea and cake", "category": "food", "cents": 750}, f"I got {parse('2026-12-03, tea and cake, Food, 7.50')}."
# Exact cents
assert parse("2026-12-03,x,y,0.29")["cents"] == 29 and isinstance(parse("2026-12-03,x,y,4.35")["cents"], int), "The amount should be a whole number of cents: 0.29 is 29."
# Not four parts
for _l in ["", "tea", "2026-12-03, tea, food", "2026-12-03, tea, food, 1, 2", "2026-12-03, , food, 3"]:
    assert _error(_l) == "I need four parts: day, what, category, amount", f"For {_l!r} I got: {_error(_l)}"
# Not a day
assert _error("yesterday, tea, food, 3") == "not a day: yesterday" and _error("2026-02-30, tea, food, 3") == "not a day: 2026-02-30", f"For 2026-02-30 I got: {_error('2026-02-30, tea, food, 3')}"
# Not an amount
for _a in ["free", "0", "-3", "nan"]:
    assert _error(f"2026-12-03, tea, food, {_a}") == f"not an amount: {_a}", f"For the amount {_a!r} I got: {_error(f'2026-12-03, tea, food, {_a}')}"
```
```wrong
from datetime import date

def parse(line):
    parts = [part.strip() for part in line.split(",")]
    if len(parts) != 4:
        raise ValueError("I need four parts: day, what, category, amount")
    day, what, category, amount = parts
    if len(day) != 10:
        raise ValueError(f"not a day: {day}")
    try:
        cents = round(float(amount) * 100)
    except ValueError:
        raise ValueError(f"not an amount: {amount}") from None
    return {"day": day, "what": what, "category": category.lower(), "cents": cents}
```
:::

### Step 2: keep it

::: exercise expense-file "In a file, and back"
Write `save(path, expenses)` and `load(path)`, with the module `csv`. The file has a heading line `day,what,category,cents`. After loading, the cents are numbers again. If the file isn't there yet, `load` returns an empty list.

```starter
import csv
from pathlib import Path

FIELDS = ["day", "what", "category", "cents"]

def save(path, expenses):
    path.write_text(str(expenses))

def load(path):
    return []

save(Path("test.csv"), [{"day": "2026-12-03", "what": "tea, and cake", "category": "food", "cents": 750}])
print(load(Path("test.csv")))
```
hint: `csv.DictWriter(file, FIELDS)` with `writeheader()` and `writerows(expenses)`. Open the file with `newline=""` and `encoding="utf-8"`.
hint: `csv.DictReader(file)` gives a dictionary for each line, with only texts. `{**row, "cents": int(row["cents"])}` changes one of them.
```solution
import csv
from pathlib import Path

FIELDS = ["day", "what", "category", "cents"]

def save(path, expenses):
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, FIELDS)
        writer.writeheader()
        writer.writerows(expenses)

def load(path):
    try:
        with open(path, newline="", encoding="utf-8") as file:
            return [{**row, "cents": int(row["cents"])} for row in csv.DictReader(file)]
    except FileNotFoundError:
        return []

save(Path("test.csv"), [{"day": "2026-12-03", "what": "tea, and cake", "category": "food", "cents": 750}])
print(load(Path("test.csv")))
```

```tests
_p = Path("_check.csv")
_e = [{"day": "2026-12-03", "what": "tea, and \"cake\"", "category": "food", "cents": 750}, {"day": "2026-12-04", "what": "café", "category": "food", "cents": 310}]
# There and back
save(_p, _e)
assert load(_p) == _e, f"I saved {_e} and got back {load(_p)}."
# The heading line
assert _p.read_text(encoding="utf-8").splitlines()[0] == "day,what,category,cents", f"The first line of the file is {_p.read_text(encoding='utf-8').splitlines()[0]!r}."
assert len(_p.read_text(encoding="utf-8").splitlines()) == 3, "The file should have a heading and two lines. Did you use newline='' when opening it?"
# No file yet
assert load(Path("nothing.csv")) == [], "If the file isn't there, load should return an empty list."
# Saving again replaces it
save(_p, _e[:1])
assert load(_p) == _e[:1]
```
```wrong
import csv
from pathlib import Path

FIELDS = ["day", "what", "category", "cents"]

def save(path, expenses):
    lines = [",".join(FIELDS)] + [",".join(str(e[f]) for f in FIELDS) for e in expenses]
    path.write_text("\n".join(lines), encoding="utf-8")

def load(path):
    if not path.exists():
        return []
    return [dict(zip(FIELDS, line.split(","))) for line in path.read_text(encoding="utf-8").splitlines()[1:]]
```
:::

### Step 3: the report

::: exercise expense-report "Where does the money go?"
Write `report(expenses, month="")`, which returns a list of lines. `month` is the beginning of the day, such as `"2026-12"` or `"2026"`. For each category there's a line, highest total first: the name in 10 places, a bar of `#` in 22 places, and the amount in 8 places with two decimals. The highest total has a bar of 20 signs, and the others in proportion (rounded). The last line has `together` as its name, and no bar. If there's nothing, return `["nothing found"]`.

```starter
def report(expenses, month=""):
    return ["nothing found"]

expenses = [
    {"day": "2026-12-03", "what": "tea", "category": "food", "cents": 750},
    {"day": "2026-12-04", "what": "train", "category": "travel", "cents": 5900},
    {"day": "2026-11-30", "what": "book", "category": "fun", "cents": 1200},
]
print("\n".join(report(expenses, "2026-12")))
```
hint: Add up in a dictionary: `totals[category] = totals.get(category, 0) + cents`.
hint: `f"{name:10}{bar:22}{cents / 100:8.2f}"` makes one line.
```solution
def report(expenses, month=""):
    totals = {}
    for expense in expenses:
        if expense["day"].startswith(month):
            totals[expense["category"]] = totals.get(expense["category"], 0) + expense["cents"]
    if not totals:
        return ["nothing found"]
    highest = max(totals.values())
    lines = []
    for name, cents in sorted(totals.items(), key=lambda pair: -pair[1]):
        bar = "#" * round(20 * cents / highest)
        lines.append(f"{name:10}{bar:22}{cents / 100:8.2f}")
    lines.append(f"{'together':10}{'':22}{sum(totals.values()) / 100:8.2f}")
    return lines

expenses = [
    {"day": "2026-12-03", "what": "tea", "category": "food", "cents": 750},
    {"day": "2026-12-04", "what": "train", "category": "travel", "cents": 5900},
    {"day": "2026-11-30", "what": "book", "category": "fun", "cents": 1200},
]
print("\n".join(report(expenses, "2026-12")))
```

```tests
def _e(day, category, cents):
    return {"day": day, "what": "x", "category": category, "cents": cents}
_all = [_e("2026-12-03", "food", 750), _e("2026-12-04", "travel", 5900), _e("2026-11-30", "fun", 1200), _e("2026-12-09", "food", 1380)]
# One month
_l = report(_all, "2026-12")
assert [_x.split()[0] for _x in _l] == ["travel", "food", "together"], f"The lines for December are {_l}."
assert _l[0] == "travel    ####################     59.00", f"The first line is {_l[0]!r}."
assert _l[1] == "food      #######                  21.30", f"The second line is {_l[1]!r}."
assert _l[2] == "together                           80.30", f"The last line is {_l[2]!r}."
# Everything, and a year
assert len(report(_all)) == 4 and report(_all) == report(_all, "2026"), "Without a month, everything counts."
# Nothing
assert report(_all, "2025") == ["nothing found"] and report([]) == ["nothing found"]
```
```wrong
def report(expenses, month=""):
    totals = {}
    for expense in expenses:
        if month in expense["day"]:
            totals[expense["category"]] = totals.get(expense["category"], 0) + expense["cents"]
    lines = []
    for name, cents in totals.items():
        bar = "#" * round(20 * cents / max(totals.values()))
        lines.append(f"{name:10}{bar:22}{cents / 100:8.2f}")
    lines.append(f"{'together':10}{'':22}{sum(totals.values()) / 100:8.2f}")
    return lines or ["nothing found"]
```
:::

## The whole program

Save it as `expenses.py`. In the code box, the file with expenses is new each time. On your own computer it stays.

```python "expenses.py"
import csv
from datetime import date
from pathlib import Path

FIELDS = ["day", "what", "category", "cents"]
HELP = """Type an expense: 2026-12-03, tea and cake, food, 7.50
or: report, report 2026-12, list, undo, stop"""


def parse(line):
    """Turns a line into an expense, or says what's wrong with it."""
    parts = [part.strip() for part in line.split(",")]
    if len(parts) != 4 or not all(parts):
        raise ValueError("I need four parts: day, what, category, amount")
    day, what, category, amount = parts
    try:
        date.fromisoformat(day)
    except ValueError:
        raise ValueError(f"not a day: {day}") from None
    try:
        cents = round(float(amount) * 100)
    except (ValueError, OverflowError):
        cents = 0
    if cents <= 0:
        raise ValueError(f"not an amount: {amount}")
    return {"day": day, "what": what, "category": category.lower(), "cents": cents}


def save(path, expenses):
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, FIELDS)
        writer.writeheader()
        writer.writerows(expenses)


def load(path):
    try:
        with open(path, newline="", encoding="utf-8") as file:
            return [{**row, "cents": int(row["cents"])} for row in csv.DictReader(file)]
    except FileNotFoundError:
        return []


def report(expenses, month=""):
    totals = {}
    for expense in expenses:
        if expense["day"].startswith(month):
            totals[expense["category"]] = totals.get(expense["category"], 0) + expense["cents"]
    if not totals:
        return ["nothing found"]
    highest = max(totals.values())
    lines = []
    for name, cents in sorted(totals.items(), key=lambda pair: -pair[1]):
        bar = "#" * round(20 * cents / highest)
        lines.append(f"{name:10}{bar:22}{cents / 100:8.2f}")
    lines.append(f"{'together':10}{'':22}{sum(totals.values()) / 100:8.2f}")
    return lines


def main(path):
    expenses = load(path)
    print(HELP)
    while True:
        line = input("> ").strip()
        if line == "stop":
            break
        command, _, rest = line.partition(" ")
        if command == "report":
            print("\n".join(report(expenses, rest)))
        elif line == "list":
            for expense in sorted(expenses, key=lambda e: e["day"]):
                print(f"{expense['day']}  {expense['cents'] / 100:7.2f}  {expense['what']} ({expense['category']})")
        elif line == "undo" and expenses:
            print("removed:", expenses.pop()["what"])
            save(path, expenses)
        elif line:
            try:
                expenses.append(parse(line))
            except ValueError as problem:
                print(problem)
            else:
                save(path, expenses)
                print("saved")


if __name__ == "__main__":
    main(Path("expenses.csv"))
```
```output
Type an expense: 2026-12-03, tea and cake, food, 7.50
or: report, report 2026-12, list, undo, stop
> 2026-12-03, tea and cake, food, 7.50
saved
> 2026-12-04, train to Oslo, travel
I need four parts: day, what, category, amount
> 2026-12-04, train to Oslo, travel, 59
saved
> 2026-12-05, soup, Food, 13.80
saved
> 2026-11-28, a book, fun, 12
saved
> 2026-12-05, soup, food, 13.80
saved
> undo
removed: soup
> list
2026-11-28    12.00  a book (fun)
2026-12-03     7.50  tea and cake (food)
2026-12-04    59.00  train to Oslo (travel)
2026-12-05    13.80  soup (food)
> report 2026-12
travel    ####################     59.00
food      #######                  21.30
together                           80.30
> stop
```
```input
2026-12-03, tea and cake, food, 7.50
2026-12-04, train to Oslo, travel
2026-12-04, train to Oslo, travel, 59
2026-12-05, soup, Food, 13.80
2026-11-28, a book, fun, 12
2026-12-05, soup, food, 13.80
undo
list
report 2026-12
stop
```

It saves after every change, and not only at the end. If the power goes off, you lose nothing.

## Go further

- Let people leave out the day. Then it's today: `date.today().isoformat()`.
- Give a limit for each category, and a warning if you go over it.
- Read the CSV file with pandas ([[9.7|lesson 9.7]]) and draw how much you spend per month.
- Many banks let you download a CSV file. Write a `load` for that one.
- Put it in a database instead, as in [[12.9|the contact book]].
