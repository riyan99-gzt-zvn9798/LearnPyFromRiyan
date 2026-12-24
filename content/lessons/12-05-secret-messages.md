---
id: 12.5
title: Secret messages
summary: Write in code, read the reply, and then break the code without having the key.
before: strings (module 1), loops (module 2), and dictionaries and comprehensions (module 3)
related: 1.6, 1.7, 3.5, 3.9, 7.3, 8.7
source: GE025 | Cracking Codes with Python | Al Sweigart | Chapter 18: Programming the Vigenère Cipher, and chapter 19: Frequency Analysis | https://inventwithpython.com/cracking/chapter18.html
source: GE057 | Invent Your Own Computer Games with Python | Al Sweigart | Chapter 14: Caesar Cipher | https://inventwithpython.com/invent4thed/chapter14.html
---

## What you'll make

```still "This is how it goes"
MEET ME AT THE BRIDGE, with the key TEA:
FIEM QE TX TAI BKMDZI
and back again: MEET ME AT THE BRIDGE

Someone else's message, without the key:
WKH VKLS OHDYHV DW QRRQ
It was moved 3 places: THE SHIP LEAVES AT NOON
```

You make two very old codes. Julius Caesar moved each letter three places on: A becomes D, B becomes E. In the 16th century, people thought of something better: a *word* as the key, so that each letter moves a different number of places. For three hundred years, nobody could break it.

And then you break Caesar's code, without knowing the key.

These codes are for fun. For real secrets, use the package `cryptography`. Never use a code that you've made up yourself.

## Step by step

### Step 1: move the letters

::: exercise cipher-shift "Caesar's code"
Write `shift(text, places)`. Each capital letter from A to Z moves on by that number of places, and after Z it goes on with A. Small letters become capitals first. All other signs stay the same. A negative number moves back.

```starter
def shift(text, places):
    return text.upper()

print(shift("The ship leaves at noon", 3))
```
hint: `LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"`, and `LETTERS.index(letter)` is its place.
hint: `(place + places) % 26` is always from 0 to 25, for a negative number too.
```solution
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

def shift(text, places):
    return "".join(LETTERS[(LETTERS.index(sign) + places) % 26] if sign in LETTERS else sign for sign in text.upper())

print(shift("The ship leaves at noon", 3))
```

```tests
# Three places on
assert shift("ABC", 3) == "DEF", f"ABC becomes DEF, not {shift('ABC', 3)!r}."
# After Z comes A
assert shift("XYZ", 3) == "ABC", f"XYZ becomes ABC, not {shift('XYZ', 3)!r}."
# Small letters and other signs
assert shift("The ship, at 9!", 3) == "WKH VKLS, DW 9!", f"I got {shift('The ship, at 9!', 3)!r}."
# Back again
assert shift(shift("HELLO, ZOE", 17), -17) == "HELLO, ZOE", "Moving on and then back should give the same text."
# Whole rounds
assert shift("ABC", 26) == "ABC" and shift("ABC", 53) == "BCD" and shift("ABC", 0) == "ABC"
# A letter that isn't in the alphabet of 26
assert shift("É", 3) == "É", "Letters such as É stay the same."
```
```wrong
def shift(text, places):
    return "".join(chr(ord(sign) + places) if sign.isalpha() else sign for sign in text.upper())
```
:::

### Step 2: a word as the key

With the key `TEA`, the first letter moves 19 places (T), the second 4 (E), the third 0 (A), and the fourth 19 again. A space doesn't use up a letter of the key.

::: exercise cipher-key "The code with a word"
Write `encode(text, key, back=False)`. With `back=True`, it turns a secret message back into the original. The key consists of letters. Small letters in the text and in the key become capitals.

