---
id: 6.6
title: Decorators with arguments, and functools
summary: Decorators with settings, a memory for results, and other tools for functions.
before: decorators (lesson 6.5)
related: 6.4, 6.5, 7.11, 8.13
source: GE111 | Python 3 Module of the Week | Doug Hellmann | functools, Tools for Manipulating Functions | https://pymotw.com/3/functools/index.html
source: GE050 | Intermediate Python | Muhammad Yasoob Ullah Khalid | chapter 7, Decorators | https://book.pythontips.com/en/latest/decorators.html
source: GE093 | Python documentation | Python Software Foundation | library, functools | https://docs.python.org/3/library/functools.html
---

## What it is and when to use it

`@timed` always does the same. Sometimes you want to set something: `@retry(times=3)`. Then you need a function that **makes** a decorator. That's one layer more than in [[6.5|the previous lesson]], and it's the deepest you'll have to go.

Often you don't have to write anything yourself. The module `functools` has ready-made tools for functions:

- `cache` and `lru_cache` remember results, so that the same question isn't worked out twice
- `partial` fills in some arguments beforehand
- `reduce` boils a list down to one value
- `singledispatch` chooses a function by the type of the argument

## The syntax

### A decorator with settings

```syntax
from functools import wraps

def repeat(times):
    def decorator(function):
        @wraps(function)
        def wrapper(*args, **kwargs):
            for _ in range(times):
                result = function(*args, **kwargs)
            return result
        return wrapper
    return decorator

@repeat(3)
def hello():
    print("hello")
---
def repeat(times): :: Layer 1 gets the setting, and returns a decorator.
def decorator(function): :: Layer 2 is an ordinary decorator. It gets the function.
def wrapper(*args, **kwargs): :: Layer 3 runs at every call. It can use both `times` and `function`.
@repeat(3) :: First `repeat(3)` is called. What comes out is used as the decorator.
```

So it's short for `hello = repeat(3)(hello)`.

### Tools from functools

```syntax
from functools import cache, partial

@cache
def slow_square(n):
    return n * n

to_euro = partial(round, ndigits=2)
---
@cache :: Keeps every result. The second time with the same argument, the function doesn't run.
partial(round, ndigits=2) :: A new function: `round`, with one argument filled in already.
```

`@lru_cache(maxsize=100)` does the same as `@cache`, but keeps only the 100 that were used last. Use that one if there can be very many different arguments.

## Examples

### Try again

```python "A shaky connection"
import time
from functools import wraps

def retry(times, wait=0.0, on=(Exception,)):
    """Try the function again if it raises one of these errors."""
    def decorator(function):
        @wraps(function)
        def wrapper(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return function(*args, **kwargs)
                except on as problem:
                    print(f"attempt {attempt}: {problem}")
                    if attempt == times:
                        raise
                    time.sleep(wait)
        return wrapper
    return decorator

answers = iter([None, None, "sunny"])

@retry(times=3, wait=0.1, on=(ConnectionError,))
def get_weather():
    answer = next(answers)
    if answer is None:
        raise ConnectionError("no answer")
    return answer

print(get_weather())
```
```output
attempt 1: no answer
attempt 2: no answer
sunny
```

After the last attempt, `raise` passes the error on. And only `ConnectionError` counts. A spelling mistake in `get_weather` stops the program at once, as it should.

### Remember the results

```python "From minutes to nothing"
from functools import cache

calls = 0

@cache
def fibonacci(n):
    global calls
    calls += 1
    return n if n < 2 else fibonacci(n - 1) + fibonacci(n - 2)

print(fibonacci(80))
print(calls, "calls")
print(fibonacci.cache_info())
```
```output
23416728348467685
81 calls
CacheInfo(hits=78, misses=81, maxsize=None, currsize=81)
```

Without `@cache`, this would take thousands of years: it would work out the same numbers again and again. With it, each number is worked out once. [[8.13|Lesson 8.13]] builds on this idea.

### Fill in some arguments

```python "partial"
from functools import partial

def price(amount, tax, currency):
    return f"{amount * (1 + tax):.2f} {currency}"

dutch_price = partial(price, tax=0.21, currency="EUR")
print(dutch_price(100))
print(list(map(partial(pow, 2), [1, 2, 3, 10])))
```
```output
121.00 EUR
[2, 4, 8, 1024]
```

