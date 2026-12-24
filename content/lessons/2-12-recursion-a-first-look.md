---
id: 2.12
title: Recursion, a first look
summary: Functions that call themselves, when that's a good idea, and how they know when to stop.
before: return values and the call stack (lessons 2.8 and 2.10)
related: 2.10, 2.2, 8.8, 8.13
source: GE138 | The Recursive Book of Recursion | Al Sweigart | chapter 1, What Is Recursion? | https://inventwithpython.com/recursion/chapter1.html
source: GE142 | Think Python, 3rd edition | Allen B. Downey | chapter 5, Conditionals and Recursion | https://allendowney.github.io/ThinkPython/chap05.html
source: GE142 | Think Python, 3rd edition | Allen B. Downey | chapter 6, Return Values (the sections on recursion) | https://allendowney.github.io/ThinkPython/chap06.html
---

## What it is and when to use it

A function can call other functions. It can also call **itself**. That's called **recursion**.

It sounds like a trick, but you know the idea from daily life. How do you eat a bowl of soup? Take a spoonful, and then eat the bowl of soup that's left. The task contains a smaller version of itself, and at some point the bowl is empty and you stop.

Recursion fits problems that are made of smaller copies of the same problem: folders that contain folders, a family tree, a list with lists inside it, a maze. For plain counting, a loop is simpler and faster. This lesson uses simple examples so you can see how it works. The real uses come in module 8.

## The syntax

```syntax
def countdown(n):
    if n == 0:
        print("Go!")
        return
    print(n)
    countdown(n - 1)
---
if n == 0: :: The **base case**: the version that's so small that the answer is obvious. No new call is made here, so this is where it stops.
countdown(n - 1) :: The **recursive call**: the same function, with a **smaller** problem.
```

Every recursive function needs both: a base case, and a step that gets closer to it. If one is missing, it never stops.

## See it happen

```visual "3 + 2 + 1, one workspace at a time"
def add_up(n):
    if n == 1:
        return 1
    return n + add_up(n - 1)

s = add_up(3)
---
- Python remembers the function.
- The first call: `n` is 3.
- Not the base case yet.
- To work out 3 + ..., Python needs `add_up(2)`. A new workspace starts, and the first one waits.
- 2 isn't the base case either.
- So there's a third workspace, with an `n` of 1.
- This is the base case.
- It hands back 1, without calling anyone.
- The second workspace can go on: 2 + 1, so it hands back 3.
- Now the first one can finish: 3 + 3.
- The answer is 6, and all the workspaces are gone.
```

There are three `n`s at the same time, one in each workspace. That's the point that confuses most people. It looks like one variable in the code, but every call has its own.

## Examples

### Count down

```python "Without a loop"
def countdown(n):
    if n == 0:
        print("Go!")
        return
    print(n)
    countdown(n - 1)

countdown(3)
```
```output
3
2
1
Go!
```

### Before the call, and after it

```python "Down and up again"
def bounce(n):
    if n == 0:
        print("floor")
        return
    print("down", n)
    bounce(n - 1)
    print("up", n)

bounce(3)
```
```output
down 3
down 2
down 1
floor
up 1
up 2
up 3
```

The line after the call has to wait until that call is completely finished. So the "up" lines come out in the opposite order: the last call is the first to finish.

### An answer that's built on the way back

```python "Factorial"
def factorial(n):
    """Return 1 x 2 x ... x n."""
    if n <= 1:
        return 1
    return n * factorial(n - 1)

print(factorial(5))
print(factorial(20))
```
```output
120
2432902008176640000
```

To read such a function, don't try to follow all the calls. Trust that `factorial(n - 1)` gives the right answer, and only ask: is this step right **if** that's true? Five times the factorial of 4 is indeed the factorial of 5.

### Text

```python "Turn a word around"
def backwards(text):
    if len(text) <= 1:
        return text
    return backwards(text[1:]) + text[0]

print(backwards("stressed"))
```
```output
desserts
```

