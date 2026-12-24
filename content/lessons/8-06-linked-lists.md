---
id: 8.6
title: Linked lists
summary: Items that each know the next one, like a treasure hunt.
before: classes (lesson 5.1), references (lesson 3.6) and Big O (lesson 8.1)
related: 3.6, 6.1, 8.5, 8.9
source: GE028 | Data Structures and Information Retrieval in Python | Allen B. Downey | Linked List | https://allendowney.github.io/DSIRP/linked_list.html
source: GE093 | Python documentation | Python Software Foundation | library, collections.deque and functools.lru_cache | https://docs.python.org/3/library/collections.html#collections.deque
---

## What it is and when to use it

In a Python list, the items sit next to each other, like houses in a street. Number 500 is easy to find. But if you want to build a new house at number 3, everyone behind it has to move.

A **linked list** is like a treasure hunt. Each note has something on it, and says where the next note is. Putting a new note in between is easy: you change one direction. But to get to the 500th, you have to go past all the others.

You'll hardly ever write one in Python. `list` and `deque` do the job, and `deque` is a linked list inside. So why learn it?

- It's the simplest example of objects that refer to each other. Trees and graphs, in the next lessons, work in the same way.
- It's a favourite question in job interviews.
- It shows what a choice of data structure means: fast at one thing, slow at another.

| | list | linked list |
|---|---|---|
| go to position `i` | fast | slow |
| put something at the front | slow | fast |
| put something after an item that you have | slow | fast |
| memory | little | more |

## The syntax

```syntax
class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next

head = Node("a", Node("b", Node("c")))

node = head
while node is not None:
    print(node.value)
    node = node.next
---
class Node: :: One link: a value, and a reference to the next one.
next=None :: `None` means: this is the last one.
head = :: The first node. If you've got that one, you can reach them all.
while node is not None: :: Walk until you're past the last one.
node = node.next :: One step further.
```

## See it happen

### Put one in between

```picture "Only two arrows change"
---
def show(arrows, new=False, note=""):
    pic = Picture()
    spots = {"a": (0, 0), "c": (170, 0), "b": (85, 80)}
    for name, (x, y) in spots.items():
        if name == "b" and not new:
            continue
        pic.cell(x, y, 40, 32, name, "now" if name == "b" else "")
    for a, b, look in arrows:
        (x, y), (x2, y2) = spots[a], spots[b]
        if y == y2:
            pic.line(x + 40, y + 16, x2 - 2, y2 + 16, look, arrow=True)
        elif y2 > y:
            pic.line(x + 34, y + 32, x2 + 4, y2 - 2, look, arrow=True)
        else:
            pic.line(x + 36, y, x2 + 6, y2 + 34, look, arrow=True)
    pic.text(0, 138, note, "dim")
    pic.width, pic.height = 215, 142
    return pic
steps = [
    show([("a", "c", "")]),
    show([("a", "c", "")], True, 'b = Node("b")'),
    show([("a", "c", ""), ("b", "c", "now")], True, "b.next = a.next"),
    show([("a", "b", "now"), ("b", "c", "")], True, "a.next = b"),
]
---
- `a` points to `c`. We want `b` in between.
- First make the new node. Nobody points to it yet.
- Then let it point to `c`. You find `c` through `a`, so do this while `a` still knows the way.
- And now `a` points to `b`. The others, however many there are, didn't have to move.
```

## Examples

### Walk, count, find

```python "All with the same loop"
class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next

def make(values):
    head = None
    for value in reversed(values):
        head = Node(value, head)
    return head

def walk(node):
    while node is not None:
        yield node.value
        node = node.next

head = make(["tea", "cake", "pie"])
print(list(walk(head)))
print(sum(1 for _ in walk(head)), "cake" in walk(head))
```
```output
['tea', 'cake', 'pie']
3 True
```

`make` works backwards: the last one first, and each new one goes in front. With the generator `walk`, everything that works for a loop works for a linked list too.

### A complete class

