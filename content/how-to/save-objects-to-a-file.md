---
title: How do I save my own objects to a file?
summary: Turn them into dictionaries with `asdict`, and save those as JSON.
related: 4.7, 5.5, 5.10, how-to/write-to-a-file
source: GE093 | Python documentation | Python Software Foundation | library, dataclasses.asdict | https://docs.python.org/3/library/dataclasses.html#dataclasses.asdict
---

## Short answer

```python "There and back"
import json
from dataclasses import asdict, dataclass

@dataclass
class Task:
    title: str
    done: bool = False

tasks = [Task("Shop", True), Task("Cook")]

with open("tasks.json", "w", encoding="utf-8") as file:
    json.dump([asdict(task) for task in tasks], file, indent=2)

with open("tasks.json", encoding="utf-8") as file:
    loaded = [Task(**data) for data in json.load(file)]

print(loaded == tasks)
print(loaded[0])
```
```output
True
Task(title='Shop', done=True)
```

`Task(**data)` passes the keys of the dictionary as argument names.

## If it isn't a data class

`vars(task)` gives a dictionary with the attributes. For more control, write two methods of your own, `to_dict` and `from_dict`. Lesson [[5.5|5.5]] has an example.

## Dates and objects in objects

JSON doesn't know dates. Save `day.isoformat()`, and read it back with `date.fromisoformat(text)`. `asdict` also turns the data classes *inside* your object into dictionaries, but you have to make objects of those again yourself.

## What about pickle?

The module `pickle` saves nearly every Python object without any work. But never open a pickle file that you got from someone else: opening it can run code on your computer. And it often breaks when you change your classes. JSON has neither problem.
