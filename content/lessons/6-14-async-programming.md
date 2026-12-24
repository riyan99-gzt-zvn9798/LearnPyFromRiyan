---
id: 6.14
title: Async programming
summary: Let one program wait for many things at the same time, with `async` and `await`.
before: generators (lesson 6.2), context managers (lesson 6.7) and choosing a tool (lesson 6.12)
related: 5.12, 6.2, 6.7, 6.12, 6.13, 10.7
source: FA002 | FastAPI documentation | Sebastián Ramírez | Concurrency and async / await | https://fastapi.tiangolo.com/async/
source: GE093 | Python documentation | Python Software Foundation | How asyncio works | https://docs.python.org/3/howto/asyncio.html
source: GE093 | Python documentation | Python Software Foundation | library, asyncio, Coroutines and Tasks | https://docs.python.org/3/library/asyncio-task.html
---

## What it is and when to use it

With **async**, one program juggles many tasks that mostly wait. There are no helpers, as with threads. There's one worker, who puts a task aside when it has to wait, and goes on with another one.

The task itself says when that can happen. That's the word `await`: "I have to wait here, do something else in the meantime". In between two `await`s, nobody interrupts it. So the mistakes with shared data from [[6.13|the previous lesson]] are much rarer.

You'd use it for programs with a great many connections at once: a web server ([[10.7|FastAPI]] is built on it), a chat, a program that collects hundreds of pages. The libraries you use have to support it. For ten downloads with an ordinary library, threads are easier.

## The syntax

```syntax
import asyncio

async def cook(dish, minutes):
    await asyncio.sleep(minutes)
    return f"{dish} is ready"

async def main():
    plates = await asyncio.gather(cook("rice", 3), cook("egg", 2))
    print(plates)

asyncio.run(main())
---
async def cook(dish, minutes): :: A **coroutine function**. Calling it runs nothing yet, as with a generator.
await asyncio.sleep(minutes) :: Wait here, and let others go on. You can only write `await` inside an `async def`.
asyncio.gather( :: Starts all of these together, waits for all of them, and gives a list of the answers, in this order.
asyncio.run(main()) :: Starts the whole thing. You write this once, at the bottom of your program.
```

### A group of tasks

```syntax
async with asyncio.TaskGroup() as group:
    rice = group.create_task(cook("rice", 3))
    egg = group.create_task(cook("egg", 2))
print(rice.result())
---
async with :: A `with` that may wait at the start and at the end.
asyncio.TaskGroup() :: At the end of the block, all the tasks are ready. If one of them fails, the others are stopped.
group.create_task( :: Starts a task. It runs as soon as the main program waits for something.
rice.result() :: The answer of a task that's ready.
```

`TaskGroup` is the better choice when the tasks belong together. `gather` is shorter if you just want a list of answers.

### A time limit

```syntax
async with asyncio.timeout(5):
    plate = await cook("stew", 60)
---
asyncio.timeout(5) :: After 5 seconds, what's in the block is stopped, and you get a `TimeoutError`.
```

## See it happen

One worker makes tea and toast. The solid parts are work, and the dashed parts are waiting.

```picture "One worker, two tasks"
---
def at(until, line=""):
    pic = lanes({"tea": [(0, 1, "a", ""), (1, 5, "wait", "boiling"), (5, 6, "a", "")], "toast": [(1, 2, "b", ""), (2, 4, "wait", ""), (4, 5, "b", "")]}, until, unit=32)
    return pic + words(line, "now")
steps = [
    at(1, "tea: put the water on"),
    at(1.05, "tea: await boiling"),
    at(2, "toast: bread in the toaster"),
    at(4, "both are waiting"),
    at(5, "toast: butter it"),
    at(6, "tea: pour it"),
]
---
- The tea task begins, and the worker does the first part.
- Then it says `await`. The water needs time, so the worker is free.
- The toast task gets its turn. It also does something, and then waits.
- Now there's nothing to do, for either of them. Only here is the program really waiting.
- The toast is ready first, so that task goes on after its `await`.
- And then the tea. It took 6 seconds together. One after the other, it would have taken 10.
```

