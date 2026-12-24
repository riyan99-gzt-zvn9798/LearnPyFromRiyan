---
id: 8.7
title: Hash tables
summary: How a dictionary finds one key among millions in a single step.
before: dictionaries (lesson 3.5), comparing objects (lesson 5.3) and Big O (lesson 8.1)
related: 3.5, 3.7, 5.3, 8.1, 8.2
source: GE028 | Data Structures and Information Retrieval in Python | Allen B. Downey | Implementing Mapping Types | https://allendowney.github.io/DSIRP/hashmap.html
source: GE093 | Python documentation | Python Software Foundation | language reference, object.__hash__ | https://docs.python.org/3/reference/datamodel.html#object.__hash__
---

## What it is and when to use it

You've known since module 3 that `phone["Ana"]` is quick, however large the dictionary is. How does it do that? Not by searching. It **calculates** where the answer must be.

Imagine a cloakroom with 100 hooks. You work out a number from the name on the ticket, say between 0 and 99, and hang the coat on that hook. When the owner comes back, you do the same sum again, and walk straight to the right hook. You never look at the other coats.

The sum is called a **hash function**, and the row of hooks is a **hash table**. Dictionaries and sets are built like this. You use them all day, so it's good to know why keys can't change, why a set has no order, and when it could get slow.

## The syntax

```syntax
place = hash(key) % len(table)
---
hash(key) :: Makes a whole number out of the key. The same key always gives the same number, while the program runs.
% len(table) :: Brings that large number back to a place in the table.
```

```values "What does hash give?"
word = "tea"
---
hash(5) :: 5 :: for a small whole number, the number itself
hash(5) == hash(5.0) :: True :: they're equal, so their hash is equal too
hash(word) == hash("te" + "a") :: True :: the same text gives the same hash
hash((1, 2)) == hash((1, 2)) :: True :: tuples work
hash([1, 2]) :: TypeError :: a list can change, so it has no hash
```

For texts, the number is different each time you start Python. That's on purpose: it stops people from sending a website keys that all end up in the same place.

### Two keys in one place

With 100 hooks and 60 coats, two will sooner or later get the same number. That's a **collision**. A simple solution is to have a small list at each place, a **bucket**. Then you only have to search in that short list.

As long as the table is large enough, the buckets stay short, and finding something is `O(1)`. When it gets too full, the table is made larger, and everything gets a new place.

## See it happen

A table with 4 buckets. To keep it easy to follow, the hash here is the length of the word.

```picture "Three words and a collision"
buckets = [[], [], [], []]

def place(word):
    return len(word) % 4

for word in ["tea", "cake", "pie"]:
    buckets[place(word)].append(word)

where = place("pie")
found = "pie" in buckets[where]
---
def draw(line, v, stack):
    if "buckets" not in v or line not in (1, 7, 9, 10):
        return None
    look = v.get("where") if line != 1 else None
    if line == 7:
        look = len(v["word"]) % 4
    pic = Picture()
    for i, bucket in enumerate(v["buckets"]):
        pic.cell(0, i * 38, 32, 32, i, "now" if i == look else "")
        pic.line(32, i * 38 + 16, 52, i * 38 + 16, "now" if i == look else "dim", arrow=True)
        for k, word in enumerate(bucket):
            hit = line == 10 and word == "pie"
            pic.cell(54 + k * 62, i * 38, 56, 32, word, "good" if hit or line == 7 and word == v["word"] else "")
    pic.width, pic.height = 180, 148
    return pic
---
- Four empty buckets.
- "tea" has 3 letters, and 3 % 4 is 3. So it goes in bucket 3.
- "cake" has 4 letters, and 4 % 4 is 0.
- "pie" also has 3 letters. Bucket 3 isn't empty, but there's room behind "tea". That's a collision.
- Where's "pie"? The sum says: bucket 3. The others don't matter.
- In that bucket we have to compare: first with "tea", and then with "pie". Found.
```

## Examples

### Build your own

