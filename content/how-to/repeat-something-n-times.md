---
title: How do I repeat something a number of times?
summary: Use `for number in range(n):`, and indent what you want to repeat.
related: 2.3, 2.4, syntax/control-flow
source: GE093 | Python documentation | Python Software Foundation | the range type | https://docs.python.org/3/library/stdtypes.html#ranges
---

## Short answer

```python "Three times"
for number in range(3):
    print("Knock!")
```
```output
Knock!
Knock!
Knock!
```

`range(3)` gives 0, 1 and 2, so there are three rounds.

## If you need the number too

```python "Counting from 1"
for number in range(1, 4):
    print("Round", number)
```
```output
Round 1
Round 2
Round 3
```

The second number isn't included, so `range(1, 4)` ends at 3.

## If you don't need it

Many people use `_` as the name then. It says "I'm not going to use this".

```python "A name that says never mind"
for _ in range(2):
    print("Hello")
```
```output
Hello
Hello
```

## Without a loop

For text and lists, `*` is enough: `"ab" * 3` gives `"ababab"`.
