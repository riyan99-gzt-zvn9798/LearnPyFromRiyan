---
title: How do I line up text in columns?
summary: Give a width in the f-string: `f"{name:10}{price:8.2f}"`.
related: 1.9, 3.8, how-to/print-without-a-new-line
source: GE093 | Python documentation | Python Software Foundation | library, format specification | https://docs.python.org/3/library/string.html#format-specification-mini-language
---

## Short answer

```python "A price list"
rows = [("tea", 2.5), ("apple pie", 12), ("cake", 3.75)]
for name, price in rows:
    print(f"{name:12}{price:8.2f}")
```
```output
tea             2.50
apple pie      12.00
cake            3.75
```

Text goes to the left, and numbers to the right. You can say it yourself: `<` for left, `>` for right, `^` for the middle.

## Fill up with zeros or dots

```python "Other signs"
print(f"{7:03}", f"{'tea':.<10}", f"{'tea':>10}", f"{' menu ':=^20}")
print(f"{1234567:,}", f"{0.256:.1%}")
```
```output
007 tea.......        tea ======= menu =======
1,234,567 25.6%
```

`{7:03}` is often used for names of files: `photo007.jpg` comes before `photo010.jpg` when they're sorted.

## As wide as it has to be

```python "Measure first"
rows = [("name", "town"), ("Ana", "Rio de Janeiro"), ("Maximilian", "Oslo")]
widths = [max(len(value) for value in column) for column in zip(*rows)]
for row in rows:
    print("  ".join(f"{value:{width}}" for value, width in zip(row, widths)).rstrip())
```
```output
name        town
Ana         Rio de Janeiro
Maximilian  Oslo
```

`zip(*rows)` turns rows into columns. The width in the f-string may come from a variable, in braces of its own.