## Examples

### Two at the same time

```python "Who's ready first?"
import asyncio
import time

async def job(name, seconds):
    print(f"{name} starts")
    await asyncio.sleep(seconds)
    print(f"{name} is ready")
    return name.upper()

async def main():
    start = time.perf_counter()
    answers = await asyncio.gather(job("tea", 0.4), job("toast", 0.2))
    print(answers, f"{time.perf_counter() - start:.1f} s")

asyncio.run(main())
```
```output
tea starts
toast starts
toast is ready
tea is ready
['TEA', 'TOAST'] 0.4 s
```

Toast is ready first, but the answers come in the order in which you asked. And it took 0.4 seconds, not 0.6.

### One after the other is still possible

```python "await waits"
import asyncio
import time

async def ask(question):
    await asyncio.sleep(0.1)
    return len(question)

async def main():
    start = time.perf_counter()
    a = await ask("first")
    b = await ask("a second one")
    print(a, b, f"{time.perf_counter() - start:.1f} s")

    async with asyncio.TaskGroup() as group:
        tasks = [group.create_task(ask(text)) for text in ["x", "yy", "zzz"]]
    print([task.result() for task in tasks], f"{time.perf_counter() - start:.1f} s")

asyncio.run(main())
```
```output
5 12 0.2 s
[1, 2, 3] 0.3 s
```

Two `await`s below each other run one after the other. That's what you want if the second needs the answer of the first. The three tasks in the group run at the same time.

### Not longer than this

```python "A time limit, and a failure"
import asyncio

async def server(name, seconds):
    await asyncio.sleep(seconds)
    if name == "broken":
        raise ConnectionError(f"{name} doesn't answer")
    return f"hello from {name}"

async def ask(name, seconds):
    try:
        async with asyncio.timeout(0.3):
            return await server(name, seconds)
    except TimeoutError:
        return f"{name} is too slow"

async def main():
    print(await ask("fast", 0.1))
    print(await ask("slow", 5))

    answers = await asyncio.gather(ask("fast", 0.1), ask("broken", 0.1), return_exceptions=True)
    for answer in answers:
        print(type(answer).__name__, "-", answer)

asyncio.run(main())
```
```output
hello from fast
slow is too slow
str - hello from fast
ConnectionError - broken doesn't answer
```

With `return_exceptions=True`, an error comes back as an answer, instead of stopping everything.

### A realistic one: many pages, a few at a time

```python "Polite and quick"
import asyncio

SITE = {f"/page{n}": f"Title {n}" for n in range(1, 9)}
busy = most = 0

async def download(path):
    """Stands in for a real request, with a library such as httpx."""
    global busy, most
    busy += 1
    most = max(most, busy)
    await asyncio.sleep(0.05)
    busy -= 1
    return SITE.get(path)

async def get_title(path, limit):
    async with limit:
        title = await download(path)
    return path, title or "(not found)"

async def main():
    limit = asyncio.Semaphore(3)
    paths = [*SITE, "/oops"]
    async with asyncio.TaskGroup() as group:
        tasks = [group.create_task(get_title(path, limit)) for path in paths]
    for task in tasks[-3:]:
        print(*task.result())
    print("At most", most, "at the same time")

asyncio.run(main())
```
```output
/page7 Title 7
/page8 Title 8
/oops (not found)
At most 3 at the same time
```

A `Semaphore(3)` is a door that lets three through at a time. The site isn't flooded, and it's still nearly three times as fast.

`busy += 1` needs no lock here: there's no `await` in the middle of it, so nobody can come in between.

> **Try this:** let `download` fail for one page. What happens to the other tasks in the group? And with `gather`?

## Common mistakes

### Forgetting `await`

```python wrong "It never ran"
import asyncio

async def price():
    return 5

async def main():
    answer = price()
    print(type(answer).__name__)
    answer.close()                 # so that Python doesn't warn about it here

asyncio.run(main())
```
```output
coroutine
```

