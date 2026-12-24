---
id: 4.7
title: JSON data
summary: Save lists and dictionaries as they are, and read the data that websites send.
before: nested data (lesson 3.8) and files (lesson 4.3)
related: 3.8, 4.3, 4.6, 7.2, 7.6, 10.4
source: GE093 | Python documentation | Python Software Foundation | tutorial, section 7.2.2, and library, json | https://docs.python.org/3/library/json.html
source: GE011 | Automate the Boring Stuff with Python | Al Sweigart | chapter 18, CSV, JSON, and XML Files | https://automatetheboringstuff.com/3e/chapter18.html
---

## What it is and when to use it

**JSON** is a way to write down data as text. It looks almost like Python: square brackets for lists, curly brackets for dictionaries. Nearly every programming language can read it. That's why websites and apps use it to send data to each other.

You'd use it to:

- save the settings or the state of your program, with lists and dictionaries inside each other
- read what an online service sends you ([[7.6|lesson 7.6]])

A table with rows and columns fits better in a CSV file. JSON is for data with more shape than that.

## The syntax

```syntax
import json

text = json.dumps(data)
data = json.loads(text)

json.dump(data, file, indent=2, ensure_ascii=False)
data = json.load(file)
---
json.dumps(data) :: From Python data to a string. The `s` stands for string.
json.loads(text) :: From a string to Python data.
json.dump(data, file :: The same, but it writes to an open file.
indent=2 :: Puts everything on its own line, so that people can read it too.
ensure_ascii=False :: Writes `é` as `é`, and not as `\u00e9`.
json.load(file) :: Reads an open file.
```

### What turns into what

| Python | JSON |
|---|---|
| `{"a": 1}` | `{"a": 1}` |
| `[1, 2]` and `(1, 2)` | `[1, 2]` |
| `"text"` | `"text"`, always with double quotes |
| `3`, `2.5` | `3`, `2.5` |
| `True`, `False` | `true`, `false` |
| `None` | `null` |

Other things don't fit: sets, dates, objects of your own. You have to turn those into something from the table first.

## Examples

### There and back

```python "From data to text, and back again"
import json

player = {"name": "Zoë", "level": 4, "items": ["map", "key"], "guild": None}

text = json.dumps(player)
print(text)
print(json.dumps(player, indent=2, ensure_ascii=False))

again = json.loads(text)
print(again == player, again["items"][0])
```
```output
{"name": "Zo\u00eb", "level": 4, "items": ["map", "key"], "guild": null}
{
  "name": "Zoë",
  "level": 4,
  "items": [
    "map",
    "key"
  ],
  "guild": null
}
True map
```

### Save and load

```python "Settings that stay"
import json

def load_settings():
    try:
        with open("settings.json", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return {"theme": "light", "volume": 5}

def save_settings(settings):
    with open("settings.json", "w", encoding="utf-8") as file:
        json.dump(settings, file, indent=2)

settings = load_settings()
settings["volume"] = 8
save_settings(settings)

print(load_settings())
```
```output
{'theme': 'light', 'volume': 8}
```

### A date doesn't fit

```python "Dates as text"
import json
from datetime import date

task = {"title": "Pay rent", "due": date(2026, 12, 31)}

saved = json.dumps({**task, "due": task["due"].isoformat()})
print(saved)

loaded = json.loads(saved)
loaded["due"] = date.fromisoformat(loaded["due"])
print(loaded["due"].year, loaded == task)
```
```output
{"title": "Pay rent", "due": "2026-12-31"}
2026 True
```

A `date` from the module `datetime` is a day ([[7.2|lesson 7.2]] has more about it). `isoformat` writes it as `2026-12-31`, and `fromisoformat` reads that again. This way of writing dates is the same all over the world.

If there are dates in many places, `json.dumps(task, default=str)` turns everything that JSON doesn't know into text. When you load it, you still have to make dates of them yourself.

### A realistic one: an answer from a weather service