The smaller problem is the text without its first letter. Turn that around, and put the first letter at the end. An empty text or a single letter is already done.

### A realistic one: a problem in two halves

```python "Guess a number in very few steps"
def find(secret, low, high, tries=1):
    """Find a number between low and high, and return how many tries it took."""
    guess = (low + high) // 2
    if guess == secret:
        return tries
    if guess < secret:
        return find(secret, guess + 1, high, tries + 1)
    return find(secret, low, guess - 1, tries + 1)

for secret in range(100, 1001, 300):
    print(secret, "found in", find(secret, 1, 1000), "tries")
```
```output
100 found in 10 tries
400 found in 9 tries
700 found in 9 tries
1000 found in 10 tries
```

Every call throws away half of the numbers and then solves the same problem with the other half. For 1000 numbers, 10 tries are always enough. This is called **binary search**, and [[8.2|lesson 8.2]] is about it.

> **Try this:** search between 1 and 1,000,000. How many more tries does it take?

## Common mistakes

### No base case

```still wrong "It counts on below zero"
def countdown(n):
    print(n)
    countdown(n - 1)
```

After 1 come 0, -1, -2 and so on. Every call puts another workspace on the pile, and none of them ever finishes. Python allows about 1000 of them, and then stops with `RecursionError: maximum recursion depth exceeded`. If you see that message, look for the base case first.

### Going the wrong way

```still wrong "Further and further from 0"
def countdown(n):
    if n == 0:
        print("Go!")
        return
    print(n)
    countdown(n + 1)
```

There's a base case, but the calls move away from it, so this ends with a `RecursionError` too. Check that each call gets **closer** to the base case.

### Stepping over the base case

`if n == 0` never catches 5, 3, 1, -1, -3... With steps of two, use `if n <= 0`. It's a good habit anyway: `<=` also stops a call that starts below zero.

### Forgetting to return the answer

```python wrong "Where did it go?"
def add_up(n):
    if n == 1:
        return 1
    n + add_up(n - 1)

print(add_up(1))
print(add_up(2))
```
```output
1
None
```

The sum is worked out, and then nothing happens with it. A recursive function that has an answer needs `return` in **every** way through:

```python fixed "Hand the answer up"
def add_up(n):
    if n == 1:
        return 1
    return n + add_up(n - 1)

print(add_up(1))
print(add_up(2))
```
```output
1
3
```

### Doing the same work again and again

```python wrong "Slow for no good reason"
calls = 0

def fib(n):
    """Return a Fibonacci number: each is the sum of the two before it."""
    global calls
    calls += 1
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)

print(fib(20), "took", calls, "calls")
```
```output
6765 took 21891 calls
```

Both calls work out many of the same numbers. With every step, the work grows by more than half. A loop does it in 20 rounds:

```python fixed "With a loop"
def fib(n):
    a, b = 0, 1
    for step in range(n):
        a, b = b, a + b
    return a

print(fib(20))
```
```output
6765
```

If you ask yourself whether a loop would be easier, it nearly always is. Keep recursion for problems that branch.

## Exercises

::: exercise stars "A triangle without a loop"
Write a recursive function `triangle(n)` that prints a row of `n` stars, then one of `n - 1`, down to one star. Don't use a loop.

```starter
def triangle(n):
    print("*" * n)

triangle(4)
```
hint: Print one row, and leave the rest to `triangle(n - 1)`.
hint: The base case: if `n` is 0, there's nothing to print, so `return`.
```solution
def triangle(n):
    if n == 0:
        return
    print("*" * n)
    triangle(n - 1)

triangle(4)
```
Swap the last two lines of the function, and the triangle is upside down.