Without `await`, you hold a coroutine: the plan, not the answer. Python then warns "coroutine 'price' was never awaited". Write `answer = await price()`.

### Blocking everyone

```python wrong "Nobody else gets a turn"
import asyncio
import time

async def polite():
    await asyncio.sleep(0.1)
    print("polite is ready")

async def rude():
    time.sleep(0.3)               # the whole program stops here
    print("rude is ready")

async def main():
    start = time.perf_counter()
    await asyncio.gather(polite(), rude())
    print(f"{time.perf_counter() - start:.1f} s")

asyncio.run(main())
```
```output
rude is ready
polite is ready
0.3 s
```

There's one worker. If a task calls something slow without `await`, such as `time.sleep`, an ordinary download, or a long calculation, everything stands still. Use the async version (`await asyncio.sleep`), or send the slow work to a thread: `await asyncio.to_thread(slow_function, argument)`.

### `await` outside a coroutine

```python wrong "Not here"
import asyncio

def main():
    await asyncio.sleep(1)
```
```output
  File "main.py", line 4
SyntaxError: 'await' outside async function
```

`await` only works in an `async def`. And who calls an async function must `await` it, so that has to be async too. It spreads upwards through your program, all the way to `asyncio.run`. That's normal, but it's a reason to think about it before you begin.

### Losing a task

```still wrong "It may disappear"
asyncio.create_task(save(order))
```

If you don't keep the task, Python may throw it away halfway, and you never hear about an error. Use a `TaskGroup`, or keep the task and `await` it later.

## Exercises

::: exercise first-coroutine "Your first coroutine"
Write a coroutine `greet(name, seconds)`. It waits that many seconds, and returns `"Hello, Ana"` (with the right name).

```starter
import asyncio

def greet(name, seconds):
    return f"Hello, {name}"

print(greet("Ana", 0.1))
```
hint: `async def`, and `await asyncio.sleep(seconds)`.
hint: To see it work: `print(asyncio.run(greet("Ana", 0.1)))`.
```solution
import asyncio

async def greet(name, seconds):
    await asyncio.sleep(seconds)
    return f"Hello, {name}"

print(asyncio.run(greet("Ana", 0.1)))
```

```tests
import inspect as _i, time as _t
# It's a coroutine function
assert _i.iscoroutinefunction(greet), "Write async def greet(...)."
# It gives the greeting
assert asyncio.run(greet("Bo", 0)) == "Hello, Bo"
# Three of them wait at the same time
async def _three():
    return await asyncio.gather(*[greet(n, 0.2) for n in "abc"])
_start = _t.perf_counter()
assert asyncio.run(_three()) == ["Hello, a", "Hello, b", "Hello, c"]
_took = _t.perf_counter() - _start
assert 0.15 < _took < 0.5, f"Three greetings of 0.2 s together took {_took:.1f} s. Do you use await asyncio.sleep?"
```
```wrong
import asyncio
import time

async def greet(name, seconds):
    time.sleep(seconds)
    return f"Hello, {name}"
```
:::

::: exercise all-prices "All prices together"
`get_price(name)` asks a shop for a price, and that takes a moment. Write the coroutine `total(names)`, which asks for all the prices **at the same time** and returns the sum.

```starter
import asyncio

PRICES = {"tea": 2.5, "cake": 18, "pie": 12}

async def get_price(name):
    await asyncio.sleep(0.1)
    return PRICES[name]

async def total(names):
    result = 0
    for name in names:
        result += await get_price(name)
    return result

print(asyncio.run(total(["tea", "cake", "pie"])))
```
hint: `asyncio.gather(*[...])` takes a row of coroutines. The star unpacks the list.
hint: `prices = await asyncio.gather(*[get_price(name) for name in names])`
```solution
import asyncio

PRICES = {"tea": 2.5, "cake": 18, "pie": 12}

async def get_price(name):
    await asyncio.sleep(0.1)
    return PRICES[name]

async def total(names):
    prices = await asyncio.gather(*[get_price(name) for name in names])
    return sum(prices)

print(asyncio.run(total(["tea", "cake", "pie"])))
```

