---
id: 7.8
title: Debugging
summary: A calm way to find out why a program does what it does.
before: reading error messages (lesson 1.10) and functions
related: 1.10, 4.1, 7.7, 7.9
source: GE011 | Automate the Boring Stuff with Python | Al Sweigart | chapter 5, Debugging | https://automatetheboringstuff.com/3e/chapter5.html
source: GE093 | Python documentation | Python Software Foundation | library, pdb | https://docs.python.org/3/library/pdb.html
source: GE142 | Think Python, 3rd edition | Allen B. Downey | the debugging sections of the chapters | https://allendowney.github.io/ThinkPython/chap06.html
---

## What it is and when to use it

Every program has mistakes. Finding them is a skill, and you can learn it. The secret isn't to look harder at the code. It's to find out, step by step, where what *happens* differs from what you *think* happens.

A method that always works:

1. **Repeat it.** Find an example that goes wrong every time. As small as possible.
2. **Read.** Is there an error message? Read the last line first, and then where it happened.
3. **Halve it.** Look at a value in the middle of the program. Is it still right there? Then the mistake is in the second half. If not, it's in the first. Do that again.
4. **Say what you think**, and check it. "Here, `total` should be 18." Print it, or stop the program and look.
5. **Repair one thing**, and see if it helped. If not, put it back.
6. **Write a test** for it, so that it never comes back ([[7.9|next lesson]]).

If you've been stuck for half an hour, explain it aloud to someone, or to a rubber duck on your desk. You'll often hear the mistake yourself.

## The syntax

### Look with print

```syntax
print(f"{total=} {name=}")
---
{total=} :: With an `=`, the f-string shows the name and the value, with quotes around texts.
```

### Stop and look around

```syntax
breakpoint()
---
breakpoint() :: The program stops here, and you get a prompt: `(Pdb)`. That's the Python debugger.
```

| At the prompt | What it does |
|---|---|
| `p total` | show a value (`pp` for a long one) |
| `n` | next line |
| `s` | step into the function that's called |
| `r` | go on until this function returns |
| `l` | list the code around here |
| `w` | where am I? The calls that led here |
| `b 12` | also stop at line 12 |
| `c` | continue |
| `q` | quit |

You can also type any Python code there, such as `len(numbers)`.

VS Code and PyCharm have the same thing with a mouse. Click to the left of a line number to put a red dot there, a **breakpoint**, and start with F5. You see all the variables next to your code, and step with F10 (next line) and F11 (into the function).

## Examples

### Halve it

```python "Where does it go wrong?"
def clean(prices):
    return [price for price in prices if price > 0]

def discount(price):
    return price - price // 10

def total(prices):
    good = clean(prices)
    print(f"{good=}")                        # still right
    lower = [discount(price) for price in good]
    print(f"{lower=}")                       # wrong: 19 should be 17.1
    return sum(lower)

print(total([19, -1, 50]))
```
```output
good=[19, 50]
lower=[18, 45]
63
```

There are three steps. After the first one, everything is right. After the second one, it isn't. So the mistake must be in `discount`, and you don't have to look at the rest. (`//` throws away the decimals. It should be `/`.)

### The debugger

This program has a mistake: the average of 4, 6 and 8 should be 6. Press Run, and look at the conversation. The four lines in the Input box are what you'd type at the prompt.

```python "Stop in the middle"
def average(numbers):
    total = 0
    for number in numbers:
        total = number
    breakpoint()
    return total / len(numbers)

print(average([4, 6, 8]))
```
```output
> main.py(5)average()
(Pdb) p total
8
(Pdb) p sum(numbers)
18
(Pdb) p number
8
(Pdb) c
2.6666666666666665
```
```input
p total
p sum(numbers)
p number
c
```

`total` is 8, and it should have been 18. So the loop doesn't add up. Do you see it? It says `total = number`, where `total += number` was meant.

### After a crash