```python "LinkedList"
class Node:
    def __init__(self, value, next=None):
        self.value, self.next = value, next

class LinkedList:
    def __init__(self, values=()):
        self.head = self.tail = None
        self.size = 0
        for value in values:
            self.append(value)

    def append(self, value):
        node = Node(value)
        if self.head is None:
            self.head = node
        else:
            self.tail.next = node
        self.tail = node
        self.size += 1

    def push_front(self, value):
        self.head = Node(value, self.head)
        if self.tail is None:
            self.tail = self.head
        self.size += 1

    def remove(self, value):
        before, node = None, self.head
        while node is not None and node.value != value:
            before, node = node, node.next
        if node is None:
            raise ValueError(f"{value!r} isn't in the list")
        if before is None:
            self.head = node.next
        else:
            before.next = node.next           # skip this one
        if node is self.tail:
            self.tail = before
        self.size -= 1

    def __len__(self):
        return self.size

    def __iter__(self):
        node = self.head
        while node is not None:
            yield node.value
            node = node.next

    def __repr__(self):
        return " -> ".join(str(value) for value in self) or "(empty)"

stops = LinkedList(["station", "park", "zoo"])
stops.push_front("airport")
stops.remove("park")
stops.append("beach")
print(stops, "|", len(stops), "stops")
```
```output
airport -> station -> zoo -> beach | 4 stops
```

The class remembers the last node too, so `append` doesn't have to walk. The price is that every method has to keep `head`, `tail` and `size` right, also for an empty list. That's where the mistakes are.

### Turn it around

```python "Reverse, a classic question"
class Node:
    def __init__(self, value, next=None):
        self.value, self.next = value, next

def reverse(head):
    previous = None
    node = head
    while node is not None:
        after = node.next           # remember where we're going
        node.next = previous        # turn the arrow around
        previous, node = node, after
    return previous

def values(node):
    return [] if node is None else [node.value, *values(node.next)]

print(values(reverse(Node(1, Node(2, Node(3))))))
```
```output
[3, 2, 1]
```

Three names go along the list together. If you turn the arrow around before you've stored `after`, you've lost the rest.

### A realistic one: the last ones you used

```python "A cache that forgets"
class Entry:
    def __init__(self, key=None, value=None):
        self.key, self.value = key, value
        self.before = self.after = self

class RecentCache:
    """Remembers a fixed number of things. What wasn't used for longest is forgotten."""

    def __init__(self, size):
        self.size = size
        self.entries = {}
        self.ring = Entry()                  # the newest is behind it, the oldest in front

    def _unlink(self, entry):
        entry.before.after, entry.after.before = entry.after, entry.before

    def _make_newest(self, entry):
        entry.before, entry.after = self.ring, self.ring.after
        entry.before.after = entry.after.before = entry

    def get(self, key):
        entry = self.entries.get(key)
        if entry is None:
            return None
        self._unlink(entry)
        self._make_newest(entry)
        return entry.value

    def put(self, key, value):
        if key in self.entries:
            self._unlink(self.entries[key])
        elif len(self.entries) == self.size:
            oldest = self.ring.before
            self._unlink(oldest)
            del self.entries[oldest.key]
        self.entries[key] = Entry(key, value)
        self._make_newest(self.entries[key])

cache = RecentCache(2)
cache.put("a", 1)
cache.put("b", 2)
cache.get("a")
cache.put("c", 3)
print(cache.get("a"), cache.get("b"), cache.get("c"))
```
```output
1 None 3
```

Each entry knows its neighbour on both sides: a **doubly linked list**. The dictionary finds an entry at once, and the links make it possible to move it at once. Together, every action is `O(1)`. This is how `functools.lru_cache` works ([[6.6|lesson 6.6]]).

> **Try this:** what does `cache.get("b")` give if you leave out the line `cache.get("a")`?

## Common mistakes

### Losing the rest of the list

```python wrong "Where's c?"
class Node:
    def __init__(self, value, next=None):
        self.value, self.next = value, next

a = Node("a", Node("c"))
b = Node("b")
a.next = b
b.next = a.next
print(a.next.value, a.next.next.value)
```
```output
b b
```

First `a.next` was changed, and then nobody knew where `c` was. Now `b` points to itself, and a walk never ends. First connect the new one (`b.next = a.next`), and only then change the old arrow.

### The empty list

`self.tail.next = node` gives an `AttributeError` if there's no tail yet. Test each method with an empty list, with one item, and with the first and the last item.

### Walking with the head

```still wrong "And now the beginning is gone"
while self.head is not None:
    print(self.head.value)
    self.head = self.head.next
```

After this, the list is empty. Walk with another name: `node = self.head`.

## Exercises

::: exercise count-nodes "How long is it?"
Write `length(head)`, which counts the nodes. For an empty list, `head` is `None`.

```starter
class Node:
    def __init__(self, value, next=None):
        self.value, self.next = value, next

def length(head):
    return 1

print(length(Node(1, Node(2, Node(3)))))
```
hint: Walk through it with a loop, and count the steps.
```solution
class Node:
    def __init__(self, value, next=None):
        self.value, self.next = value, next

def length(head):
    count = 0
    while head is not None:
        count += 1
        head = head.next
    return count

print(length(Node(1, Node(2, Node(3)))))
```
Here it's fine to use the name `head` for walking: it's a local name, and the list itself doesn't change.