```python "Take out what you need"
import json

answer = """
{
  "city": "Oslo",
  "units": "celsius",
  "days": [
    {"date": "2026-12-24", "min": -4, "max": 1, "rain": null},
    {"date": "2026-12-25", "min": -7, "max": -2, "rain": 0.4}
  ]
}
"""

data = json.loads(answer)
print(f"Weather for {data['city']}")
for day in data["days"]:
    rain = day["rain"] or 0
    note = "frost all day" if day["max"] < 0 else "above zero at some point"
    print(f"{day['date']}: {day['min']} to {day['max']}, {rain} mm, {note}")
```
```output
Weather for Oslo
2026-12-24: -4 to 1, 0 mm, above zero at some point
2026-12-25: -7 to -2, 0.4 mm, frost all day
```

`null` became `None`, and `None or 0` gives 0.

> **Try this:** add a third day to the text, and print the coldest day of all.

## Common mistakes

### Single quotes in JSON

```python wrong "It's not Python"
import json

print(json.loads("{'name': 'Ana'}"))
```
```output
Traceback (most recent call last):
  File "main.py", line 3, in <module>
    print(json.loads("{'name': 'Ana'}"))
          ~~~~~~~~~~^^^^^^^^^^^^^^^^^^^
  (lines inside Python's libraries left out)
json.decoder.JSONDecodeError: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)
```

JSON only knows double quotes. This often happens when someone saved a dictionary with `str(data)`. Save it with `json.dumps` instead:

```python fixed "Written by json"
import json

text = json.dumps({"name": "Ana"})
print(text)
print(json.loads(text)["name"])
```
```output
{"name": "Ana"}
Ana
```

### Keys that aren't text

```python wrong "The numbers became text"
import json

scores = {1: "Ana", 2: "Bo"}
loaded = json.loads(json.dumps(scores))
print(loaded)
print(loaded[1])
```
```output
{'1': 'Ana', '2': 'Bo'}
Traceback (most recent call last):
  File "main.py", line 6, in <module>
    print(loaded[1])
          ~~~~~~^^^
KeyError: 1
```

In JSON, keys are always strings. Turn them back into numbers after loading:

```python fixed "Numbers again"
import json

scores = {1: "Ana", 2: "Bo"}
loaded = {int(key): name for key, name in json.loads(json.dumps(scores)).items()}
print(loaded[1])
```
```output
Ana
```

### Something that doesn't fit

```python wrong "A set"
import json

print(json.dumps({"tags": {"new"}}))
```
```output
Traceback (most recent call last):
  File "main.py", line 3, in <module>
    print(json.dumps({"tags": {"new"}}))
          ~~~~~~~~~~^^^^^^^^^^^^^^^^^^^
  (lines inside Python's libraries left out)
TypeError: Object of type set is not JSON serializable
when serializing dict item 'tags'
```

Make a list of it: `sorted(tags)`.

### Two times JSON in one file

Adding to a JSON file with mode `"a"` gives a file with two pieces after each other, and `json.load` refuses that. Load everything, change it, and save it again.

## Exercises

::: exercise add-task "Add a task"
Write `add_task(name, title)`. The file holds a list of tasks, such as `[{"title": "Shop", "done": false}]`. Add a new task that isn't done yet, and save the file. If the file doesn't exist, start with an empty list.

```starter
import json

def add_task(name, title):
    pass

add_task("tasks.json", "Shop")
add_task("tasks.json", "Cook")
```
hint: Load the list, or take `[]` if there's a `FileNotFoundError`.
hint: Then `append` a dictionary, and write everything with mode `"w"`.
```solution
import json

def add_task(name, title):
    try:
        with open(name, encoding="utf-8") as file:
            tasks = json.load(file)
    except FileNotFoundError:
        tasks = []
    tasks.append({"title": title, "done": False})
    with open(name, "w", encoding="utf-8") as file:
        json.dump(tasks, file, indent=2)

add_task("tasks.json", "Shop")
add_task("tasks.json", "Cook")
with open("tasks.json", encoding="utf-8") as file:
    print(file.read())
```

```tests
# Two tasks end up in the file
add_task("_t.json", "Shop")
add_task("_t.json", "Cook")
with open("_t.json", encoding="utf-8") as _file:
    _tasks = json.load(_file)
assert _tasks == [{"title": "Shop", "done": False}, {"title": "Cook", "done": False}], f"The file holds {_tasks}."
# Tasks that were done stay done
with open("_u.json", "w", encoding="utf-8") as _file:
    json.dump([{"title": "Rest", "done": True}], _file)
add_task("_u.json", "Shop")
with open("_u.json", encoding="utf-8") as _file:
    assert json.load(_file)[0] == {"title": "Rest", "done": True}, "Keep the tasks that were in the file already."
```
```wrong
import json

def add_task(name, title):
    with open(name, "w", encoding="utf-8") as file:
        json.dump([{"title": title, "done": False}], file)
```
:::

