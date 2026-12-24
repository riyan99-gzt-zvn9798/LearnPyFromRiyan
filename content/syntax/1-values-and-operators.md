---
title: Values and operators
summary: Numbers, text, True and False, and everything you can do with them in one line.
related: 1.4, 1.5, 1.11, syntax/strings
source: GE093 | Python documentation | Python Software Foundation | Expressions | https://docs.python.org/3/reference/expressions.html
source: GE093 | Python documentation | Python Software Foundation | Built-in types | https://docs.python.org/3/library/stdtypes.html
source: GE093 | Python documentation | Python Software Foundation | Built-in functions | https://docs.python.org/3/library/functions.html
---

## Kinds of values

```values "Types"
type(42) :: <class 'int'> :: a whole number, as large as you like
type(4.2) :: <class 'float'> :: a decimal number
type("42") :: <class 'str'> :: text
type(True) :: <class 'bool'> :: `True` or `False`
type(None) :: <class 'NoneType'> :: no value
isinstance(42, int) :: True :: asks if a value has this type
```

Ways to write a number:

```values "Writing numbers"
1_250_000 :: 1250000 :: underscores for people, ignored by Python
2.5e3 :: 2500.0 :: 2.5 times 10 to the power 3
0xff :: 255 :: hexadecimal, base 16
0b101 :: 5 :: binary, base 2
```

## Give a value a name

| You write | What it does |
|---|---|
| `x = 5` | makes the name `x`, or moves it to 5 |
| `x, y = 1, 2` | two names at once |
| `x, y = y, x` | swaps them |
| `x = y = 0` | two names for the same value |
| `x += 3` | short for `x = x + 3` |

`-=`, `*=`, `/=`, `//=`, `%=` and `**=` work in the same way as `+=`. See lesson [[1.4|1.4]].

## Arithmetic

```values "Arithmetic"
7 + 2 :: 9 :: adds
7 - 2 :: 5 :: subtracts
7 * 2 :: 14 :: multiplies
7 / 2 :: 3.5 :: divides, always gives a float
7 // 2 :: 3 :: divides and rounds down
7 % 2 :: 1 :: the remainder
7 ** 2 :: 49 :: to the power of
-7 // 2 :: -4 :: down is away from zero for negative numbers
-7 % 2 :: 1 :: the remainder has the sign of the second number
```

See lesson [[1.5|1.5]].

## Comparisons

```values "Comparisons"
x = 5
---
x == 5 :: True :: equal
x != 5 :: False :: not equal
x < 9 :: True :: less than
x <= 5 :: True :: less than or equal to
x > 9 :: False :: greater than
x >= 5 :: True :: greater than or equal to
0 < x < 9 :: True :: between two limits
x in [1, 5, 9] :: True :: appears in a list, string or other collection
x not in [1, 5, 9] :: False :: doesn't appear in it
x is None :: False :: the same object, used for `None`
x is not None :: True :: not the same object
```

See lesson [[1.11|1.11]].

## And, or, not

```values "Combining conditions"
True and False :: False :: both must be true
True or False :: True :: at least one must be true
not True :: False :: the opposite
"" or "guest" :: 'guest' :: the first value that counts as true
"tea" and "milk" :: 'milk' :: the last value, if all count as true
```

These count as false: `False`, `None`, `0`, `0.0`, `""`, and empty lists, tuples, dictionaries and sets. Everything else counts as true.

## Choose between two values

```values "The one-line if"
stock = 3
---
"in stock" if stock > 0 else "sold out" :: 'in stock' :: the first value if the condition is true, and otherwise the last
```

## Convert

```values "Conversions"
int("42") :: 42 :: text to a whole number
int(3.9) :: 3 :: cuts off the decimals
float("2.5") :: 2.5 :: text to a decimal number
str(42) :: '42' :: a number to text
bool("") :: False :: does it count as true?
```

See lesson [[1.10|1.10]].

## Functions for numbers

```values "Built-in functions"
abs(-8) :: 8 :: without the minus sign
round(3.14159, 2) :: 3.14 :: to 2 decimals
min(4, 9, 2) :: 2 :: the smallest
max(4, 9, 2) :: 9 :: the largest
sum([4, 9, 2]) :: 15 :: adds up a list
divmod(7, 2) :: (3, 1) :: quotient and remainder
pow(7, 2, 5) :: 4 :: `7 ** 2 % 5`, but faster for large numbers
```

## Which goes first?

From first to last. Operators on the same row go from left to right, except `**`, which goes from right to left.

| Operators | What they are |
|---|---|
| `( )` | brackets |
| `x[0]` `x(1)` `x.name` | index, call, attribute |
| `**` | power |
| `-x` `+x` `~x` | minus sign, plus sign, flip the bits |
| `*` `/` `//` `%` `@` | multiply and divide, `@` for matrices |
| `+` `-` | add and subtract |
| `<<` `>>` | shift bits |
| `&` | bits: and |
| `^` | bits: one or the other |
| `\|` | bits: or |
| `==` `!=` `<` `<=` `>` `>=` `in` `not in` `is` `is not` | comparisons |
| `not` | not |
| `and` | and |
| `or` | or |
| `a if b else c` | choose |
| `lambda` | a small function |
| `:=` | name a value inside an expression |

```values "Three that surprise people"
-3 ** 2 :: -9 :: the power comes before the minus sign
2 ** 3 ** 2 :: 512 :: right to left: 2 to the power 9
not 1 == 2 :: True :: means `not (1 == 2)`
```
