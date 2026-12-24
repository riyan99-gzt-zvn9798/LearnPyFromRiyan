---
id: 6.11
title: How Python runs your code
summary: From text to bytecode, and how Python knows when an object can go.
before: functions, references (lesson 3.6) and classes
related: 1.1, 3.6, 7.11, 8.1
source: GE093 | Python documentation | Python Software Foundation | library, dis, gc and sys.getrefcount | https://docs.python.org/3/library/dis.html
source: GE093 | Python documentation | Python Software Foundation | tutorial, section 6.1.3, Compiled Python files | https://docs.python.org/3/tutorial/modules.html#compiled-python-files
source: GE111 | Python 3 Module of the Week | Doug Hellmann | weakref, Impermanent References to Objects | https://pymotw.com/3/weakref/index.html
---

## What it is and when to use it

You press Run, and something appears. What happens in between?

1. Python reads your text and checks the grammar. Here you get a `SyntaxError`, before anything has run.
2. It translates the text into **bytecode**: small steps, such as "get `a`", "get `b`", "add them".
3. A program, the **interpreter**, carries out those steps one by one.

Meanwhile, Python keeps track of all the objects, and throws away what nobody uses any more. You never have to do that yourself.

You can write programs for years without knowing this. It helps when you wonder why one way is faster than another, why memory keeps growing, or what the folder `__pycache__` is for.

The Python from python.org is called CPython, because it's written in C. What's in this lesson is about CPython. Other versions, such as PyPy, do it differently.

## The syntax

These are tools to look with. You don't need them in normal programs.

```syntax
import dis, gc, sys

dis.dis(function)
sys.getrefcount(thing)
sys.getsizeof(thing)
gc.collect()
---
dis.dis(function) :: Shows the bytecode of a function.
sys.getrefcount(thing) :: How many references lead to this object. It counts one extra: the argument itself.
sys.getsizeof(thing) :: Its size in bytes, without what it refers to.
gc.collect() :: Looks for groups of objects that nobody can reach any more, and cleans them up.
```

### Reference counting

Every object has a counter: how many names, lists and other objects lead to me? A new name adds one. `del`, or a new value for the name, takes one off. At zero, the object is removed at once.

There's one case where that isn't enough: two objects that refer to each other. Their counters never get to zero. For those there's the **garbage collector**. It looks for such lonely groups from time to time.

## See it happen

```picture "The counter of one list"
a = [1, 2]
b = a
box = {"x": b}
del a
b = None
box.clear()
---
def draw(line, v, stack):
    names = [n for n in ("a", "b") if isinstance(v.get(n), list)]
    if isinstance(v.get("box"), dict) and v["box"]:
        names.append('box["x"]')
    pic = Picture()
    for i, name in enumerate(names):
        w = len(name) * 9 + 14
        pic.cell(0, i * 42, w, 32, name)
        pic.line(w, i * 42 + 16, 140, 58, "now", arrow=True)
    alive = len(names) > 0
    pic.cell(142, 42, 90, 32, "[1, 2]", "good" if alive else "wait")
    pic.text(142, 94, f"counter: {len(names)}", "good" if alive else "bad")
    if not alive:
        pic.text(142, 114, "removed", "bad")
    pic.width, pic.height = 240, 122
    return pic
---
- One name leads to the list, so its counter is 1.
- Another name for the same list: 2.
- A dictionary that holds it counts too: 3.
- `del a` removes the name, not the list. There are still two others.
- `b` leads to something else now. One left.
- Nobody can reach the list any more. The counter is 0, and Python removes it.
```

## Examples

### Look at the bytecode

```python "The steps of a small function"
import dis

def area(width, height):
    return width * height + 1

for step in dis.get_instructions(area):
    print(f"{step.opname:38}{step.argrepr}".rstrip())
```
```output
RESUME
LOAD_FAST_BORROW_LOAD_FAST_BORROW     width, height
BINARY_OP                             *
LOAD_SMALL_INT
BINARY_OP                             +
RETURN_VALUE
```

Read it as: get `width` and `height`, multiply, get the 1, add, return. Each Python version has slightly other steps, so don't build a program on this.

### Counting references