```tests
# Four rows, each one shorter
assert _output.split() == ["****", "***", "**", "*"], f"I got:\n{_output}"
# It works for 6 and for 0
import io as _io, contextlib as _c
def _t(n):
    _b = _io.StringIO()
    with _c.redirect_stdout(_b):
        triangle(n)
    return _b.getvalue().split()
assert _t(6) == ["*" * _n for _n in range(6, 0, -1)], f"For 6 I got {_t(6)}."
assert _t(0) == [], "For 0 it shouldn't print any stars."
# There is no loop
assert "for " not in _source and "while " not in _source, "Do it without a loop."
```
```wrong
def triangle(n):
    for row in range(n, 0, -1):
        print("*" * row)
triangle(4)
```
:::

::: exercise power "Powers"
Write a recursive function `power(base, n)` that returns `base` multiplied by itself `n` times. Use `*`, but not `**`. Anything to the power 0 is 1.

```starter
def power(base, n):
    return base

print(power(2, 10))
```
hint: The base case is `n == 0`, with the answer 1.
hint: `power(2, 10)` is 2 times `power(2, 9)`.
```solution
def power(base, n):
    if n == 0:
        return 1
    return base * power(base, n - 1)

print(power(2, 10))
```

```tests
# 2 to the power 10 is 1024
assert power(2, 10) == 1024, f"I got {power(2, 10)}."
# 5 to the power 0 is 1, and 3 to the power 4 is 81
assert (power(5, 0), power(3, 4)) == (1, 81), f"I got {power(5, 0)} and {power(3, 4)}."
# It calls itself, and doesn't use **
assert _source.count("power(") >= 3 and "**" not in _source, "Let the function call itself, and don't use `**`."
```
```wrong
def power(base, n):
    if n == 0:
        return 0
    return base * power(base, n - 1)
print(power(2, 10))
```
:::

::: exercise digits-again "Add up the digits, again"
In [[2.2|lesson 2.2]] you added up the digits of a number with a loop. Do it again as a recursive function `digit_sum(n)`: `digit_sum(5082)` returns 15.

```starter
def digit_sum(n):
    return n

print(digit_sum(5082))
```
hint: The last digit is `n % 10`, and the rest of the number is `n // 10`.
hint: Base case: a number below 10 is its own digit sum.
```solution
def digit_sum(n):
    if n < 10:
        return n
    return n % 10 + digit_sum(n // 10)

print(digit_sum(5082))
```

```tests
# 5082 gives 15
assert digit_sum(5082) == 15, f"I got {digit_sum(5082)}."
# 7 gives 7, 0 gives 0 and 999999 gives 54
assert (digit_sum(7), digit_sum(0), digit_sum(999999)) == (7, 0, 54), f"I got {digit_sum(7)}, {digit_sum(0)} and {digit_sum(999999)}."
# There is no loop
assert "for " not in _source and "while " not in _source, "Do it without a loop."
```
```wrong
def digit_sum(n):
    if n < 10:
        return n
    return n % 10 + n // 10
```
:::

## Quiz

```quiz
? What does this print?
| def f(n):
|     if n == 0:
|         return 0
|     return 2 + f(n - 1)
| print(f(3))
- `2` :: Each of the three calls adds 2.
+ `6` :: 2 + 2 + 2 + 0.
- `0` :: That's only the answer of the base case.

? What does this print?
| def f(n):
|     if n > 0:
|         f(n - 1)
|         print(n, end=" ")
| f(3)
- `3 2 1` :: The `print` comes after the call, so it waits.
+ `1 2 3` :: The deepest call finishes first, and that's the one with 1.
- `0 1 2 3` :: With 0, the condition is false and nothing is printed.

? What's the job of the base case?
- It makes the function faster :: It's about stopping, not about speed.
+ It gives an answer without another call :: Without it, the calls would go on until Python stops them.
- It's the first call :: It's the last one. The first call is the biggest problem.

? You want to add up the numbers in a file with a million lines. What do you use?
+ A loop :: It's simple, and a million calls on top of each other don't fit on the call stack.
- Recursion :: Python stops at about 1000 calls inside each other.
- Both are fine :: Try it with 5000 numbers: the recursive version ends with a `RecursionError`.
```
