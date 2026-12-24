---
title: Lists, tuples, dictionaries and sets
summary: Make, read, change and combine the four collections, and choose the right one.
related: 3.1, 3.2, 3.4, 3.5, 3.7, 3.8, 3.9, 7.1
source: GE093 | Python documentation | Python Software Foundation | tutorial, chapter 5, Data structures | https://docs.python.org/3/tutorial/datastructures.html
---

## Which one?

| | Looks like | Empty | Use it for |
|---|---|---|---|
| List | `[1, 2]` | `[]` | many things of one kind |
| Tuple | `(1, 2)` | `()` | one thing with parts |
| Dictionary | `{"a": 1}` | `{}` | looking things up |
| Set | `{1, 2}` | `set()` | belonging, no doubles |

| | Ordered | Can change | Doubles |
|---|---|---|---|
| List | yes | yes | yes |
| Tuple | yes | no | yes |
| Dictionary | yes | yes | not in keys |
| Set | no | yes | no |

## Lists

```values "Read"
a = [5, 8, 2, 8]
---
a[0] :: 5 :: the first
a[-1] :: 8 :: the last
a[1:3] :: [8, 2] :: a slice
a[::-1] :: [8, 2, 8, 5] :: turned around
len(a) :: 4 :: how many
8 in a :: True :: is it in there?
a.index(8) :: 1 :: the first position of 8
a.count(8) :: 2 :: how often
sum(a) :: 23 :: the total
sorted(a) :: [2, 5, 8, 8] :: a new list, in order
a + [1] :: [5, 8, 2, 8, 1] :: a new, longer list
```

| Change the list itself | |
|---|---|
| `a[0] = 9` | replace one item |
| `a.append(x)` | add one at the end |
| `a.extend(b)` or `a += b` | add all items of `b` |
| `a.insert(1, x)` | put it at position 1 |
| `a.pop()` or `a.pop(1)` | take one out, and give it back |
| `a.remove(x)` | remove the first `x` |
| `del a[1]` or `del a[1:3]` | remove by position |
| `a.sort()`, `a.reverse()`, `a.clear()` | sort, turn around, empty |

## Tuples and unpacking

```python "Take things apart"
name, age = ("Ana", 30)
first, *rest = [1, 2, 3]
*start, last = "abc"
(x, y), z = (1, 2), 3

print(name, age, first, rest, start, last, x, y, z)
print([*rest, 4], (*rest, 5))
```
```output
Ana 30 1 [2, 3] ['a', 'b'] c 1 2 3
[2, 3, 4] (2, 3, 5)
```

A tuple with one item needs a comma: `(5,)`.

## Dictionaries

```values "Read"
d = {"a": 1, "b": 2}
---
d["a"] :: 1 :: the value
d["x"] :: KeyError :: not there
d.get("x") :: None :: no error
d.get("x", 0) :: 0 :: your own answer
"a" in d :: True :: is it a key?
list(d) :: ['a', 'b'] :: the keys
list(d.values()) :: [1, 2] :: the values
list(d.items()) :: [('a', 1), ('b', 2)] :: the pairs
d | {"b": 9} :: {'a': 1, 'b': 9} :: merged; the right one wins
dict(zip("ab", [1, 2])) :: {'a': 1, 'b': 2} :: from two lists
dict(a=1, b=2) :: {'a': 1, 'b': 2} :: from names
```

| Change the dictionary itself | |
|---|---|
| `d["c"] = 3` | add a pair, or replace the value |
| `d.update(other)` or `d \|= other` | add all pairs of another one |
| `d.setdefault("c", [])` | give back the value, and store this one first if the key is new |
| `d.pop("a")` | take a value out, and give it back |
| `d.pop("x", None)` | the same, without an error if it's missing |
| `del d["a"]` | remove a pair |

## Sets

```values "Compare"
a = {1, 2, 3}
b = {3, 4}
---
a | b :: {1, 2, 3, 4} :: in one of them
a & b :: {3} :: in both
a - b :: {1, 2} :: only in the first
a ^ b :: {1, 2, 4} :: in one, but not in both
{1, 2} <= a :: True :: all of it is in `a`
a.isdisjoint({7, 8}) :: True :: nothing in common
```

`a.add(x)`, `a.discard(x)` (no error if it's missing), `a.remove(x)` (error if it's missing), `a.update(b)`.

## Comprehensions

| Makes | Form |
|---|---|
| a list | `[n * 2 for n in a if n > 1]` |
| a set | `{len(w) for w in words}` |
| a dictionary | `{w: len(w) for w in words}` |
| items one by one | `(n * 2 for n in a)`, or without brackets inside a call: `sum(n * 2 for n in a)` |
| from a list of lists | `[x for row in rows for x in row]` |

## Copy

| | |
|---|---|
| `b = a` | not a copy: two names for one list |
| `b = a.copy()` or `a[:]` | a new list with the same items in it |
| `b = copy.deepcopy(a)` | also new copies of the lists inside |