```tests
import time as _t
# The right sum
assert asyncio.run(total(["tea", "cake", "pie"])) == 32.5
assert asyncio.run(total([])) == 0, "For an empty list, the sum is 0."
# At the same time
_start = _t.perf_counter()
asyncio.run(total(["tea"] * 8))
_took = _t.perf_counter() - _start
assert _took < 0.5, f"Eight prices took {_took:.1f} s, so they were asked one by one."
```
```wrong
import asyncio

PRICES = {"tea": 2.5, "cake": 18, "pie": 12}

async def get_price(name):
    await asyncio.sleep(0.1)
    return PRICES[name]

async def total(names):
    return sum([await get_price(name) for name in names])
```
:::

::: exercise fallback "Too slow? Then the old answer"
Write the coroutine `with_fallback(work, limit, fallback)`. `work` is a coroutine that's already been made, such as `slow()`. Wait for it, but not longer than `limit` seconds. If it takes too long, or raises a `ConnectionError`, return `fallback`.

```starter
import asyncio

async def slow():
    await asyncio.sleep(2)
    return "new"

async def with_fallback(work, limit, fallback):
    return await work

print(asyncio.run(with_fallback(slow(), 5, "old")))
```
hint: `async with asyncio.timeout(limit):` and in it `return await work`.
hint: One `except` for two errors: `except (TimeoutError, ConnectionError):`.
```solution
import asyncio

async def slow():
    await asyncio.sleep(2)
    return "new"

async def with_fallback(work, limit, fallback):
    try:
        async with asyncio.timeout(limit):
            return await work
    except (TimeoutError, ConnectionError):
        return fallback

print(asyncio.run(with_fallback(slow(), 0.1, "old")))
```

```tests
async def _after(seconds, answer=None, error=None):
    await asyncio.sleep(seconds)
    if error:
        raise error
    return answer
# In time
assert asyncio.run(with_fallback(_after(0.01, "new"), 1, "old")) == "new"
# Too slow
try:
    _got = asyncio.run(with_fallback(_after(0.6, "new"), 0.1, "old"))
except TimeoutError:
    raise AssertionError("Catch the TimeoutError, and return the fallback.") from None
assert _got == "old", f"For work that takes too long I got {_got!r}."
# No connection
try:
    _got = asyncio.run(with_fallback(_after(0.01, error=ConnectionError("x")), 1, "old"))
except ConnectionError:
    raise AssertionError("A ConnectionError should give the fallback too.") from None
assert _got == "old"
# Other errors are passed on
try:
    asyncio.run(with_fallback(_after(0.01, error=KeyError("x")), 1, "old"))
except KeyError:
    pass
else:
    assert False, "Another error, such as a KeyError, shouldn't be hidden."
```
```wrong
import asyncio

async def with_fallback(work, limit, fallback):
    try:
        async with asyncio.timeout(limit):
            return await work
    except Exception:
        return fallback
```
:::

## Quiz

```quiz
? What does `await` do?
- It starts a new thread :: There's still only one worker.
+ It pauses this task until the answer is there, and lets others go on :: That's the whole trick.
- It makes the function faster :: The waiting takes just as long. Something else happens in the meantime.

? What does this print?
| import asyncio
|
| async def say(text):
|     print(text)
|
| async def main():
|     say("a")
|     await say("b")
|
| import warnings
| warnings.simplefilter("ignore")
| asyncio.run(main())
- `a` and then `b` :: The first call has no `await`, so it never runs.
+ `b` :: Only what you `await` (or make a task of) really runs.
- `b` and then `a` :: `a` is never printed.

? A coroutine makes a long calculation without any `await`. What happens to the other tasks?
- They go on :: They could only do that if this one paused.
+ They stand still until it's done :: One worker, and it's busy.
- They're stopped with an error :: They just have to wait.
```
