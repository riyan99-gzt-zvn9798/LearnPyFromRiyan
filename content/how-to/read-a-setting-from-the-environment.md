---
title: How do I keep a password or key out of my code?
summary: Put it in an environment variable, and read it with `os.environ`.
related: 4.11, 7.6, 10.15
source: GE093 | Python documentation | Python Software Foundation | library, os.environ | https://docs.python.org/3/library/os.html#os.environ
---

## Short answer

```python "Read it, with a clear message"
import os

os.environ["SHOP_KEY"] = "secret-123"        # only for this example: normally you set it outside

key = os.environ.get("SHOP_KEY")
if not key:
    raise SystemExit("Set SHOP_KEY first")
print("Key found, it ends in", key[-3:])
```
```output
Key found, it ends in 123
```

`os.environ["SHOP_KEY"]` without `get` gives a `KeyError` if it isn't there.

## How do you set it?

For one terminal window, before you start your program:

- PowerShell: `$env:SHOP_KEY = "secret-123"`
- Command Prompt: `set SHOP_KEY=secret-123`
- Mac and Linux: `export SHOP_KEY="secret-123"`

## In a file

Many projects have a file `.env` with lines such as `SHOP_KEY=secret-123`. The package `python-dotenv` reads it. **Put `.env` in your `.gitignore`**, so that it never ends up on GitHub.

If a key has been in your code on GitHub, even for a minute, get a new one. There are programs that look for them day and night.