A lambda, such as `lambda amount: price(amount, 0.21, "EUR")`, does the same. Choose what you find easier to read.

### A realistic one: a different answer for each type

```python "One name, several functions"
from datetime import date
from functools import reduce, singledispatch

@singledispatch
def show(value):
    return str(value)

@show.register
def _(value: float):
    return f"{value:,.2f}"

@show.register
def _(value: date):
    return value.strftime("%d %b %Y")

@show.register
def _(value: list):
    return ", ".join(show(item) for item in value) or "none"

for value in ["tea", 1234.5, date(2026, 12, 24), [1.0, "a"], []]:
    print(show(value))

print(reduce(lambda a, b: a * b, [1, 2, 3, 4]))
```
```output
tea
1,234.50
24 Dec 2026
1.00, a
none
24
```

`singledispatch` looks at the type of the first argument, and picks the function with that type hint. Others can add a type later, without touching your code. The last line shows `reduce`: it takes the first two items, then the result with the third, and so on. For adding up, use `sum`. For most other things, a loop is clearer.

> **Try this:** register a version of `show` for `bool` that says yes or no. (`bool` is a kind of `int`, so without it you get True.)

## Common mistakes

### Forgetting the brackets

```python wrong "The function lands in the wrong layer"
def repeat(times=2):
    def decorator(function):
        def wrapper():
            for _ in range(times):
                function()
        return wrapper
    return decorator

@repeat
def hello():
    print("hello")

hello()
```
```output
Traceback (most recent call last):
  File "main.py", line 13, in <module>
    hello()
    ~~~~~^^
TypeError: repeat.<locals>.decorator() missing 1 required positional argument: 'function'
```

Without brackets, `hello` itself is taken for `times`. Write `@repeat()`, also when you don't set anything.

### A cache for something that changes

```python wrong "Yesterday's news"
from functools import cache

stock = {"tea": 5}

@cache
def in_stock(name):
    return stock[name]

print(in_stock("tea"))
stock["tea"] = 0
print(in_stock("tea"))
```
```output
5
5
```

The function isn't called the second time, so it can't see the change. Only cache functions that always give the same answer to the same question. `in_stock.cache_clear()` empties the memory.

### A list as argument

```python wrong "It can't be a key"
from functools import cache

@cache
def total(numbers):
    return sum(numbers)

print(total([1, 2, 3]))
```
```output
Traceback (most recent call last):
  File "main.py", line 7, in <module>
    print(total([1, 2, 3]))
          ~~~~~^^^^^^^^^^^
TypeError: unhashable type: 'list'
```

The cache is a dictionary, and the arguments are the key. A list can't be a key. Pass a tuple: `total((1, 2, 3))`.

## Exercises

::: exercise tag-decorator "A tag around it"
Write a decorator with a setting: `@tag("b")` puts `<b>` and `</b>` around the text that the function returns.

```starter
from functools import wraps

def tag(name):
    def decorator(function):
        return function
    return decorator

@tag("b")
def title(text):
    return text.title()

print(title("the sea"))
```
hint: Only the third layer is missing: a `wrapper` in `decorator`.
hint: `f"<{name}>{function(*args, **kwargs)}</{name}>"`
```solution
from functools import wraps

def tag(name):
    def decorator(function):
        @wraps(function)
        def wrapper(*args, **kwargs):
            return f"<{name}>{function(*args, **kwargs)}</{name}>"
        return wrapper
    return decorator

@tag("b")
def title(text):
    return text.title()

print(title("the sea"))
```

```tests
# Bold
assert title("the sea") == "<b>The Sea</b>", f"I got {title('the sea')!r}."
# Two tags on top of each other
@tag("p")
@tag("i")
def _plain(a, b=""):
    return a + b
assert _plain("x", b="y") == "<p><i>xy</i></p>", f"With @tag('p') and @tag('i') I got {_plain('x', b='y')!r}."
# The name is kept
assert title.__name__ == "title", "Use @wraps(function)."
```
```wrong
def tag(name):
    def decorator(function):
        def wrapper(text):
            return f"<b>{function(text)}</b>"
        return wrapper
    return decorator

@tag("b")
def title(text):
    return text.title()
```
:::