::: exercise csv-to-json "From a table to JSON"
Write `to_json(rows)`. It gets rows with only text in them, as from a CSV file, and returns JSON text in which `amount` is a number and `paid` is true or false. In the rows, `paid` is `"yes"` or `"no"`.

```starter
import json

def to_json(rows):
    return json.dumps(rows)

print(to_json([{"name": "Ana", "amount": "3", "paid": "yes"}]))
```
hint: Make a new list with a new dictionary for every row.
hint: `row["paid"] == "yes"` is already `True` or `False`.
```solution
import json

def to_json(rows):
    clean = [
        {"name": row["name"], "amount": int(row["amount"]), "paid": row["paid"] == "yes"}
        for row in rows
    ]
    return json.dumps(clean)

print(to_json([{"name": "Ana", "amount": "3", "paid": "yes"}]))
```

```tests
# It's text, and valid JSON
_rows = [{"name": "Ana", "amount": "3", "paid": "yes"}, {"name": "Bo", "amount": "12", "paid": "no"}]
_text = to_json(_rows)
assert isinstance(_text, str), "Return a string, not a list."
_data = json.loads(_text)
# The amounts are numbers
assert [_r["amount"] for _r in _data] == [3, 12], f"The amounts are {[_r['amount'] for _r in _data]}."
# paid is true or false
assert [_r["paid"] for _r in _data] == [True, False], f"paid is {[_r['paid'] for _r in _data]}."
```
```wrong
import json

def to_json(rows):
    clean = [
        {"name": row["name"], "amount": int(row["amount"]), "paid": bool(row["paid"])}
        for row in rows
    ]
    return json.dumps(clean)
```
:::

::: exercise birthdays "Save the birthdays"
`people` is a list of tuples with a name and a `date`. Write `save(people)`, which returns JSON text, and `load(text)`, which gives exactly the same list back: with tuples and dates.

```starter
import json
from datetime import date

def save(people):
    return "[]"

def load(text):
    return []

people = [("Ana", date(1995, 4, 2)), ("Bo", date(2001, 12, 24))]
print(load(save(people)) == people)
```
hint: Turn each date into text with `.isoformat()`.
hint: JSON turns tuples into lists, so make tuples again in `load`.
```solution
import json
from datetime import date

def save(people):
    return json.dumps([[name, day.isoformat()] for name, day in people])

def load(text):
    return [(name, date.fromisoformat(day)) for name, day in json.loads(text)]

people = [("Ana", date(1995, 4, 2)), ("Bo", date(2001, 12, 24))]
print(load(save(people)) == people)
```

```tests
# save gives JSON text
assert isinstance(save(people), str) and len(json.loads(save(people))) == 2, "save should give JSON text with two people in it."
# load gives the same list back
assert load(save(people)) == people, f"I got {load(save(people))}."
```
```wrong
import json
from datetime import date

def save(people):
    return json.dumps(people, default=str)

def load(text):
    return json.loads(text)

people = [("Ana", date(1995, 4, 2)), ("Bo", date(2001, 12, 24))]
```
:::

## Quiz

```quiz
? What does this print?
| import json
| print(json.dumps({"ok": True, "n": None}))
- `{"ok": True, "n": None}` :: JSON has its own words for these.
+ `{"ok": true, "n": null}` :: Small letters, and `null` for `None`.
- `{'ok': true, 'n': null}` :: JSON always has double quotes.

? What's the difference between `json.load` and `json.loads`?
- `loads` loads more than one file :: The `s` is for string.
+ `load` reads an open file, `loads` reads a string :: The same goes for `dump` and `dumps`.
- There's none :: They take different things.

? What does this print?
| import json
| print(json.loads(json.dumps((1, 2))))
- `(1, 2)` :: JSON has no tuples.
+ `[1, 2]` :: A tuple is saved as a list, and comes back as a list.
- `"(1, 2)"` :: It's really a list, not text.
```