```python "Look at the values at the moment of the error"
import traceback

def share(total, people):
    each = total / len(people)
    return {name: each for name in people}

def main():
    groups = {"A": ["Ana", "Bo"], "B": []}
    for group, people in groups.items():
        print(group, share(100, people))

try:
    main()
except ZeroDivisionError as problem:
    for frame, line in traceback.walk_tb(problem.__traceback__):
        if frame.f_code.co_name in ("main", "share"):
            values = {name: value for name, value in frame.f_locals.items()}
            print(f"{frame.f_code.co_name}, line {line}: {values}")
```
```output
A {'Ana': 50.0, 'Bo': 50.0}
main, line 10: {'groups': {'A': ['Ana', 'Bo'], 'B': []}, 'group': 'B', 'people': []}
share, line 4: {'total': 100, 'people': []}
```

An error remembers all the functions it went through, with their variables. On your own computer you get this for free: start your program with `python -m pdb -c continue program.py`, and after a crash you can look around with `p` and `w`.

### A realistic one: make it smaller

```python "Which row is it?"
def parse(row):
    name, amount = row.split(",")
    return name, int(amount)

def load(rows):
    return dict(parse(row) for row in rows)

def smallest_failing(rows, works):
    """Halve the rows as long as one half still fails."""
    while len(rows) > 1:
        middle = len(rows) // 2
        first, second = rows[:middle], rows[middle:]
        if not works(first):
            rows = first
        elif not works(second):
            rows = second
        else:
            break
    return rows

def works(rows):
    try:
        load(rows)
        return True
    except ValueError:
        return False

rows = [f"product{n},{n}" for n in range(1000)]
rows[617] = "product617,6l7"
print(smallest_failing(rows, works))
```
```output
['product617,6l7']
```

A thousand rows, and ten steps later you're looking at the one that's wrong: someone typed the letter l for a 1. Halving works for data, for code, and with `git bisect` even for a whole history of changes.

> **Try this:** what does `smallest_failing` give if there are two bad rows?

## Common mistakes

### Changing things at random

A plus here, a minus there, perhaps it works. Even if it does, you don't know why, and it'll be back. First find out what's happening. Then you usually need to change only one thing.

### Looking at the wrong file

You change something, and nothing changes. Are you running the file that you're editing? Put `print("version 2")` at the top. If it doesn't appear, you're looking at another file.

### Not believing the message

```python wrong "It says exactly what's wrong"
prices = {"tea": 2.5}
product = "Tea"
print(prices[product])
```
```output
Traceback (most recent call last):
  File "main.py", line 3, in <module>
    print(prices[product])
          ~~~~~~^^^^^^^^^
KeyError: 'Tea'
```

"But tea is in there!" Python says that the key is `'Tea'`, with a capital. Error messages are nearly always literally true. When you don't understand one, copy the last line into a search engine, without your own names in it.

### Leaving `breakpoint()` in

```still wrong "Your colleagues will thank you"
def save(order):
    breakpoint()
    ...
```

A forgotten `breakpoint()` makes a server stop and wait for someone who isn't there. Search for it before you share your code. Linters ([[7.12|lesson 7.12]]) can find it for you.

## Exercises

Each program here has a mistake in it. Find it by looking at values. The Run button lets you add `print` lines and see what happens.

::: exercise find-max "The highest one"
`highest` should return the highest number, but for `[-5, -2, -9]` it gives 0. Find the reason, and repair it.

```starter
def highest(numbers):
    best = 0
    for number in numbers:
        if number > best:
            best = number
    return best

print(highest([3, 8, 5]))
print(highest([-5, -2, -9]))
```
hint: Print `best` in the loop. What is it at the beginning?
hint: Start with the first number of the list.
```solution
def highest(numbers):
    best = numbers[0]
    for number in numbers:
        if number > best:
            best = number
    return best

print(highest([3, 8, 5]))
print(highest([-5, -2, -9]))
```
0 was never in the list, and it's higher than all of them.

