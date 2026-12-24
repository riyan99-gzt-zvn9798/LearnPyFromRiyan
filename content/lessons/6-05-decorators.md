---
id: 6.5
title: Decorators
summary: Add something to a function without changing the function itself.
before: closures (lesson 6.4) and flexible arguments (lesson 3.11)
related: 3.11, 5.4, 6.4, 6.6
source: GE050 | Intermediate Python | Muhammad Yasoob Ullah Khalid | chapter 7, Decorators | https://book.pythontips.com/en/latest/decorators.html
source: GE023 | Composing Programs | John DeNero | 1.6 Higher-Order Functions, Function Decorators | https://composingprograms.com/3ed/pages/16-higher-order-functions.html
source: GE093 | Python documentation | Python Software Foundation | library, functools.wraps | https://docs.python.org/3/library/functools.html#functools.wraps
---

## What it is and when to use it

You have ten functions, and you want to know how long each of them takes. You could add the same three lines to all ten. Or you write those lines once, as a **decorator**, and put one line with an `@` above each function.

You've used them already: `@property`, `@classmethod`, `@dataclass`. A decorator is a function that takes a function, and gives back another one, usually the same function with something around it.

Typical uses: measuring time, logging, remembering results, trying again after an error, checking if someone is logged in, and telling a web framework which function belongs to which address (module 10).

## The syntax

```syntax
from functools import wraps

def shout(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        result = function(*args, **kwargs)
        return result.upper()
    return wrapper

@shout
def greet(name):
    return f"hello, {name}"
---
def shout(function): :: The decorator. It gets the function that's below the `@`.
@wraps(function) :: Copies the name and the explanation of the old function to the new one. Always do this.
def wrapper(*args, **kwargs): :: The new function. It accepts any arguments, and passes them on.
result = function(*args, **kwargs) :: Calls the old one. You can do something before it and after it.
return wrapper :: From now on, this is what's called.
@shout :: Short for `greet = shout(greet)`, right after the definition.
```

That last line is all there is to it. `@` isn't magic, only a short way to write it.

## See it happen

```visual "greet = twice(greet)"
def twice(f):
    def wrapper(n):
        return f(f(n))
    return wrapper

@twice
def add3(n):
    return n + 3

x = add3(1)
---
- The decorator is an ordinary function.
- Python sees the `@`, and finds out which function it means: `twice`.
- Then it makes `add3`, but doesn't give it its name yet.
- It calls `twice` with the new function. Inside, that one is called `f`.
- `twice` makes the wrapper. The wrapper remembers `f`.
- And returns it.
- That's the result of the decorator.
- The name `add3` now belongs to the wrapper.
- `add3(1)` really calls the wrapper.
- The wrapper calls the first function, with 1.
- That gives 4.
- The wrapper calls it again, now with 4.
- That gives 7.
- The wrapper is finished.
- And `x` is 7.
```

## Examples

### Before and after

```python "Say what's happening"
from functools import wraps

def announce(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        print(f"{function.__name__} starts")
        result = function(*args, **kwargs)
        print(f"{function.__name__} gives {result!r}")
        return result
    return wrapper

@announce
def add(a, b):
    return a + b

@announce
def initials(*names):
    return "".join(name[0] for name in names)

total = add(2, b=3)
initials("Ana", "Mora")
print("Total:", total)
```
```output
add starts
add gives 5
initials starts
initials gives 'AM'
Total: 5
```

One decorator works for functions with completely different arguments, thanks to `*args, **kwargs`.

### How long does it take?

```python "A stopwatch"
import time
from functools import wraps

def timed(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        try:
            return function(*args, **kwargs)
        finally:
            seconds = time.perf_counter() - start
            print(f"{function.__name__} took {seconds:.1f} s")
    return wrapper

@timed
def slow_sum(numbers):
    time.sleep(0.2)
    return sum(numbers)

print(slow_sum([1, 2, 3]))
```
```output
slow_sum took 0.2 s
6
```

With `finally`, you see the time also when the function stops with an error.

### Two on top of each other

```python "From the bottom up"
from functools import wraps

def bold(function):
    @wraps(function)
    def wrapper(*args):
        return f"<b>{function(*args)}</b>"
    return wrapper

def italic(function):
    @wraps(function)
    def wrapper(*args):
        return f"<i>{function(*args)}</i>"
    return wrapper

@bold
@italic
def title(text):
    return text.title()

print(title("the sea"))
```
```output
<b><i>The Sea</i></b>
```

The one closest to the function goes first. It's the same as `title = bold(italic(title))`.

### A realistic one: a list of commands

```python "Register functions"
commands = {}

def command(function):
    """Add this function to the list of commands."""
    commands[function.__name__] = function
    return function

@command
def add(items, *names):
    """Add things to the list."""
    items.extend(names)

@command
def remove(items, name):
    """Take one thing off the list."""
    items.remove(name)

@command
def show(items):
    """Show the list."""
    print(", ".join(items) or "(empty)")

basket = []
for line in ["add tea milk", "show", "remove tea", "show", "dance"]:
    name, *words = line.split()
    if name in commands:
        commands[name](basket, *words)
    else:
        print(f"I don't know '{name}'. Try: {', '.join(commands)}")
```
```output
tea, milk
milk
I don't know 'dance'. Try: add, remove, show
```

This decorator doesn't change the function at all. It only notes it down, and gives the same function back. To add a command, you write a function with `@command` above it, and it's in the list. Flask works like this, with `@app.route("/")`.

> **Try this:** add a command `help` that prints the name and explanation (`function.__doc__`) of all the commands.

## Common mistakes

### Forgetting to return the result

```python wrong "The answer disappears"
def announce(function):
    def wrapper(*args):
        print("calling", function.__name__)
        function(*args)
    return wrapper

@announce
def add(a, b):
    return a + b

print(add(2, 3))
```
```output
calling add
None
```

