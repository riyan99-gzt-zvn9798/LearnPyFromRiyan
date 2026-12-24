---
id: 8.9
title: Trees
summary: Data that branches: folders, families, and a search tree that keeps things in order.
before: recursion (lessons 2.12 and 8.8), classes, and linked lists (lesson 8.6)
related: 3.8, 6.2, 8.2, 8.8, 8.10
source: GE138 | The Recursive Book of Recursion | Al Sweigart | chapter 4, Backtracking and Tree Traversal Algorithms | https://inventwithpython.com/recursion/chapter4.html
source: GE093 | Python documentation | Python Software Foundation | Functional programming guide, Generators | https://docs.python.org/3/howto/functional.html#generators
source: GE028 | Data Structures and Information Retrieval in Python | Allen B. Downey | Implementing Mapping Types | https://allendowney.github.io/DSIRP/hashmap.html
---

## What it is and when to use it

A folder has folders in it, and those have folders in them. A web page is made of blocks in blocks. A boss has managers, and they have teams. All of these are **trees**: one thing at the top, and everything else hangs below exactly one other thing.

Programmers draw trees upside down. The top one is the **root**. What hangs below a **node** are its **children**, and a node without children is a **leaf**.

Recursion and trees belong together, because each child is the root of a smaller tree. "How many files are in this folder?" is: the files right here, plus the answer for each folder in it.

A special kind is the **binary search tree**. Each node has at most two children: everything smaller is on the left, and everything larger on the right. So at each step you can skip half of it, as in binary search, but you can also add things quickly.

## The syntax

### Any number of children

```syntax
tree = ("home", [("notes", []), ("photos", [("2026", [])])])

def count(node):
    name, children = node
    return 1 + sum(count(child) for child in children)
---
("photos", [("2026", [])]) :: A name, and a list of children. Classes or dictionaries work too.
return 1 + sum( :: This node, plus the answers for all the children. A leaf has no children, so its sum is 0. That's the base case.
```

### A binary search tree

```syntax
class Node:
    def __init__(self, value):
        self.value = value
        self.left = self.right = None

def contains(node, value):
    if node is None:
        return False
    if value == node.value:
        return True
    return contains(node.left if value < node.value else node.right, value)
---
self.left = self.right = None :: No children yet.
if node is None: :: There's nothing here. So it isn't in the tree.
node.left if value < node.value else node.right :: Smaller goes left, larger goes right. The other half doesn't have to be looked at.
```

### Three ways to walk

| Order | Visits | Good for |
|---|---|---|
| in-order | left, itself, right | a search tree in sorted order |
| pre-order | itself, then the children | printing a table of contents |
| post-order | the children, then itself | adding up sizes of folders |

## See it happen

Put 5, 3, 8, 1, 4 in a search tree, and then look for 4.

```picture "Smaller to the left, larger to the right"
class Node:
    def __init__(self, value):
        self.value, self.left, self.right = value, None, None

def add(node, value):
    if node is None:
        return Node(value)
    if value < node.value:
        node.left = add(node.left, value)
    else:
        node.right = add(node.right, value)
    return node

root = None
for number in [5, 3, 8, 1, 4]:
    root = add(root, number)

here, steps = root, []
while here.value != 4:
    steps.append(here.value)
    here = here.left if 4 < here.value else here.right
---
def shape(node):
    return None if node is None else (node.value, shape(node.left), shape(node.right))
def draw(line, v, stack):
    if len(stack) > 1 or "root" not in v:
        return None
    if line == 16 and v["root"] is not None:
        return tree(shape(v["root"]), now=[v["number"]])
    if line == 20:
        return tree(shape(v["root"]), good=[v["steps"][-1]])
    if line == 21 and v["here"].value == 4:
        return tree(shape(v["root"]), good=[*v["steps"], 4, (5, 3), (3, 4)])
---
- The first number becomes the root.
- 3 is smaller than 5, so it goes to the left.
- 8 is larger, so it goes to the right.
- 1 is smaller than 5, and smaller than 3.
- 4 is smaller than 5, but larger than 3.
- Now we look for 4. Smaller than 5: go left. The whole right side is skipped.
- Larger than 3: go right.
- Found, in three looks.
```

