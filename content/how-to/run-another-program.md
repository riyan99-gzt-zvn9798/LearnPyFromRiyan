---
title: How do I start another program from Python?
summary: `subprocess.run(["program", "argument"], check=True)`
related: 4.12, 6.12, 7.6
source: GE093 | Python documentation | Python Software Foundation | library, subprocess | https://docs.python.org/3/library/subprocess.html
source: GE011 | Automate the Boring Stuff with Python | Al Sweigart | chapter 19, Keeping Time, Scheduling Tasks, and Launching Programs | https://automatetheboringstuff.com/3e/chapter19.html
---

## Short answer

A browser can't start programs, so run this on your own computer.

```local start.py "Run it, and get the output"
import subprocess
import sys

done = subprocess.run([sys.executable, "-c", "print(6 * 7)"], capture_output=True, text=True, check=True)
print("it said:", done.stdout.strip())
```
```output
it said: 42
```

- The program and each argument are separate items in the list. So a file name with a space in it isn't a problem.
- `sys.executable` is the Python that's running now. For another program, you write its name: `["git", "status"]`.
- `check=True` gives an error if the program goes wrong. Without it, you don't notice anything.
- `capture_output=True` gives you what it prints. Without it, it goes to the screen.

## If something goes wrong

```local careful.py "Errors and a time limit"
import subprocess
import sys

for code in ["import sys; sys.exit('no paper')", "while True: pass"]:
    try:
        subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True, timeout=2)
    except subprocess.CalledProcessError as problem:
        print("it stopped with", problem.returncode, "-", problem.stderr.strip())
    except subprocess.TimeoutExpired:
        print("it took too long")
```
```output
it stopped with 1 - no paper
it took too long
```

Never use `shell=True` with a text that someone else typed. They could add a command of their own to it.