The wrapper has to pass the answer on: `return function(*args)`.

### Forgetting `wraps`

```python wrong "It lost its name"
def quiet(function):
    def wrapper(*args):
        return function(*args)
    return wrapper

@quiet
def area(width, height):
    """Area of a rectangle."""
    return width * height

print(area.__name__, area.__doc__)
```
```output
wrapper None
```

`help(area)` and error messages now talk about `wrapper`. With `@wraps(function)` above the wrapper, the name and the explanation are kept.

### Calling the function in the decorator

```python wrong "It runs once, too early"
def loud(function):
    print(function("hi"))
    return function

@loud
def say(text):
    return text + "!"
```
```output
hi!
```

The body of the decorator runs once, when Python reads the definition. What should happen at every call belongs in the wrapper.

## Exercises

::: exercise double-it "Twice as much"
Write a decorator `doubled`. A function with `@doubled` above it gives twice its normal answer.

```starter
def doubled(function):
    return function

@doubled
def price(cups):
    return cups * 2.5

print(price(2))
```
hint: Make a `wrapper(*args, **kwargs)` that calls the function, and returns the answer times 2.
```solution
from functools import wraps

def doubled(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        return function(*args, **kwargs) * 2
    return wrapper

@doubled
def price(cups):
    return cups * 2.5

print(price(2))
```

```tests
# price(2) is 5, doubled is 10
assert price(2) == 10, f"price(2) gives {price(2)}."
# Any arguments
@doubled
def _f(a, b=1, *, c=0):
    return a + b + c
assert _f(1) == 4 and _f(1, 2) == 6 and _f(1, c=5) == 14, "The wrapper should pass all arguments on, also the ones with a name."
# The name is kept
assert _f.__name__ == "_f", "Use @wraps(function), so that the function keeps its name."
```
```wrong
def doubled(function):
    def wrapper(n):
        return function(n) * 2
    return wrapper

@doubled
def price(cups):
    return cups * 2.5
```
:::

::: exercise count-calls "How often?"
Write a decorator `counted`. It counts how often the function is called, in `function.calls`. A function can have attributes of its own, just like an object.

```starter
from functools import wraps

def counted(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        return function(*args, **kwargs)
    return wrapper

@counted
def hello():
    return "hi"

hello()
print(hello())
```
hint: After the definition of the wrapper, write `wrapper.calls = 0`.
hint: In the wrapper: `wrapper.calls += 1`.
```solution
from functools import wraps

def counted(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        wrapper.calls += 1
        return function(*args, **kwargs)
    wrapper.calls = 0
    return wrapper

@counted
def hello():
    return "hi"

hello()
hello()
print(hello.calls)
```

```tests
# It starts at 0
@counted
def _a():
    return 1
assert getattr(_a, "calls", None) == 0, f"Before the first call, calls is {getattr(_a, 'calls', 'missing')}."
# And counts
assert _a() + _a() + _a() == 3
assert _a.calls == 3, f"After three calls, it says {_a.calls}."
# Each function has its own count
@counted
def _b():
    return 2
_b()
assert _b.calls == 1 and _a.calls == 3, "Two functions shouldn't share one count."
```
```wrong
from functools import wraps

count = 0

def counted(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        global count
        count += 1
        wrapper.calls = count
        return function(*args, **kwargs)
    wrapper.calls = 0
    return wrapper
```
:::

::: exercise no-negatives "Refuse negative numbers"
Write a decorator `positive_only`. If one of the arguments is a number below zero, with a name or without, it raises a `ValueError`, and the function isn't called.

```starter
from functools import wraps

def positive_only(function):
    return function

@positive_only
def area(width, height):
    return width * height

print(area(2, 3))
```
hint: In the wrapper, look at `args` and at `kwargs.values()`.
hint: `any(value < 0 for value in [*args, *kwargs.values()])`
```solution
from functools import wraps

def positive_only(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        for value in [*args, *kwargs.values()]:
            if value < 0:
                raise ValueError(f"{function.__name__} doesn't take negative numbers: {value}")
        return function(*args, **kwargs)
    return wrapper

@positive_only
def area(width, height):
    return width * height

print(area(2, 3))
```

```tests
# Good numbers
assert area(2, 3) == 6 and area(0, height=5) == 0
# Bad ones
def _refused(*args, **kwargs):
    try:
        area(*args, **kwargs)
    except ValueError:
        return True
    return False
assert _refused(-2, 3), "area(-2, 3) should raise a ValueError."
assert _refused(2, height=-3), "area(2, height=-3) should raise a ValueError too."
```
```wrong
from functools import wraps

def positive_only(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if any(value < 0 for value in args):
            raise ValueError("no negative numbers")
        return function(*args, **kwargs)
    return wrapper

@positive_only
def area(width, height):
    return width * height
```
:::

## Quiz

```quiz
? You write `@log` on the line above `def save():`. What is that short for?
- `log(save())` :: Then `save` would be called, and its answer given to `log`.
+ `save = log(save)` :: The name `save` now points to what `log` returned.
- `log = save` :: Then `log` would be gone.

? What does this print?
| def add_one(f):
|     def wrapper(x):
|         return f(x) + 1
|     return wrapper
|
| @add_one
| def double(x):
|     return x * 2
|
| print(double(5))
- `10` :: That's `double` without the decorator.
+ `11` :: First `5 * 2`, and then plus 1.
- `12` :: The 1 is added after `double`, not before.

? Why `*args, **kwargs` in the wrapper?
- Python requires it :: A wrapper with other arguments works, but only for some functions.
+ So that it fits any function :: Whatever comes in is passed on.
- It makes it faster :: It doesn't.
```
