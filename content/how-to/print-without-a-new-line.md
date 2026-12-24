---
title: How do I print without starting a new line?
summary: Add `end=""` to `print`, or put something else between the quotes.
related: 1.2, 1.9
source: GE093 | Python documentation | Python Software Foundation | the print function | https://docs.python.org/3/library/functions.html#print
---

## Short answer

`print` normally ends with a new line. With `end` you choose something else:

```python "Two prints on one line"
print("Saving", end="")
print("... done")
```
```output
Saving... done
```

`end=""` adds nothing at all. `end=" "` adds a space, and `end=", "` adds a comma and a space.

## Print several values on one line

If you have all the values at once, one `print` is enough. `sep` sets what goes between them:

```python "One print, three values"
print("red", "green", "blue", sep=", ")
```
```output
red, green, blue
```

## Print a list on one line

A star in front of the list hands over its items one by one:

```python "Every item, with a dash in between"
colours = ["red", "green", "blue"]
print(*colours, sep=" - ")
```
```output
red - green - blue
```

## In a loop

```python "Numbers next to each other"
for number in range(1, 6):
    print(number, end=" ")
print()
print("Next line")
```
```output
1 2 3 4 5 
Next line
```

The empty `print()` after the loop ends the line. Without it, the next text would be stuck to the numbers.

## The text shows up late

When a program prints without a new line and then does something slow, the text may stay hidden until later. Python saves it up first. Add `flush=True` to show it at once: `print("Loading", end="", flush=True)`.