## Examples

### Folders

```python "A tree with any number of children"
tree = ("home", 0, [
    ("notes.txt", 2, []),
    ("photos", 0, [
        ("beach.jpg", 40, []),
        ("old", 0, [("dog.jpg", 25, [])]),
    ]),
])

def show(node, depth=0):
    name, size, children = node
    print("  " * depth + name)
    for child in children:
        show(child, depth + 1)

def total(node):
    name, size, children = node
    return size + sum(total(child) for child in children)

def deepest(node):
    return 1 + max((deepest(child) for child in node[2]), default=0)

show(tree)
print("size:", total(tree), "- levels:", deepest(tree))
```
```output
home
  notes.txt
  photos
    beach.jpg
    old
      dog.jpg
size: 67 - levels: 4
```

Three questions, and each is a few lines, thanks to recursion. The depth is passed along as an argument.

### A search tree

```python "Always in order"
class Node:
    def __init__(self, value):
        self.value = value
        self.left = self.right = None

class SearchTree:
    def __init__(self, values=()):
        self.root = None
        for value in values:
            self.add(value)

    def add(self, value):
        if self.root is None:
            self.root = Node(value)
            return
        node = self.root
        while True:
            side = "left" if value < node.value else "right"
            child = getattr(node, side)
            if child is None:
                setattr(node, side, Node(value))
                return
            node = child

    def __contains__(self, value):
        node = self.root
        while node is not None and node.value != value:
            node = node.left if value < node.value else node.right
        return node is not None

    def __iter__(self):
        yield from self._walk(self.root)

    def _walk(self, node):
        if node is not None:
            yield from self._walk(node.left)
            yield node.value
            yield from self._walk(node.right)

names = SearchTree(["Dee", "Bo", "Fay", "Ana", "Cleo"])
print(list(names))
print("Cleo" in names, "Eli" in names)
names.add("Eli")
print(next(iter(names)), "is first,", list(names)[-1], "is last")
```
```output
['Ana', 'Bo', 'Cleo', 'Dee', 'Fay']
True False
Ana is first, Fay is last
```

`_walk` first gives everything on the left, then the node itself, and then everything on the right. So it comes out sorted, without sorting.

### Level by level

```python "With a queue"
from collections import deque

tree = ("Ana", [("Bo", [("Eli", []), ("Fay", [])]), ("Cleo", [("Gil", [])])])

def levels(root):
    result = []
    queue = deque([root])
    while queue:
        names = []
        for _ in range(len(queue)):             # everyone who's on this level
            name, children = queue.popleft()
            names.append(name)
            queue.extend(children)
        result.append(names)
    return result

for depth, names in enumerate(levels(tree)):
    print(depth, names)
```
```output
0 ['Ana']
1 ['Bo', 'Cleo']
2 ['Eli', 'Fay', 'Gil']
```

Recursion goes down first. With a queue, you go across first, level by level. You'll see the same difference with graphs, in [[8.11|lesson 8.11]].

### A realistic one: words that begin with ...

```python "A tree of letters"
class WordTree:
    """Each step in the tree is one letter. Also called a trie."""

    def __init__(self, words=()):
        self.root = {}
        for word in words:
            self.add(word)

    def add(self, word):
        node = self.root
        for letter in word:
            node = node.setdefault(letter, {})
        node["end"] = True

    def starting_with(self, start):
        node = self.root
        for letter in start:
            if letter not in node:
                return
            node = node[letter]
        yield from self._words(node, start)

    def _words(self, node, word):
        if "end" in node:
            yield word
        for letter in sorted(key for key in node if key != "end"):
            yield from self._words(node[letter], word + letter)

words = WordTree(["tea", "team", "ten", "cake", "tent"])
print(list(words.starting_with("te")))
print(list(words.starting_with("tea")), list(words.starting_with("x")))
```
```output
['tea', 'team', 'ten', 'tent']
['tea', 'team'] []
```

