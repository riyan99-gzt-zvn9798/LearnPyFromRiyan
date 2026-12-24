---
title: How do I round a number?
summary: Use `round(x, 2)` to calculate with the rounded number, and an f-string to show it with two decimals.
related: 1.5, 1.9, syntax/values-and-operators
source: GE093 | Python documentation | Python Software Foundation | the round function | https://docs.python.org/3/library/functions.html#round
source: GE093 | Python documentation | Python Software Foundation | Format specification mini-language | https://docs.python.org/3/library/string.html#format-specification-mini-language
source: GE093 | Python documentation | Python Software Foundation | the decimal module | https://docs.python.org/3/library/decimal.html
---

## Short answer

```python "Round it, or only show it rounded"
price = 7.5
share = price * 2 / 7

print(round(share, 2))
print(f"{share:.2f}")
print(f"{price:.2f}")
```
```output
2.14
2.14
7.50
```

- `round(share, 2)` gives you a **number** with at most two decimals. Use it when you go on calculating.
- `f"{share:.2f}"` gives you **text** with exactly two decimals. Use it to show an amount: `7.5` becomes `7.50`.

## Up, down or to a whole number

```values "Ways to round"
import math
---
round(4.7) :: 5 :: to the nearest whole number
math.floor(4.7) :: 4 :: always down
math.ceil(4.2) :: 5 :: always up
int(4.7) :: 4 :: cuts off the decimals
math.floor(-4.2) :: -5 :: down means further below zero
int(-4.2) :: -4 :: towards zero
round(1234, -2) :: 1200 :: to hundreds
```

`math.floor` and `math.ceil` need `import math` at the top of your file.

## To the nearest 5, or 0.25

Divide, round, and multiply again:

```python "Round to steps"
print(round(43 / 5) * 5)
print(round(3.35 / 0.25) * 0.25)
```
```output
45
3.25
```

## Why does round(2.5) give 2?

When a number is exactly in the middle, `round` goes to the nearest even number: `round(2.5)` is 2 and `round(3.5)` is 4. That way, a long list of rounded numbers doesn't drift upwards.

`round(2.675, 2)` gives 2.67, which has another cause. Python can't store 2.675 exactly, and the number it stores is a tiny bit smaller. Lesson [[1.5|1.5]] explains why.

For amounts where every cent has to follow the rule you learned at school, use the `decimal` module:

```python "A half always goes up"
from decimal import Decimal, ROUND_HALF_UP

amount = Decimal("2.675")
print(amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
```
```output
2.68
```

Write the number in quotes, so that `Decimal` gets exactly what you typed.
