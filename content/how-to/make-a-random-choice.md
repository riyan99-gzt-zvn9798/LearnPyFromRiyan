---
title: How do I make a random choice?
summary: Use the `random` module: `randint` for a number, `choice` for one item, `sample` for several.
related: 2.6, 7.4, 3.1
source: GE093 | Python documentation | Python Software Foundation | the random module | https://docs.python.org/3/library/random.html
source: GE093 | Python documentation | Python Software Foundation | the secrets module | https://docs.python.org/3/library/secrets.html
---

## Short answer

```python "A number, an item, several items"
import random

random.seed(7)      # only so that this page shows the same as your screen

names = ["Ana", "Bo", "Cleo", "Dee"]

print(random.randint(1, 6))
print(random.choice(names))
print(random.sample(names, 2))
```
```output
3
Bo
['Dee', 'Cleo']
```

- `randint(1, 6)` includes both ends.
- `choice` takes one item from a list, a tuple or a string.
- `sample` takes several **different** items.

Delete the line with `seed` to get something new each time.

## Shuffle a list

```python "Mix the cards"
import random

random.seed(7)
cards = ["A", "K", "Q", "J"]
random.shuffle(cards)
print(cards)
```
```output
['J', 'K', 'A', 'Q']
```

`shuffle` changes the list itself and returns `None`, so don't write `cards = random.shuffle(cards)`.

## Some more likely than others

```python "Mostly sunny"
import random

random.seed(4)
print(random.choices(["sun", "rain"], weights=[80, 20], k=8))
```
```output
['sun', 'sun', 'sun', 'sun', 'sun', 'sun', 'rain', 'rain']
```

With `choices`, the same item can come more than once.

## For passwords and tokens

`random` is good for games and tests, but its numbers can be predicted. For anything secret, use `secrets`:

```still "Different every time, and hard to guess"
import secrets

print(secrets.token_urlsafe(16))
print(secrets.choice(["heads", "tails"]))
```