```tests
# Ordinary numbers
assert highest([3, 8, 5]) == 8
# Below zero
assert highest([-5, -2, -9]) == -2, f"For [-5, -2, -9] I got {highest([-5, -2, -9])}."
```
```wrong
def highest(numbers):
    best = -1
    for number in numbers:
        if number > best:
            best = number
    return best
```
:::

::: exercise missing-word "The last word is missing"
`longest_run` finds the longest row of equal letters: for `"aabbb"`, that's `"bbb"`. But it gives `"aa"`. Find out why.

```starter
def longest_run(text):
    best = current = ""
    for letter in text:
        if current and letter == current[-1]:
            current += letter
        else:
            if len(current) > len(best):
                best = current
            current = letter
    return best

print(longest_run("aaabb"), longest_run("aabbb"))
```
hint: Print `current` and `best` in every round. What are they at the end of the loop?
hint: The last row is never compared with the best one.
```solution
def longest_run(text):
    best = current = ""
    for letter in text:
        if current and letter == current[-1]:
            current += letter
        else:
            current = letter
        if len(current) > len(best):
            best = current
    return best

print(longest_run("aaabb"), longest_run("aabbb"))
```
It only compared when a new letter came. After the last row, no new letter comes. Now it compares in every round.

```tests
# At the beginning, in the middle, and at the end
assert longest_run("aaabb") == "aaa"
assert longest_run("abbbc") == "bbb", f"For 'abbbc' I got {longest_run('abbbc')!r}."
assert longest_run("aabbb") == "bbb", f"For 'aabbb' I got {longest_run('aabbb')!r}."
# With two of the same length, the first one
assert longest_run("aabb") == "aa" and longest_run("") == ""
```
```wrong
def longest_run(text):
    best = current = ""
    for letter in text:
        if current and letter == current[-1]:
            current += letter
        else:
            if len(current) > len(best):
                best = current
            current = letter
    return current
```
:::

::: exercise two-bugs "Two mistakes"
`average_words(texts)` should give the average number of words per text, without the empty texts. There are **two** mistakes in it. Repair one, look again, and then the other.

```starter
def average_words(texts):
    total = count = 0
    for text in texts:
        words = text.split(" ")
        if text:
            total += len(words)
        count += 1
    return total / count

print(average_words(["one two", "three"]))
print(average_words(["one  two", "", "three"]))
```
hint: Try them one at a time: `["one  two"]` (with two spaces), and then `["one", ""]`.
hint: `split(" ")` and `split()` aren't the same. And which texts should be counted?
```solution
def average_words(texts):
    total = count = 0
    for text in texts:
        words = text.split()
        if words:
            total += len(words)
            count += 1
    return total / count

print(average_words(["one two", "three"]))
print(average_words(["one  two", "", "three"]))
```

```tests
# An ordinary case
assert average_words(["one two", "three"]) == 1.5
# Two spaces between words
assert average_words(["one  two"]) == 2, f"For ['one  two'] with two spaces I got {average_words(['one  two'])}."
# Empty texts don't count
assert average_words(["one", "", "  ", "two three"]) == 1.5, f"With empty texts in between I got {average_words(['one', '', '  ', 'two three'])}."
```
```wrong
def average_words(texts):
    total = count = 0
    for text in texts:
        words = text.split()
        if text:
            total += len(words)
            count += 1
    return total / count
```
:::

## Quiz

```quiz
? A program with ten steps gives a wrong result. Where do you look first?
- At step 1, and then one by one :: That can take ten looks.
+ Halfway, after step 5 :: If it's still right there, half of the program is innocent.
- At the last line, because that's where the result comes out :: The mistake is usually much earlier.

? What does `print(f"{x=}")` show if `x` is `"3"`?
- `x=3` :: Then you couldn't see that it's a text.
+ `x='3'` :: With the quotes, so you see right away that it isn't a number.
- `3` :: The `=` adds the name.

? You've found and repaired a mistake. What now?
- Delete the example that went wrong :: That's worth keeping.
+ Write a test with that example :: Then you'll know at once if it ever comes back.
- Look for the next one in the same place :: Maybe, but first make sure that this one stays away.
```