```tests
# Three, one and none
assert length(Node(1, Node(2, Node(3)))) == 3 and length(Node(1)) == 1
assert length(None) == 0, "An empty list has length 0."
# A value of None counts too
assert length(Node(None, Node(None))) == 2, "Look at the nodes, not at their values."
```
```wrong
class Node:
    def __init__(self, value, next=None):
        self.value, self.next = value, next

def length(head):
    count = 1
    while head.next is not None:
        count += 1
        head = head.next
    return count
```
:::

::: exercise insert-after "Put one in between"
Write `insert_after(node, value)`. It puts a new node with this value right after `node`.

```starter
class Node:
    def __init__(self, value, next=None):
        self.value, self.next = value, next

def insert_after(node, value):
    node.next = Node(value)

head = Node("a", Node("c"))
insert_after(head, "b")
print(head.next.value, head.next.next)
```
hint: The new node has to point to what came after `node` before.
```solution
class Node:
    def __init__(self, value, next=None):
        self.value, self.next = value, next

def insert_after(node, value):
    node.next = Node(value, node.next)

head = Node("a", Node("c"))
insert_after(head, "b")
print(head.next.value, head.next.next.value)
```
The right side is worked out first, so the old `node.next` is still there.

```tests
def _values(node):
    seen = []
    while node is not None and len(seen) < 20:
        seen.append(node.value)
        node = node.next
    return seen
# In the middle
_h = Node("a", Node("c"))
insert_after(_h, "b")
assert _values(_h) == ["a", "b", "c"], f"The list is now {_values(_h)}."
# At the end
insert_after(_h.next.next, "d")
assert _values(_h) == ["a", "b", "c", "d"], f"After adding d, it's {_values(_h)}."
```
```wrong
class Node:
    def __init__(self, value, next=None):
        self.value, self.next = value, next

def insert_after(node, value):
    new = Node(value)
    node.next = new
    new.next = node.next
```
:::

::: exercise middle-node "The middle one, in one walk"
Write `middle(head)`, which returns the value in the middle. With an even number of nodes, take the second of the two in the middle. Walk through the list only once, and don't make a Python list of it.

```starter
class Node:
    def __init__(self, value, next=None):
        self.value, self.next = value, next

def middle(head):
    return head.value

print(middle(Node(1, Node(2, Node(3, Node(4, Node(5)))))))
```
hint: Use two walkers. One takes one step at a time, and the other two.
hint: When the fast one is at the end, the slow one is halfway.
```solution
class Node:
    def __init__(self, value, next=None):
        self.value, self.next = value, next

def middle(head):
    slow = fast = head
    while fast is not None and fast.next is not None:
        slow = slow.next
        fast = fast.next.next
    return slow.value

print(middle(Node(1, Node(2, Node(3, Node(4, Node(5)))))))
```

```tests
def _make(n):
    head = None
    for value in range(n, 0, -1):
        head = Node(value, head)
    return head
# Odd numbers
assert middle(_make(5)) == 3 and middle(_make(1)) == 1, f"For 1 to 5 I got {middle(_make(5))}."
# Even numbers
assert middle(_make(4)) == 3 and middle(_make(2)) == 2, f"For 1 to 4 I got {middle(_make(4))}, and for 1 to 2 {middle(_make(2))}."
```
```wrong
class Node:
    def __init__(self, value, next=None):
        self.value, self.next = value, next

def middle(head):
    slow = fast = head
    while fast.next is not None and fast.next.next is not None:
        slow = slow.next
        fast = fast.next.next
    return slow.value
```
:::

## Quiz

```quiz
? You have the first node of a linked list with 1000 items. How many steps to the last one?
- 1 :: Only if the list also remembers its last node.
+ 999 :: You can only go from one to the next.
- 10 :: Halving doesn't work: you can't jump to the middle.

? What's a linked list good at?
- Going to position 500 :: That's what an ordinary list is good at.
+ Putting something in at a place that you already have :: Two arrows, and nobody has to move.
- Saving memory :: Each node needs extra room for its arrow.

? What do you use in a real Python program for a line that grows and shrinks at both ends?
+ `collections.deque` :: Fast, tested, and written in C.
- A linked list of your own :: Only to learn from.
- `list.insert(0, x)` :: That moves everything each time.
```
