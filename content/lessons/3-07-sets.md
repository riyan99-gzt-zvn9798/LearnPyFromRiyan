---
id: 3.7
title: Sets
summary: Collections without doubles, and quick answers to "what do these two have in common?".
before: lists and dictionaries (lessons 3.1 and 3.5)
related: 3.1, 3.5, 3.9, 8.1, how-to/remove-duplicates-from-a-list, syntax/collections
source: GE093 | Python documentation | Python Software Foundation | tutorial, section 5.4, Sets | https://docs.python.org/3/tutorial/datastructures.html#sets
source: GE109 | Python Like You Mean It | Ryan Soklaski | Data Structures (Part III): Sets & the Collections Module | https://www.pythonlikeyoumeanit.com/Module2_EssentialsOfPython/DataStructures_III_Sets_and_More.html
---

## What it is and when to use it

A **set** is a collection in which everything occurs once. Put the same thing in twice, and nothing happens the second time. A set has no positions and no order. It only knows what's in it and what isn't.

You'd use one when the question is about **belonging**, not about order:

- Which different words are in this text?
- Who's on both lists? Who's only on the first?
- Have I seen this one before?

The last question is where sets shine. `x in a_set` is quick, even with a million items, while a list has to be searched from the beginning.

## The syntax

```syntax
tags = {"new", "sale"}
nothing = set()
unique = set(["a", "b", "a"])
tags.add("blue")
tags.discard("sale")
---
{"new", "sale"} :: Curly brackets, without colons.
set() :: An empty set. `{}` would be an empty dictionary.
set(["a", "b", "a"]) :: Makes a set from a list. The doubles disappear.
tags.add("blue") :: Adds one item, or does nothing if it's already in there.
tags.discard("sale") :: Removes an item, or does nothing if it isn't in there. `remove` does the same, but stops with an error if the item is missing.
```

### Compare two sets

```values "Ana and Bo compare their books"
ana = {1, 2, 3}
bo = {3, 4}
---
ana | bo :: {1, 2, 3, 4} :: union: in one of them, or both
ana & bo :: {3} :: intersection: in both
ana - bo :: {1, 2} :: difference: Ana has it, Bo doesn't
bo - ana :: {4} :: the other way around
ana ^ bo :: {1, 2, 4} :: in one of them, but not in both
{1, 2} <= ana :: True :: is it all in there? (a subset)
3 in ana :: True :: is this one in there?
len(ana) :: 3 :: how many
ana == {3, 2, 1} :: True :: the order doesn't matter
```

### What can be in a set?

The same as the keys of a dictionary: strings, numbers and tuples. Lists and dictionaries can't, because they can change.

## See it happen

```visual "What's in both?"
a = {1, 2, 3}
b = {3, 4}
both = a & b
a.add(2)
a.add(9)
---
- A set with three numbers. There are no positions, only the items.
- A second set.
- `&` makes a new set with what's in both: only 3.
- 2 is in there already, so nothing changes.
- 9 is new, so it's added. `both` is a separate set, and doesn't change.
```

## Examples

### Throw out the doubles

```python "Different guests"
visits = ["Ana", "Bo", "Ana", "Cleo", "Bo", "Ana"]

guests = set(visits)
print(len(visits), "visits by", len(guests), "different people")
print(sorted(guests))
```
```output
6 visits by 3 different people
['Ana', 'Bo', 'Cleo']
```

`sorted` makes a list again, in alphabetical order. That's a good habit when you print a set, because the order in a set can be different every time you run the program.

### Compare

```python "Who still has to answer?"
invited = {"Ana", "Bo", "Cleo", "Dee"}
answered = {"Bo", "Dee", "Eli"}

print("Answered:", sorted(invited & answered))
print("No answer yet:", sorted(invited - answered))
print("Not invited:", sorted(answered - invited))
```
```output
Answered: ['Bo', 'Dee']
No answer yet: ['Ana', 'Cleo']
Not invited: ['Eli']
```

With lists, you'd need three loops for this.

### Have I seen this before?

```python "The first double"
codes = [17, 42, 5, 42, 17]

seen = set()
for code in codes:
    if code in seen:
        print("Double:", code)
        break
    seen.add(code)
```
```output
Double: 42
```

### A realistic one: does the recipe work?

```python "What can we cook?"
kitchen = {"eggs", "flour", "milk", "salt", "rice"}
recipes = {
    "pancakes": {"eggs", "flour", "milk"},
    "rice pudding": {"rice", "milk", "sugar"},
    "omelette": {"eggs", "salt"},
}

for dish, needed in recipes.items():
    missing = needed - kitchen
    if missing:
        print(f"{dish}: buy {', '.join(sorted(missing))}")
    else:
        print(f"{dish}: ready to cook")
```
```output
pancakes: ready to cook
rice pudding: buy sugar
omelette: ready to cook
```

An empty set counts as false, so `if missing:` means "is there anything in it?".

> **Try this:** make one shopping list for all the dishes together, without doubles.

## Common mistakes

### `{}` isn't an empty set

```python wrong "It's a dictionary"
seen = {}
seen.add("tea")
```
```output
Traceback (most recent call last):
  File "main.py", line 2, in <module>
    seen.add("tea")
    ^^^^^^^^
AttributeError: 'dict' object has no attribute 'add'
```

Dictionaries were first to have these brackets. An empty set is written `set()`:

```python fixed "An empty set"
seen = set()
seen.add("tea")
print(seen)
```
```output
{'tea'}
```

### Asking for a position

```python wrong "There is no first one"
colours = {"red", "green"}
print(colours[0])
```
```output
Traceback (most recent call last):
  File "main.py", line 2, in <module>
    print(colours[0])
          ~~~~~~~^^^
TypeError: 'set' object is not subscriptable
```

A set has no order, so there's no position 0. If you need one, make a list:

```python fixed "Sort it into a list"
colours = {"red", "green"}
print(sorted(colours)[0])
```
```output
green
```

### Making a set of one word

```python wrong "Letters instead of a word"
tags = set("sale")
print(sorted(tags))
```
```output
['a', 'e', 'l', 's']
```

`set` goes through what you give it, and a string is a row of letters. For one word, use curly brackets:

```python fixed "One word"
tags = {"sale"}
print(sorted(tags))
```
```output
['sale']
```

### Losing the order by accident

`list(set(items))` removes doubles, but it also mixes up the order. If the order matters, use the trick in [[how-to/remove-duplicates-from-a-list|How do I remove duplicates from a list?]].

## Exercises

::: exercise shared-hobbies "What do they share?"
Write `in_common(first, second)`. Both are lists of hobbies. Return a **sorted list** of the hobbies they have in common, without doubles.

```starter
def in_common(first, second):
    return first

print(in_common(["chess", "swimming", "books"], ["books", "chess", "chess"]))
```
hint: Turn both lists into sets.
hint: `&` gives what's in both, and `sorted` makes a list of it.
```solution
def in_common(first, second):
    return sorted(set(first) & set(second))

print(in_common(["chess", "swimming", "books"], ["books", "chess", "chess"]))
```

```tests
# books and chess
assert in_common(["chess", "swimming", "books"], ["books", "chess", "chess"]) == ["books", "chess"], f"I got {in_common(['chess', 'swimming', 'books'], ['books', 'chess', 'chess'])}."
# Nothing in common
assert in_common(["a"], ["b"]) == [], "If there's nothing in common, return an empty list."
```
```wrong
def in_common(first, second):
    return sorted(set(first) | set(second))
```
:::

::: exercise all-different "All different?"
Write `all_different(items)`. It returns `True` if nothing in the list occurs twice.

```starter
def all_different(items):
    return True

print(all_different([3, 1, 2]))
print(all_different([3, 1, 3]))
```
hint: What happens to the length when you make a set of the list?
```solution
def all_different(items):
    return len(set(items)) == len(items)

print(all_different([3, 1, 2]))
print(all_different([3, 1, 3]))
```

```tests
# 3, 1, 2 are different and 3, 1, 3 aren't
assert all_different([3, 1, 2]) is True and all_different([3, 1, 3]) is False, f"I got {all_different([3, 1, 2])} and {all_different([3, 1, 3])}."
# It works for words, and for nothing at all
assert all_different(["a", "b", "a"]) is False and all_different([]) is True, "In an empty list, nothing occurs twice."
```
```wrong
def all_different(items):
    for i in range(1, len(items)):
        if items[i] == items[i - 1]:
            return False
    return True
```
:::

::: exercise pangram "Every letter of the alphabet"
"The quick brown fox jumps over the lazy dog" has all 26 letters in it. Write `missing_letters(text)`, which returns a string with the letters that do **not** occur, in alphabetical order. Capitals count too.

```starter
def missing_letters(text):
    alphabet = "abcdefghijklmnopqrstuvwxyz"
    return alphabet

print(missing_letters("Hello world"))
```
hint: Make a set of the alphabet, and take away the letters of `text.lower()`.
hint: `"".join(sorted(...))` turns a set of letters into one string.
```solution
def missing_letters(text):
    alphabet = "abcdefghijklmnopqrstuvwxyz"
    return "".join(sorted(set(alphabet) - set(text.lower())))

print(missing_letters("Hello world"))
```
There are also spaces and signs in the set of the text. That doesn't matter: taking away something that isn't there has no effect.

```tests
# Hello world
assert missing_letters("Hello world") == "abcfgijkmnpqstuvxyz", f"I got `{missing_letters('Hello world')}`."
# The fox has them all
assert missing_letters("The quick brown fox jumps over the lazy dog.") == "", "This sentence has all the letters."
```
```wrong
def missing_letters(text):
    alphabet = "abcdefghijklmnopqrstuvwxyz"
    return "".join(sorted(set(alphabet) - set(text)))
```
:::

## Quiz

```quiz
? What does this print?
| print(len({1, 2, 2, 3, 3, 3}))
- `6` :: A set keeps each value once.
+ `3` :: Only 1, 2 and 3 are left.
- `1` :: There are three different values.

? What does this print?
| a = {1, 2, 3}
| b = {2, 3, 4}
| print(a - b)
+ `{1}` :: What's in `a` and not in `b`.
- `{4}` :: That's `b - a`.
- `{1, 4}` :: That's `a ^ b`.

? How do you make an empty set?
- `{}` :: That's an empty dictionary.
+ `set()` :: Curly brackets were already taken.
- `{0}` :: That's a set with the number 0 in it.

? You check a million times if a code is in a collection of a million codes. What do you use?
- A list :: Every check has to go through the list from the start.
+ A set :: It finds the answer without looking at all the others.
- A string with all the codes in it :: That's slow too, and `"12" in "4125"` is also true.
```