```python "A small dictionary"
class Table:
    def __init__(self, size=8):
        self.buckets = [[] for _ in range(size)]
        self.count = 0

    def _bucket(self, key):
        return self.buckets[hash(key) % len(self.buckets)]

    def __setitem__(self, key, value):
        bucket = self._bucket(key)
        for i, (old_key, _) in enumerate(bucket):
            if old_key == key:
                bucket[i] = (key, value)        # the key was there already
                return
        bucket.append((key, value))
        self.count += 1
        if self.count > 2 * len(self.buckets):
            self._grow()

    def __getitem__(self, key):
        for old_key, value in self._bucket(key):
            if old_key == key:
                return value
        raise KeyError(key)

    def _grow(self):
        pairs = [pair for bucket in self.buckets for pair in bucket]
        self.buckets = [[] for _ in range(2 * len(self.buckets))]
        for key, value in pairs:
            self._bucket(key).append((key, value))

phone = Table()
phone["Ana"] = "555-1234"
phone["Bo"] = "555-9876"
phone["Ana"] = "555-0000"
print(phone["Ana"], phone["Bo"], phone.count)

for n in range(100):
    phone[n] = n * n
print(phone[12], "- now there are", len(phone.buckets), "buckets")
```
```output
555-0000 555-9876 2
144 - now there are 64 buckets
```

That's a working dictionary in forty lines. The one in Python is more refined and written in C, but the idea is the same.

### Why growing matters

```python "Count the comparisons"
def comparisons(count, size):
    """Average number of looks to find a key, with this many keys and buckets."""
    buckets = [[] for _ in range(size)]
    for n in range(count):
        buckets[hash(n * 7919) % size].append(n)
    return sum(len(b) * (len(b) + 1) / 2 for b in buckets) / count

for count in [100, 1000, 10_000]:
    fixed = comparisons(count, 101)
    growing = comparisons(count, count + 1)
    print(f"{count:>6} keys: {fixed:5.1f} looks with 101 buckets, {growing:.1f} if the table grows along")
```
```output
   100 keys:   1.0 looks with 101 buckets, 1.0 if the table grows along
  1000 keys:   5.5 looks with 101 buckets, 1.0 if the table grows along
 10000 keys:  50.0 looks with 101 buckets, 1.0 if the table grows along
```

With a fixed number of buckets, it's still `O(n)`, only 100 times as fast. Because the table grows along, it stays at one or two looks.

### Your own objects as keys

```python "Equal means the same hash"
class Seat:
    def __init__(self, row, number):
        self.row, self.number = row, number

    def __eq__(self, other):
        return isinstance(other, Seat) and (self.row, self.number) == (other.row, other.number)

    def __hash__(self):
        return hash((self.row, self.number))

taken = {Seat("B", 7): "Ana"}
print(taken[Seat("B", 7)])
print(taken.get(Seat("B", 8), "free"))
```
```output
Ana
free
```

First the hash leads to the right bucket. Then `==` decides if it's really the same key. That's why the two must agree ([[5.3|lesson 5.3]]): objects that are equal must have the same hash.

### A realistic one: find double files

```python "By their fingerprint"
import hashlib
from collections import defaultdict
from pathlib import Path

folder = Path("photos")
folder.mkdir()
for name, content in {"beach.jpg": b"sun sea", "copy.jpg": b"sun sea", "dog.jpg": b"woof", "x.jpg": b"sun sea"}.items():
    (folder / name).write_bytes(content)

def fingerprint(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

groups = defaultdict(list)
for path in sorted(folder.iterdir()):
    groups[fingerprint(path)].append(path.name)

for mark, names in groups.items():
    if len(names) > 1:
        print(mark[:12], names)
```
```output
a7886c50635b ['beach.jpg', 'copy.jpg', 'x.jpg']
```

`hashlib` has a different kind of hash function. SHA-256 makes a fingerprint of 64 signs out of any file, however large. If only one byte is different, you get a totally different one, and nobody has ever found two files with the same fingerprint. Unlike `hash()`, it's the same on every computer, for ever. With it you can compare files without putting them next to each other. Git gives commits their names in a similar way.

