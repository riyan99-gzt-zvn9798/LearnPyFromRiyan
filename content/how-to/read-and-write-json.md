---
title: How do I read and write JSON?
summary: `json.loads(text)` turns text into Python, and `json.dumps(value)` does the opposite.
related: 4.7, 4.3, how-to/save-objects-to-a-file
source: GE093 | Python documentation | Python Software Foundation | library, json | https://docs.python.org/3/library/json.html
---

## Short answer

```python "To a file, and back"
import json
from pathlib import Path

settings = {"name": "Zoë", "sizes": [1, 2.5], "dark": True, "email": None}
path = Path("settings.json")

path.write_text(json.dumps(settings, indent=2, ensure_ascii=False), encoding="utf-8")
print(path.read_text(encoding="utf-8"))

print(json.loads(path.read_text(encoding="utf-8")) == settings)
```
```output
{
  "name": "Zoë",
  "sizes": [
    1,
    2.5
  ],
  "dark": true,
  "email": null
}
True
```

- `indent=2` makes it readable for people.
- `ensure_ascii=False` keeps letters such as ë. Without it you get `\u00eb`, which means the same.

## If something is wrong with the text

```python "A clear message"
import json

try:
    json.loads('{"name": "Ana",}')
except json.JSONDecodeError as problem:
    print(f"line {problem.lineno}, sign {problem.colno}: {problem.msg}")
```
```output
line 1, sign 15: Illegal trailing comma before end of object
```

JSON is stricter than Python: only double quotes, and no comma after the last one.

## Dates and other objects

JSON doesn't know dates. With `default`, you say what to do with everything that it doesn't know:

```python "default=str"
import json
from datetime import date

print(json.dumps({"day": date(2027, 1, 5)}, default=str))
```
```output
{"day": "2027-01-05"}
```

When you read it back, it's a text. `date.fromisoformat` makes a date of it again.
