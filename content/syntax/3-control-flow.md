---
title: Control flow
summary: Decisions, loops and `match`: everything that changes which line runs next.
related: 2.1, 2.2, 2.3, 2.4, 2.5
source: GE093 | Python documentation | Python Software Foundation | Compound statements | https://docs.python.org/3/reference/compound_stmts.html
source: GE093 | Python documentation | Python Software Foundation | tutorial, chapter 4 | https://docs.python.org/3/tutorial/controlflow.html
---

## Decisions

```syntax
if n > 100:
    size = "large"
elif n > 10:
    size = "medium"
else:
    size = "small"
---
if n > 100: :: Runs its block if the condition is true.
elif n > 10: :: Looked at only if everything above was false. Any number of them, or none.
else: :: If nothing above was true. Optional.
```

```values "The short form, for one value"
n = 7
---
"odd" if n % 2 else "even" :: 'odd' :: value if true, condition, value if false
"many" if n > 10 else "some" if n > 5 else "few" :: 'some' :: it can be chained, but two is plenty
```

These count as false: `False`, `None`, `0`, `0.0`, and everything that's empty, such as `""`, `[]` and `{}`. Everything else counts as true.

## Loops

```syntax
for item in "abc":
    print(item)

while n > 0:
    n -= 1
---
for item in "abc": :: One round for every item. Works with strings, lists, dictionaries, files, `range` and more.
while n > 0: :: Goes on as long as the condition is true. It's checked before every round.
```

```values "What a for loop can go through"
list(range(4)) :: [0, 1, 2, 3] :: from 0, without the stop value
list(range(2, 6)) :: [2, 3, 4, 5] :: start and stop
list(range(0, 10, 4)) :: [0, 4, 8] :: with a step
list(range(3, 0, -1)) :: [3, 2, 1] :: counting down
list(enumerate("ab")) :: [(0, 'a'), (1, 'b')] :: position and item
list(enumerate("ab", start=1)) :: [(1, 'a'), (2, 'b')] :: counting from 1
list(zip("ab", [5, 6])) :: [('a', 5), ('b', 6)] :: two at a time
list(reversed([1, 2, 3])) :: [3, 2, 1] :: from back to front
```

`list(...)` is only there to show the items. In a loop you leave it out: `for n in range(4):`.

## Leaving a loop early

| Word | What it does |
|---|---|
| `break` | leaves the loop at once |
| `continue` | skips the rest of this round |
| `pass` | does nothing, for a block that may not be empty |
| `else` after a loop | runs if the loop ended without `break` |

```python "break and else"
for number in (4, 8, 15):
    if number % 5 == 0:
        print("Found", number)
        break
else:
    print("Nothing found")
```
```output
Found 15
```

## match

```python "One value, several patterns"
def describe(value):
    match value:
        case 0:
            return "zero"
        case "yes" | "y":
            return "agreed"
        case [first, *rest]:
            return f"a list that starts with {first}"
        case {"name": name}:
            return f"someone called {name}"
        case int() if value < 0:
            return "below zero"
        case _:
            return "something else"

for value in (0, "y", [3, 4], {"name": "Ana", "age": 30}, -5, 2.5):
    print(describe(value))
```
```output
zero
agreed
a list that starts with 3
someone called Ana
below zero
something else
```

| Pattern | Fits |
|---|---|
| `case 0:` | exactly this value |
| `case "a" \| "b":` | one of these |
| `case [x, y]:` | a list or tuple of two items, which get the names `x` and `y` |
| `case [x, *rest]:` | one item or more |
| `case {"name": n}:` | a dictionary with this key, whatever else is in it |
| `case str():` | any string |
| `case Point(x=0):` | a `Point` object with an `x` of 0 |
| `case x if x > 9:` | only if the condition is true as well |
| `case _:` | everything |

A plain name, as in `case red:`, fits everything and **catches** the value. To compare with something you've stored, use a name with a dot, such as `case Colour.RED:`.

## Name a value in the middle of a condition

```python "The := operator"
text = "a rather long line"
if (length := len(text)) > 10:
    print(f"{length} characters is too long")
```
```output
18 characters is too long
```

`:=` gives a value a name and hands the value on as well. It's useful in `while` and `if` lines that would otherwise work something out twice.