```starter
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

def encode(text, key, back=False):
    return text

print(encode("Meet me at the bridge", "tea"))
```
hint: Go through the text, and count how many *letters* you've had. That number, `% len(key)`, says which letter of the key comes next.
hint: With `back=True`, you subtract instead of adding.
```solution
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

def encode(text, key, back=False):
    steps = [LETTERS.index(letter) for letter in key.upper()]
    if back:
        steps = [-step for step in steps]
    result, used = [], 0
    for sign in text.upper():
        if sign in LETTERS:
            result.append(LETTERS[(LETTERS.index(sign) + steps[used % len(steps)]) % 26])
            used += 1
        else:
            result.append(sign)
    return "".join(result)

print(encode("Meet me at the bridge", "tea"))
```

```tests
# A well-known example
assert encode("ATTACKATDAWN", "LEMON") == "LXFOPVEFRNHR", f"ATTACKATDAWN with the key LEMON is LXFOPVEFRNHR. I got {encode('ATTACKATDAWN', 'LEMON')!r}."
# A space doesn't use up a letter of the key
assert encode("ATTACK AT DAWN", "LEMON") == "LXFOPV EF RNHR", f"With spaces I got {encode('ATTACK AT DAWN', 'LEMON')!r}."
# Back again
assert encode("LXFOPV EF RNHR", "LEMON", back=True) == "ATTACK AT DAWN", f"Back I got {encode('LXFOPV EF RNHR', 'LEMON', back=True)!r}."
# Small letters
assert encode("Attack!", "lemon") == "LXFOPV!"
# The key A does nothing, and D is Caesar's code
assert encode("HELLO", "A") == "HELLO" and encode("XYZ", "D") == "ABC"
# There and back with a long text
_t = "THE QUICK BROWN FOX, 2 LAZY DOGS & A CAT."
assert encode(encode(_t, "UMBRELLA"), "UMBRELLA", back=True) == _t
```
```wrong
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

def encode(text, key, back=False):
    result = []
    for place, sign in enumerate(text.upper()):
        step = LETTERS.index(key.upper()[place % len(key)])
        if back:
            step = -step
        result.append(LETTERS[(LETTERS.index(sign) + step) % 26] if sign in LETTERS else sign)
    return "".join(result)
```
:::

### Step 3: break Caesar's code

There are only 26 keys, so you try them all. But how does the program know which result is English? By counting letters. In English, E, T, A, O and N are very common, and Q, X and Z hardly ever occur. A text with many common letters is probably real.

::: exercise cipher-break "Without the key"
Write `crack(secret)`. It tries all 26 possibilities, and returns the number of places that the letters were moved, and the message: `(3, "THE SHIP LEAVES AT NOON")`. Give each result a score: the sum of `COMMON[letter]` for all its letters. The highest score wins.

```starter
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
# How often each letter is used in English, in percent
COMMON = dict(zip(LETTERS, [8.2, 1.5, 2.8, 4.3, 12.7, 2.2, 2.0, 6.1, 7.0, 0.2, 0.8, 4.0, 2.4, 6.7, 7.5, 1.9, 0.1, 6.0, 6.3, 9.1, 2.8, 1.0, 2.4, 0.2, 2.0, 0.1]))

def shift(text, places):
    return "".join(LETTERS[(LETTERS.index(sign) + places) % 26] if sign in LETTERS else sign for sign in text.upper())

def crack(secret):
    return 0, secret

print(crack("WKH VKLS OHDYHV DW QRRQ"))
```
hint: If the letters were moved 3 places, you get the message back with `shift(secret, -3)`.
hint: `max(range(26), key=...)` finds the number of places with the highest score.
```solution
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
# How often each letter is used in English, in percent
COMMON = dict(zip(LETTERS, [8.2, 1.5, 2.8, 4.3, 12.7, 2.2, 2.0, 6.1, 7.0, 0.2, 0.8, 4.0, 2.4, 6.7, 7.5, 1.9, 0.1, 6.0, 6.3, 9.1, 2.8, 1.0, 2.4, 0.2, 2.0, 0.1]))

def shift(text, places):
    return "".join(LETTERS[(LETTERS.index(sign) + places) % 26] if sign in LETTERS else sign for sign in text.upper())

def crack(secret):
    def score(places):
        return sum(COMMON.get(sign, 0) for sign in shift(secret, -places))
    best = max(range(26), key=score)
    return best, shift(secret, -best)

print(crack("WKH VKLS OHDYHV DW QRRQ"))
```

