---
title: Advanced features
summary: Generators, closures, decorators, context managers, type hints and async, all on one page.
related: 6.1, 6.2, 6.4, 6.5, 6.7, 6.8, 6.14
source: GE093 | Python documentation | Python Software Foundation | language reference, chapters 6 to 8 | https://docs.python.org/3/reference/compound_stmts.html
source: GE093 | Python documentation | Python Software Foundation | library, functools, contextlib, typing and asyncio | https://docs.python.org/3/library/index.html
---

## Generators

```syntax
def count_up(limit):
    n = 1
    while n <= limit:
        yield n
        n += 1

squares = (n * n for n in count_up(5))
---
yield n :: Hands out a value, and pauses.
(n * n for n in count_up(5)) :: A generator expression: one item at a time, no list.
```

| Code | What it does |
|---|---|
| `next(g)` | the next value, or `StopIteration` |
| `next(g, None)` | the next value, or `None` |
| `yield from other` | hands out everything from `other` |
| `return` | ends the generator |

Lessons [[6.1|6.1]] to [[6.3|6.3]].

## Closures

```syntax
def make_counter():
    count = 0
    def step():
        nonlocal count
        count += 1
        return count
    return step
---
nonlocal count :: Give a new value to the variable of the outer function.
return step :: Returns the function itself, without brackets.
```

`global name` does the same for a variable of the whole file. Lesson [[6.4|6.4]].

## Decorators

```syntax
def announce(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        print("calling", function.__name__)
        return function(*args, **kwargs)
    return wrapper

@announce
def add(a, b):
    return a + b
---
@wraps(function) :: From `functools`. Keeps the name and the explanation.
return function(*args, **kwargs) :: Calls the old function, and passes the answer on.
@announce :: Short for `add = announce(add)`.
```

With a setting, there's one more layer around it: `@repeat(3)`. Lessons [[6.5|6.5]] and [[6.6|6.6]].

### Ready-made ones

| Decorator | What it does |
|---|---|
| `@cache` | remembers answers (from `functools`) |
| `@cached_property` | works it out once (from `functools`) |
| `@contextmanager` | makes a `with` (from `contextlib`) |
| `@dataclass` | writes methods (from `dataclasses`) |

## Context managers

```syntax
@contextmanager
def opened(name):
    thing = start(name)
    try:
        yield thing
    finally:
        thing.stop()
---
yield thing :: Here the `with` block runs. `as` gets `thing`.
finally: :: Runs in any case.
```

As a class: `__enter__(self)` and `__exit__(self, kind, error, trace)`. Lesson [[6.7|6.7]].

## Type hints

| Hint | Means |
|---|---|
| `list[int]`, `dict[str, int]` | what's in it |
| `str \| None` | a text or nothing |
| `Callable[[int], str]` | a function |
| `Iterable[str]` | anything you can loop over |
| `Literal["a", "b"]` | only these values |
| `type Prices = dict[str, float]` | a name for a type |
| `def f[T](x: T) -> T` | any type, the same out as in |

Lessons [[5.9|5.9]] and [[6.8|6.8]].

## Async

```syntax
async def main():
    async with asyncio.TaskGroup() as group:
        a = group.create_task(fetch("a"))
        b = group.create_task(fetch("b"))
    print(a.result(), b.result())

asyncio.run(main())
---
async def main(): :: A coroutine function. `await` only works in one of these.
asyncio.TaskGroup() :: Starts tasks together, and waits for all of them.
asyncio.run(main()) :: Starts everything. Once per program.
```

| Code | What it does |
|---|---|
| `await job()` | wait for this one |
| `await asyncio.gather(a(), b())` | a list of answers |
| `async with asyncio.timeout(5):` | not longer than this |
| `async for x in source:` | a loop that waits |
| `await asyncio.to_thread(f, x)` | slow ordinary code |

Lesson [[6.14|6.14]].

## Other things you may see

```values "Small ones"
import math
data = [3, 8, 5]
---
(n := len(data)) * 2 :: 6 :: `:=` gives a name to a value in the middle of an expression
n :: 3 :: and you can use it afterwards
[*data, 1] :: [3, 8, 5, 1] :: `*` unpacks
{**{"a": 1}, "b": 2} :: {'a': 1, 'b': 2} :: `**` unpacks a dictionary
(lambda x: x + 1)(4) :: 5 :: a function without a name
```
