---
title: How do I check the type of a value?
summary: Use `isinstance(value, int)`. For several types at once, `isinstance(value, (int, float))`.
related: 1.4, 5.6, 5.9, 5.13
source: GE093 | Python documentation | Python Software Foundation | library, isinstance() | https://docs.python.org/3/library/functions.html#isinstance
---

## Short answer

```values "Yes or no"
value = 3
---
isinstance(value, int) :: True :: is it a whole number?
isinstance(value, (int, float)) :: True :: is it one of these?
isinstance("3", int) :: False :: that's a text
type(value).__name__ :: 'int' :: the name, to show to someone
isinstance(True, int) :: True :: watch out: `True` and `False` count as numbers too
```

`isinstance` is better than `type(value) == int`, because it also accepts subclasses.

## Do you need to check?

Often it's better to just use the value, and deal with the error:

```python "Try it"
def to_number(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None

print([to_number(v) for v in ["3.5", 4, None, "tea"]])
```
```output
[3.5, 4.0, None, None]
```

If you'd rather find such mistakes before the program runs, use type hints and a type checker. See lesson [[5.9|5.9]].