```python "Up and down"
import sys

names = ["Ana", "Bo"]
print(sys.getrefcount(names) - 1)

also = names
box = [names, names]
print(sys.getrefcount(names) - 1)

del also
box.clear()
print(sys.getrefcount(names) - 1)
```
```output
1
4
1
```

The `- 1` takes away the extra reference of the call itself.

### When is it gone?

```python "Going, going, gone"
import gc
import weakref

class Room:
    def __init__(self, name):
        self.name = name
        self.neighbour = None

single = Room("single")
weakref.finalize(single, print, "single is gone")
del single
print("after the first del")

left, right = Room("left"), Room("right")
left.neighbour, right.neighbour = right, left
weakref.finalize(left, print, "left is gone")
del left, right
print("after the second del")
gc.collect()
print("after collecting")
```
```output
single is gone
after the first del
after the second del
left is gone
after collecting
```

The single room disappears at once. The two neighbours keep each other alive, until the garbage collector comes by. It does that by itself. Here we call it to see the effect. (`weakref.finalize` calls a function when an object is removed. A weak reference doesn't count.)

### A realistic one: what costs memory?

```local memory.py "The same numbers, stored three ways"
import sys
from array import array

count = 10_000
as_list = [float(n) for n in range(count)]
as_array = array("d", as_list)
as_range = range(count)

list_total = sys.getsizeof(as_list) + sum(sys.getsizeof(n) for n in as_list)
print(f"list:  {list_total / count:4.0f} bytes per number")
print(f"array: {sys.getsizeof(as_array) / count:4.0f} bytes per number")
print(f"range: {sys.getsizeof(as_range) / count:4.2f} bytes per number")
```
```output
list:    33 bytes per number
array:    8 bytes per number
range: 0.00 bytes per number
```

Run this one on your own computer. In the browser, Python uses smaller addresses, so the numbers are different there.

In a list, every number is a complete object with a type and a counter, and the list holds a reference to each. An `array` stores the bare numbers next to each other. NumPy does the same, and that's an important part of why it's fast ([[9.1|lesson 9.1]]). A `range` stores only start, stop and step.

> **Try this:** how large is `sys.getsizeof([])`, and how does it grow if you `append` items one by one?

## Common mistakes

### Thinking that `del` removes the object

```python wrong "It's still there"
songs = ["One", "Two"]
playlist = songs
del songs
print(playlist)
```
```output
['One', 'Two']
```

`del` removes a name. The object goes when nothing leads to it any more.

### Relying on the moment of cleaning up

```still wrong "The file may stay open"
def save(text):
    open("notes.txt", "w", encoding="utf-8").write(text)
```

In CPython, the file is closed as soon as nobody refers to it. In another Python, or after an error, that can be much later, and your text may not be on the disk yet. Use `with`.

### Worrying about bytecode

You may read that one spelling takes a step less than another. For nearly every program, that doesn't matter. A better method, or doing less work, makes a thousand times more difference. Measure first: [[7.11|lesson 7.11]].

### Deleting `__pycache__`

That folder holds the bytecode of modules you've imported, so that the next start is quicker. You can delete it without harm, but Python makes it again. Put it in `.gitignore`.

## Exercises

::: exercise op-names "Which steps does it take?"
Write `uses(function, word)`. It returns `True` if the bytecode of the function has a step with `word` in its name. So `uses(f, "CALL")` tells you if the function calls something.

```starter
import dis

def uses(function, word):
    return False

def loud(text):
    return text.upper()

def double(n):
    return n * 2

print(uses(loud, "CALL"), uses(double, "CALL"))
```
hint: `dis.get_instructions(function)` gives steps, and each has an `opname`.
hint: `any(word in step.opname for step in ...)`
```solution
import dis

def uses(function, word):
    return any(word in step.opname for step in dis.get_instructions(function))

def loud(text):
    return text.upper()

def double(n):
    return n * 2

print(uses(loud, "CALL"), uses(double, "CALL"))
```

```tests
# Calls and loops
assert uses(loud, "CALL") is True, "loud calls text.upper()."
assert uses(double, "CALL") is False, "double doesn't call anything."
def _loop(items):
    for item in items:
        pass
assert uses(_loop, "FOR_ITER") is True and uses(double, "FOR_ITER") is False
```
```wrong
import dis

def uses(function, word):
    return word in [step.opname for step in dis.get_instructions(function)][1]
```
:::

::: exercise still-alive "Is it still alive?"
Write `survives(make, release)`. `make` is a function that returns a new object, and `release` a function that gets a list with that object in it and may do something with it. After calling `release`, throw away your own references, and tell with a weak reference if the object is still alive.

```starter
import weakref

kept = []

class Thing:
    pass

def survives(make, release):
    return True

print(survives(Thing, lambda box: None))
print(survives(Thing, lambda box: kept.append(box[0])))
```
hint: `box = [make()]` and then `watcher = weakref.ref(box[0])`.
hint: After `release(box)`, empty the box: `box.clear()`. Then `watcher() is not None` is the answer.
```solution
import weakref

kept = []

class Thing:
    pass

def survives(make, release):
    box = [make()]
    watcher = weakref.ref(box[0])
    release(box)
    box.clear()
    return watcher() is not None

print(survives(Thing, lambda box: None))
print(survives(Thing, lambda box: kept.append(box[0])))
```

```tests
# Nobody keeps it
assert survives(Thing, lambda box: None) is False, "If nobody keeps the object, it should be gone. Do you still have a reference yourself?"
# Someone does
_shelf = []
assert survives(Thing, lambda box: _shelf.append(box[0])) is True
# Someone keeps the box, but empties it
assert survives(Thing, lambda box: box.clear()) is False
```
```wrong
import weakref

kept = []

class Thing:
    pass

def survives(make, release):
    thing = make()
    watcher = weakref.ref(thing)
    release([thing])
    return watcher() is not None
```
:::

::: exercise deep-size "The real size"
`sys.getsizeof` doesn't count what's inside. Write `total_size(thing)`, which adds the sizes of a list, tuple, set or dictionary and everything in it. An object that appears twice counts once.

```starter
import sys

def total_size(thing):
    return sys.getsizeof(thing)

print(total_size([1000, 2000]))
```
hint: Use recursion, with a set of `id`s that you've already counted: `total_size(thing, seen=None)`.
hint: For a dictionary, go through the keys **and** the values.
```solution
import sys

def total_size(thing, seen=None):
    seen = set() if seen is None else seen
    if id(thing) in seen:
        return 0
    seen.add(id(thing))
    size = sys.getsizeof(thing)
    if isinstance(thing, dict):
        parts = [*thing.keys(), *thing.values()]
    elif isinstance(thing, (list, tuple, set, frozenset)):
        parts = thing
    else:
        parts = []
    return size + sum(total_size(part, seen) for part in parts)

print(total_size([1000, 2000]))
```

```tests
import sys as _sys
_g = _sys.getsizeof
# A list with two numbers
_l = [1000, 2000]
assert total_size(_l) == _g(_l) + _g(1000) + _g(2000), f"I got {total_size(_l)}."
# Something in something in something
_d = {"k": [["deep text"]]}
assert total_size(_d) == _g(_d) + _g("k") + 2 * _g([0]) + _g("deep text"), "Lists in a list in a dictionary should all count."
# The same object twice counts once
_big = "x" * 1000
assert total_size([_big, _big]) == _g([_big, _big]) + _g(_big), "An object that's in there twice should count once."
```
```wrong
import sys

def total_size(thing):
    size = sys.getsizeof(thing)
    if isinstance(thing, dict):
        return size + sum(total_size(k) + total_size(v) for k, v in thing.items())
    if isinstance(thing, (list, tuple, set)):
        return size + sum(total_size(part) for part in thing)
    return size
```
:::

## Quiz

```quiz
? What is bytecode?
- The zeros and ones that the processor runs :: That's machine code. There's still an interpreter in between.
+ The small steps that Python turns your text into :: The interpreter carries them out.
- A kind of file format for text :: `__pycache__` holds it, but it isn't text.

? What does this print?
| a = [1]
| b = a
| del a
| b.append(2)
| print(b)
- `[1]` :: The list is still there, and got a 2.
+ `[1, 2]` :: `del a` only took away one of its two names.
- An error :: Only the name `a` is gone.

? What does the garbage collector do that reference counting can't?
- Remove objects that are used a lot :: Those have to stay.
+ Find objects that only keep each other alive :: Their counters never reach zero.
- Make memory faster :: It only frees it.
```