Your phone suggests words like this while you type. For "te", it walks two steps, and everything below that spot is an answer. It never looks at "cake".

> **Try this:** add a method that gives only the first three suggestions. Does it have to find all the words for that?

## Common mistakes

### A tree that leans over

```python wrong "It has become a line"
class Node:
    def __init__(self, value):
        self.value, self.left, self.right = value, None, None

def add(node, value):
    if node is None:
        return Node(value)
    if value < node.value:
        node.left = add(node.left, value)
    else:
        node.right = add(node.right, value)
    return node

def height(node):
    return 0 if node is None else 1 + max(height(node.left), height(node.right))

root = None
for number in range(1, 101):
    root = add(root, number)
print("height:", height(root), "for 100 numbers")
```
```output
height: 100 for 100 numbers
```

If the numbers come in sorted order, each one goes to the right of the one before it. Then the tree is a linked list, and searching is `O(n)`. Seven levels would have been enough. Real search trees rearrange themselves to stay in balance ("AVL" and "red-black" trees). In Python, you'd rather use a sorted list with `bisect`, or the package `sortedcontainers`.

### Forgetting the empty tree

`node.left.value` fails if there's no left child. Begin a recursive function with `if node is None`. Then you don't have to check for it anywhere else.

### Changing it while you walk

Just as with a list: collect first what you want to remove, and remove it afterwards.

## Exercises

::: exercise count-leaves "How many leaves?"
A node is a tuple `(name, children)`. Write `leaves(node)`, which returns a list with the names of all the nodes without children, from left to right.

```starter
def leaves(node):
    return [node[0]]

print(leaves(("a", [("b", []), ("c", [("d", [])])])))
```
hint: If there are no children, the answer is a list with only this name.
hint: Otherwise, add up the lists of all the children.
```solution
def leaves(node):
    name, children = node
    if not children:
        return [name]
    result = []
    for child in children:
        result += leaves(child)
    return result

print(leaves(("a", [("b", []), ("c", [("d", [])])])))
```

```tests
# Two leaves
assert leaves(("a", [("b", []), ("c", [("d", [])])])) == ["b", "d"], f"I got {leaves(('a', [('b', []), ('c', [('d', [])])]))}."
# Only a root
assert leaves(("solo", [])) == ["solo"]
# A wider tree
assert leaves(("r", [("x", [("1", []), ("2", [])]), ("y", []), ("z", [("3", [])])])) == ["1", "2", "y", "3"]
```
```wrong
def leaves(node):
    name, children = node
    return [child[0] for child in children if not child[1]] or [name]
```
:::

::: exercise tree-height "Highest and lowest"
In a binary search tree, a node has `value`, `left` and `right`. Write `smallest(node)`, which returns the smallest value without looking at the whole tree, and `height(node)`, the number of levels. An empty tree (`None`) has height 0.

```starter
class Node:
    def __init__(self, value, left=None, right=None):
        self.value, self.left, self.right = value, left, right

def smallest(node):
    return node.value

def height(node):
    return 1

root = Node(5, Node(3, Node(1), Node(4)), Node(8))
print(smallest(root), height(root))
```
hint: Everything smaller is on the left. So keep going left until you can't go any further.
hint: The height is 1 plus the larger of the heights of both sides.
```solution
class Node:
    def __init__(self, value, left=None, right=None):
        self.value, self.left, self.right = value, left, right

def smallest(node):
    while node.left is not None:
        node = node.left
    return node.value

def height(node):
    if node is None:
        return 0
    return 1 + max(height(node.left), height(node.right))

root = Node(5, Node(3, Node(1), Node(4)), Node(8))
print(smallest(root), height(root))
```