```tests
# Moved 3 places
assert crack("WKH VKLS OHDYHV DW QRRQ") == (3, "THE SHIP LEAVES AT NOON"), f"I got {crack('WKH VKLS OHDYHV DW QRRQ')}."
# All the keys
_t = "WE MEET NEAR THE OLD STATION, AND BRING SOME BREAD."
for _n in range(26):
    assert crack(shift(_t, _n)) == (_n, _t), f"With {_n} places I got {crack(shift(_t, _n))}."
# A text that wasn't moved
assert crack("THIS IS A NORMAL SENTENCE") == (0, "THIS IS A NORMAL SENTENCE")
# A text in which E isn't the most common letter
_t = "NOT A SOUND IN THE WOOD, BUT A LOT OF SNOW"
assert crack(shift(_t, 7)) == (7, _t), f"In this text, O is the most common letter, and not E. I got {crack(shift(_t, 7))}. Look at all the letters."
# Other signs
assert crack(shift("THERE ARE 20 STONES!", 9)) == (9, "THERE ARE 20 STONES!")
```
```wrong
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

def shift(text, places):
    return "".join(LETTERS[(LETTERS.index(sign) + places) % 26] if sign in LETTERS else sign for sign in text.upper())

def crack(secret):
    counts = {letter: secret.count(letter) for letter in LETTERS}
    most = max(counts, key=counts.get)
    places = (LETTERS.index(most) - LETTERS.index("E")) % 26
    return places, shift(secret, -places)
```
:::

## The whole program

```python "Encode, decode and crack"
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
# How often each letter is used in English, in percent
COMMON = dict(zip(LETTERS, [8.2, 1.5, 2.8, 4.3, 12.7, 2.2, 2.0, 6.1, 7.0, 0.2, 0.8, 4.0, 2.4,
                            6.7, 7.5, 1.9, 0.1, 6.0, 6.3, 9.1, 2.8, 1.0, 2.4, 0.2, 2.0, 0.1]))


def encode(text, key, back=False):
    """Moves each letter by the next letter of the key: A is 0 places, B is 1."""
    steps = [LETTERS.index(letter) for letter in key.upper()]
    if back:
        steps = [-step for step in steps]
    result, used = [], 0
    for sign in text.upper():
        if sign in LETTERS:
            result.append(LETTERS[(LETTERS.index(sign) + steps[used % len(steps)]) % 26])
            used += 1
        else:
            result.append(sign)
    return "".join(result)


def crack(secret):
    """Tries all keys of one letter. Returns the number of places, and the message."""
    def score(places):
        return sum(COMMON.get(sign, 0) for sign in encode(secret, LETTERS[places], back=True))
    best = max(range(26), key=score)
    return best, encode(secret, LETTERS[best], back=True)


message, key = "Meet me at the bridge", "tea"
secret = encode(message, key)
print(f"{message.upper()}, with the key {key.upper()}:")
print(secret)
print("and back again:", encode(secret, key, back=True))
print()

print("Someone else's message, without the key:")
found = "WKH VKLS OHDYHV DW QRRQ"
print(found)
places, text = crack(found)
print(f"It was moved {places} places: {text}")
```
```output
MEET ME AT THE BRIDGE, with the key TEA:
FIEM QE TX TAI BKMDZI
and back again: MEET ME AT THE BRIDGE

Someone else's message, without the key:
WKH VKLS OHDYHV DW QRRQ
It was moved 3 places: THE SHIP LEAVES AT NOON
```

Did you notice that Caesar's code is the same as the other one, with a key of one letter? So the whole program only needs one function for both.

## Go further

- Break the code with a word as the key. If you know that the key has 3 letters, then letters 1, 4, 7... were all moved equally far. So `crack` each of the three groups on its own. For how long texts does that work?
- And if you don't know how long the key is? Try all lengths, and compare the scores.
- Hide a message somewhere else: in the first letters of the lines of a poem.
- If the key is as long as the text, really random, and only used once, nobody can ever break it. Why not?
