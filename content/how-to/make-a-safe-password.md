---
title: How do I make a safe password or a random code?
summary: `secrets.token_urlsafe(16)`. Never use `random` for this.
related: 2.6, 7.4, 10.5, how-to/make-a-random-choice
source: GE093 | Python documentation | Python Software Foundation | library, secrets | https://docs.python.org/3/library/secrets.html
---

## Short answer

```python "A code for a link or a key"
import secrets

code = secrets.token_urlsafe(16)
print(len(code), "signs, different each time:", code != secrets.token_urlsafe(16))
```
```output
22 signs, different each time: True
```

`random` is made for games. Whoever sees enough of its numbers can work out the next ones. `secrets` uses the best source of chance that your computer has.

## A password with your own rules

```python "At least one of each kind"
import secrets
import string

def make_password(length=14):
    signs = string.ascii_letters + string.digits + "-_!?"
    while True:
        password = "".join(secrets.choice(signs) for _ in range(length))
        if any(s.islower() for s in password) and any(s.isupper() for s in password) and any(s.isdigit() for s in password):
            return password

password = make_password()
print(len(password), any(sign.isdigit() for sign in password))
```
```output
14 True
```

## One that you can remember

A few random words are just as strong as a short mess of signs, and much easier to type:

```python "Four words"
import secrets

words = "river candle orange window paper garden silver monkey bridge winter coffee shadow".split()
phrase = " ".join(secrets.choice(words) for _ in range(4))
print(len(phrase.split()), "words")
```
```output
4 words
```

For a real one, take a list with thousands of words. And to *store* the passwords of other people, you need something else: [[10.5|lesson 10.5]].