```tests
_r = Node(5, Node(3, Node(1), Node(4)), Node(8))
# The smallest
assert smallest(_r) == 1 and smallest(Node(7)) == 7 and smallest(Node(7, None, Node(9))) == 7, f"I got {smallest(_r)}."
# The height
assert height(_r) == 3 and height(Node(7)) == 1, f"The height is {height(_r)}."
assert height(None) == 0, "An empty tree has height 0."
assert height(Node(1, None, Node(2, None, Node(3)))) == 3, "The longest way down can also be on the right."
# It doesn't look on the right
class _Trap(Node):
    @property
    def right(self): raise AssertionError("smallest doesn't have to look on the right side.")
    @right.setter
    def right(self, value): pass
assert smallest(_Trap(5, _Trap(3))) == 3
```
```wrong
class Node:
    def __init__(self, value, left=None, right=None):
        self.value, self.left, self.right = value, left, right

def smallest(node):
    while node.left is not None:
        node = node.left
    return node.value

def height(node):
    if node is None:
        return 0
    return 1 + height(node.left)
```
:::

::: exercise range-search "Everything in between"
Write a generator `between(node, low, high)`. It gives all the values from `low` to `high` (both included) of a search tree, in order. Skip the parts of the tree that can't have any.

```starter
class Node:
    def __init__(self, value, left=None, right=None):
        self.value, self.left, self.right = value, left, right

def between(node, low, high):
    yield node.value

root = Node(5, Node(3, Node(1), Node(4)), Node(8))
print(list(between(root, 2, 5)))
```
hint: Left, itself, right, as when you walk in order.
hint: You only have to go left if `node.value` is larger than `low`. And only right if it's smaller than `high`.
```solution
class Node:
    def __init__(self, value, left=None, right=None):
        self.value, self.left, self.right = value, left, right

def between(node, low, high):
    if node is None:
        return
    if node.value > low:
        yield from between(node.left, low, high)
    if low <= node.value <= high:
        yield node.value
    if node.value < high:
        yield from between(node.right, low, high)

root = Node(5, Node(3, Node(1), Node(4)), Node(8))
print(list(between(root, 2, 5)))
```

```tests
_r = Node(5, Node(3, Node(1), Node(4)), Node(8, Node(7), Node(9)))
# In between
assert list(between(_r, 2, 5)) == [3, 4, 5], f"From 2 to 5 I got {list(between(_r, 2, 5))}."
assert list(between(_r, 1, 9)) == [1, 3, 4, 5, 7, 8, 9] and list(between(_r, 6, 6)) == []
# An empty tree
assert list(between(None, 1, 2)) == []
# It skips what it can
_seen = []
class _Watch(Node):
    def __getattribute__(self, name):
        if name == "value": _seen.append(object.__getattribute__(self, "value"))
        return object.__getattribute__(self, name)
_w = _Watch(50, _Watch(30, _Watch(10), _Watch(40)), _Watch(80, _Watch(70), _Watch(90)))
assert list(between(_w, 75, 85)) == [80]
assert not {10, 30, 40} & set(_seen), f"To find 75 to 85, it also looked at {sorted({10, 30, 40} & set(_seen))}."
```
```wrong
class Node:
    def __init__(self, value, left=None, right=None):
        self.value, self.left, self.right = value, left, right

def between(node, low, high):
    if node is None:
        return
    yield from between(node.left, low, high)
    if low <= node.value <= high:
        yield node.value
    yield from between(node.right, low, high)
```
:::

## Quiz

```quiz
? You add 4, 2 and 6 to an empty search tree, in this order. Which one is the root?
+ 4 :: The first one becomes the root, and the others hang below it.
- 2, the smallest :: That one goes to the left.
- 6, the largest :: That one goes to the right.

? You walk through a search tree in-order: left, itself, right. What do you get?
- The values in the order in which you added them :: The tree doesn't remember that.
+ The values from small to large :: That's what the tree is made for.
- The root first :: That's pre-order.

? Why is recursion so handy for trees?
- It's faster than a loop :: It's usually a little slower.
+ Each child is a smaller tree, so the same function works for it :: You only have to say what to do with one node.
- Trees can't be handled with a loop :: They can, with a stack or a queue.
```