::: exercise own-cache "Write your own cache"
Write a decorator `remember` for functions with one argument. It keeps the results in a dictionary, and only calls the function for an argument it hasn't seen yet. Don't use `functools.cache`.

```starter
from functools import wraps

def remember(function):
    return function

@remember
def slow_double(n):
    print("(working)")
    return n * 2

print(slow_double(4), slow_double(4))
```
hint: Make `results = {}` in the decorator, outside the wrapper.
hint: In the wrapper: if the argument isn't in `results`, call the function and store the answer. Then return `results[argument]`.
```solution
from functools import wraps

def remember(function):
    results = {}

    @wraps(function)
    def wrapper(argument):
        if argument not in results:
            results[argument] = function(argument)
        return results[argument]

    return wrapper

@remember
def slow_double(n):
    print("(working)")
    return n * 2

print(slow_double(4), slow_double(4))
```

```tests
# The answers are right
_calls = []
@remember
def _f(n):
    _calls.append(n)
    return None if n == 0 else n + 1
assert [_f(1), _f(2), _f(1)] == [2, 3, 2], "The decorated function should give the same answers."
# It only works once for each argument
assert _calls == [1, 2], f"For the arguments 1, 2 and 1, the function was called with {_calls}."
# An answer of None is remembered too
_f(0), _f(0)
assert _calls == [1, 2, 0], "If the answer is None, that's an answer too. Look if the argument is in the dictionary."
```
```wrong
def remember(function):
    results = {}

    def wrapper(argument):
        if results.get(argument) is None:
            results[argument] = function(argument)
        return results[argument]

    return wrapper
```
:::

::: exercise limit-calls "Three times is enough"
Write a decorator with a setting: `@at_most(3)`. The first three calls work as usual. After that, every call raises a `RuntimeError`.

```starter
from functools import wraps

def at_most(limit):
    def decorator(function):
        return function
    return decorator

@at_most(2)
def ring():
    return "ding"

print(ring(), ring())
```
hint: Keep a count in the second layer, `decorator`, and use `nonlocal` in the wrapper.
hint: Each function needs its own count, so don't put it in the first layer.
```solution
from functools import wraps

def at_most(limit):
    def decorator(function):
        calls = 0

        @wraps(function)
        def wrapper(*args, **kwargs):
            nonlocal calls
            if calls == limit:
                raise RuntimeError(f"{function.__name__} may only be called {limit} times")
            calls += 1
            return function(*args, **kwargs)

        return wrapper
    return decorator

@at_most(2)
def ring():
    return "ding"

print(ring(), ring())
```

```tests
# Three times is fine
@at_most(3)
def _f(n):
    return n
assert [_f(1), _f(2), _f(3)] == [1, 2, 3]
# The fourth isn't
try:
    _f(4)
except RuntimeError:
    pass
else:
    assert False, "The fourth call with @at_most(3) should raise a RuntimeError."
# Two functions with the same decorator don't share a count
_once = at_most(1)
@_once
def _a():
    return "a"
@_once
def _b():
    return "b"
_a()
try:
    assert _b() == "b"
except RuntimeError:
    raise AssertionError("Each function should have its own count.") from None
```
```wrong
from functools import wraps

def at_most(limit):
    calls = 0
    def decorator(function):
        @wraps(function)
        def wrapper(*args, **kwargs):
            nonlocal calls
            if calls == limit:
                raise RuntimeError("too often")
            calls += 1
            return function(*args, **kwargs)
        return wrapper
    return decorator
```
:::

## Quiz

```quiz
? You write `@retry(times=3)` above a function. What is called first?
- The function itself :: That isn't called at all yet.
+ `retry(times=3)` :: It returns the decorator, and that one then gets the function.
- The wrapper :: That one runs when someone calls the function.

? What does this print?
| from functools import cache
|
| @cache
| def add(a, b):
|     print("working")
|     return a + b
|
| x = add(1, 2) + add(1, 2)
| print(x)
- `working` and then `working` :: The second call doesn't run the function. And `x` is printed too.
+ `working` and then `6` :: The second time, the answer comes from the cache.
- `6` :: The first time, it does have to work.

? For which function is `@cache` a bad idea?
- The square root of a number :: The same number always gives the same root.
+ The current temperature outside :: The same question has another answer later.
- The number of letters in a word :: That never changes.
```