(For passwords you need yet another kind, one that's slow on purpose. See [[10.5|lesson 10.5]].)

> **Try this:** compare the sizes first, and only make a fingerprint for files of the same size. That saves a lot of reading.

## Common mistakes

### A key that changes

```python wrong "Lost in its own dictionary"
class Seat:
    def __init__(self, number):
        self.number = number

    def __eq__(self, other):
        return self.number == other.number

    def __hash__(self):
        return hash(self.number)

seat = Seat(1)
taken = {seat: "Ana"}
seat.number = 2
print(seat in taken, len(taken))
```
```output
False 1
```

The seat is in the place for number 1, and now you're looking in the place for number 2. That's the reason why lists can't be keys. Only use things that don't change.

### Saving `hash()` in a file

`hash("tea")` is another number the next time you start Python. For something that has to last, use `hashlib`.

### Counting on an order in a set

A set shows its items in the order of the buckets, so that can be different each time. A dictionary does remember the order in which you put things in.

## Exercises

::: exercise bucket-of "Which bucket?"
Write `bucket_counts(words, size)`. Use the **sum of the letter numbers** (`ord`) as the hash. Return a list with how many words are in each of the `size` buckets.

```starter
def bucket_counts(words, size):
    return [0] * size

print(bucket_counts(["ab", "ba", "c"], 4))
```
hint: `sum(ord(letter) for letter in word) % size` is the number of the bucket.
```solution
def bucket_counts(words, size):
    counts = [0] * size
    for word in words:
        counts[sum(ord(letter) for letter in word) % size] += 1
    return counts

print(bucket_counts(["ab", "ba", "c"], 4))
```
"ab" and "ba" always end up in the same bucket, because the order of the letters doesn't count. So it's not a very good hash function.

```tests
# Three words in 4 buckets
assert bucket_counts(["ab", "ba", "c"], 4) == [0, 0, 0, 3], f"I got {bucket_counts(['ab', 'ba', 'c'], 4)}."
# Five buckets
assert bucket_counts(["a", "b", "c", "f"], 5) == [0, 0, 2, 1, 1], f"With 5 buckets I got {bucket_counts(['a', 'b', 'c', 'f'], 5)}."
# No words
assert bucket_counts([], 3) == [0, 0, 0]
```
```wrong
def bucket_counts(words, size):
    counts = [0] * size
    for word in words:
        counts[len(word) % size] += 1
    return counts
```
:::

::: exercise table-delete "Take something out"
This `Table` can add and find. Write `__delitem__`, so that `del table[key]` works, and `__contains__` for `key in table`. An unknown key gives a `KeyError` when deleting.

```starter
class Table:
    def __init__(self, size=4):
        self.buckets = [[] for _ in range(size)]

    def _bucket(self, key):
        return self.buckets[hash(key) % len(self.buckets)]

    def __setitem__(self, key, value):
        bucket = self._bucket(key)
        for i, pair in enumerate(bucket):
            if pair[0] == key:
                bucket[i] = (key, value)
                return
        bucket.append((key, value))

t = Table()
t["a"] = 1
print(t.buckets)
```
hint: Look only in `self._bucket(key)`.
hint: `enumerate` gives you the position, and then `del bucket[i]`. Stop right after that.
```solution
class Table:
    def __init__(self, size=4):
        self.buckets = [[] for _ in range(size)]

    def _bucket(self, key):
        return self.buckets[hash(key) % len(self.buckets)]

    def __setitem__(self, key, value):
        bucket = self._bucket(key)
        for i, pair in enumerate(bucket):
            if pair[0] == key:
                bucket[i] = (key, value)
                return
        bucket.append((key, value))

    def __contains__(self, key):
        return any(old_key == key for old_key, _ in self._bucket(key))

    def __delitem__(self, key):
        bucket = self._bucket(key)
        for i, (old_key, _) in enumerate(bucket):
            if old_key == key:
                del bucket[i]
                return
        raise KeyError(key)

t = Table()
t["a"] = 1
print("a" in t)
del t["a"]
print("a" in t)
```

```tests
_t = Table()
for _n in range(12):
    _t[_n] = _n * 10
# in
assert hasattr(Table, "__contains__") and hasattr(Table, "__delitem__"), "Write both methods."
assert 5 in _t and 99 not in _t
# Deleting takes away only that one, also in a full bucket
del _t[4]
assert 4 not in _t, "After del t[4], it's still in there."
assert all(_n in _t for _n in range(12) if _n != 4), "Other keys disappeared too."
# An unknown key
try:
    del _t[4]
except KeyError:
    pass
else:
    assert False, "del t[4] for the second time should give a KeyError."
# It looks in one bucket only
class _Key:
    seen = 0
    def __init__(self, n): self.n = n
    def __hash__(self): return self.n
    def __eq__(self, other): _Key.seen += 1; return self.n == other.n
_u = Table()
for _n in range(40):
    _u[_Key(_n)] = 1
_Key.seen = 0
_Key(3) in _u
assert _Key.seen <= 11, f"To find one key of 40 in 4 buckets, it compared {_Key.seen} times."
```
```wrong
class Table:
    def __init__(self, size=4):
        self.buckets = [[] for _ in range(size)]

    def _bucket(self, key):
        return self.buckets[hash(key) % len(self.buckets)]

    def __setitem__(self, key, value):
        bucket = self._bucket(key)
        for i, pair in enumerate(bucket):
            if pair[0] == key:
                bucket[i] = (key, value)
                return
        bucket.append((key, value))

    def __contains__(self, key):
        return any(old_key == key for old_key, _ in self._bucket(key))

    def __delitem__(self, key):
        if key not in self:
            raise KeyError(key)
        self._bucket(key).clear()
```
:::

::: exercise group-anagrams "Words with the same letters"
"tea", "eat" and "ate" are made of the same letters. Write `anagrams(words)`. Return a list of groups of two or more words that belong together, each in the original order. Find the groups with a dictionary, without comparing all the words with each other.

```starter
def anagrams(words):
    return [words]

print(anagrams(["tea", "dog", "eat", "god", "ate", "cat"]))
```
hint: You need a key that's the same for all words in a group. What do "tea" and "eat" have in common?
hint: `"".join(sorted(word))` gives "aet" for all three.
```solution
def anagrams(words):
    groups = {}
    for word in words:
        groups.setdefault("".join(sorted(word)), []).append(word)
    return [group for group in groups.values() if len(group) > 1]

print(anagrams(["tea", "dog", "eat", "god", "ate", "cat"]))
```
Choosing the right key is often the whole solution.

```tests
# Two groups
assert sorted(anagrams(["tea", "dog", "eat", "god", "ate", "cat"])) == [["dog", "god"], ["tea", "eat", "ate"]], f"I got {anagrams(['tea', 'dog', 'eat', 'god', 'ate', 'cat'])}."
# Double letters count
assert anagrams(["aab", "abb"]) == [], f"'aab' and 'abb' don't have the same letters, but I got {anagrams(['aab', 'abb'])}."
# Nothing
assert anagrams([]) == [] and anagrams(["solo"]) == []
```
```wrong
def anagrams(words):
    groups = {}
    for word in words:
        groups.setdefault(frozenset(word), []).append(word)
    return [group for group in groups.values() if len(group) > 1]
```
:::

## Quiz

```quiz
? What's a collision?
- Two equal keys :: Those simply replace each other.
+ Two different keys that get the same place in the table :: It's normal, and the table can handle it.
- A key that's too long :: Every key becomes one number.

? Why can't a list be a key?
- It's too large :: A long tuple can be a key.
+ It can change, and then its hash would no longer lead to the right place :: You'd never find it again.
- Lists can't be compared :: They can, with `==`.

? What happens when a dictionary gets too full?
- It gives an error :: You never notice anything.
+ It makes a larger table and gives everything a new place :: So the buckets stay short.
- It becomes a list :: It stays a hash table.
```
