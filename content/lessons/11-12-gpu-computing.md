---
id: 11.12
title: GPU computing with PyOpenCL
summary: Let the graphics card do the same small calculation a million times at once.
before: NumPy (lessons 9.1 to 9.3) and measuring speed (lesson 7.11)
related: 6.13, 7.11, 9.1, 9.3
source: CL002 | PyOpenCl Documentation | Andreas Klöckner | the welcome page with its first example | https://documen.tician.de/pyopencl/
---

## What it is and when to use it

Your processor is like a few clever people, who can each do something different. A graphics card (GPU) is like thousands of simple people, who all do the *same* thing at the same moment, each with their own number. For drawing millions of dots that's ideal, and for a lot of other calculations as well.

You'd use it if you have to do **the same calculation for very many numbers**, and those calculations don't need each other's results: pictures, simulations, physics, cracking codes.

It doesn't help with small arrays, because bringing the data to the card and back takes time. It doesn't help either if each step depends on the previous one. So try NumPy first ([[7.11|lesson 7.11]]). That's fast enough more often than you'd think.

**OpenCL** works on cards of all makes: NVIDIA, AMD, Intel and Apple's older Macs. If you only have NVIDIA, look at `cupy` too. It's written exactly like NumPy. And for neural networks, PyTorch does all this for you.

## Set it up

```still "In your virtual environment"
python -m pip install pyopencl
```

You also need the driver of your graphics card. On Windows and most laptops, it's there already. This shows what it finds:

```still "What do I have?"
python -c "import pyopencl as cl; print([d.name for p in cl.get_platforms() for d in p.get_devices()])"
```

If it says `PLATFORM_NOT_FOUND_KHR`, there's no driver. On Linux, `python -m pip install "pyopencl[pocl]"` gives you one that uses the ordinary processor. You can learn with that, but it isn't faster.

A browser can't do this. We ran the examples on a laptop with Windows. The exercises run here.

## How it works

The part that runs on the card is called a **kernel**. You write it in a language that looks like C, as a text in your Python program. The kernel describes the work for *one* number. The card then runs it for all of them at the same time.

| In Python | What it is |
|---|---|
| `Context` | the card that you're going to use |
| `CommandQueue` | the list with work for the card |
| `Buffer` | a piece of memory **on the card** |
| `Program(...).build()` | translates your kernel for this card |
| `enqueue_copy` | brings the result back |

| In the kernel | What it means |
|---|---|
| `__kernel void name(...)` | a function that you can call from Python |
| `__global const float *a` | an array on the card, for reading only |
| `get_global_id(0)` | which number am I? 0, 1, 2, ... |

## Examples

### A million at once

```local squares.py "The first kernel"
import numpy as np
import pyopencl as cl

KERNEL = """
__kernel void work(__global const float *a, __global float *result) {
    int i = get_global_id(0);
    result[i] = sqrt(a[i]) * 2.0f + 1.0f;
}
"""

numbers = np.arange(1_000_000, dtype=np.float32)

context = cl.create_some_context(interactive=False)
queue = cl.CommandQueue(context)
program = cl.Program(context, KERNEL).build()

flags = cl.mem_flags
a = cl.Buffer(context, flags.READ_ONLY | flags.COPY_HOST_PTR, hostbuf=numbers)
result = cl.Buffer(context, flags.WRITE_ONLY, numbers.nbytes)

program.work(queue, numbers.shape, None, a, result)

answer = np.empty_like(numbers)
cl.enqueue_copy(queue, answer, result)

print(answer[:4].round(2), answer[-1].round())
print("the same as NumPy:", np.allclose(answer, np.sqrt(numbers) * 2 + 1))
```
```output
[1.   3.   3.83 4.46] 2001.0
the same as NumPy: True
```

There's no loop in the kernel. `numbers.shape` says how many workers there are, and each one asks for its own number `i`.

`program.work(...)` comes back right away: it only puts the work in the queue. `enqueue_copy` waits until it's done.

### A realistic one: the Mandelbrot set

For each dot of a picture, you repeat `z = z² + c` until `z` gets too large. How many rounds does it take? That gives the colour. A picture of 1200 by 800 is nearly a million dots, with up to 500 rounds each. And no dot needs another one.

```local mandelbrot.py "A picture from the graphics card"
import numpy as np
import pyopencl as cl
from PIL import Image

KERNEL = """
__kernel void mandelbrot(__global int *rounds, const int width, const int height, const int limit) {
    int x = get_global_id(0), y = get_global_id(1);
    float2 c = (float2)(-2.2f + 3.0f * x / width, -1.0f + 2.0f * y / height);
    float2 z = 0;
    int n = 0;
    while (n < limit && dot(z, z) < 4.0f) {
        z = (float2)(z.x * z.x - z.y * z.y, 2 * z.x * z.y) + c;
        n++;
    }
    rounds[y * width + x] = n;
}
"""


def mandelbrot(width, height, limit=500):
    context = cl.create_some_context(interactive=False)
    queue = cl.CommandQueue(context)
    program = cl.Program(context, KERNEL).build()
    rounds = np.empty((height, width), dtype=np.int32)
    buffer = cl.Buffer(context, cl.mem_flags.WRITE_ONLY, rounds.nbytes)
    program.mandelbrot(queue, (width, height), None, buffer, np.int32(width), np.int32(height), np.int32(limit))
    cl.enqueue_copy(queue, rounds, buffer)
    return rounds


rounds = mandelbrot(1200, 800)
light = (rounds / 500) ** 0.35
picture = np.stack([255 * light, 220 * light, 40 + 120 * light], axis=-1).astype(np.uint8)
picture[rounds == 500] = 0
Image.fromarray(picture).save("mandelbrot.png")
print(rounds.shape, "saved")
```
```output
(800, 1200) saved
```

```image gpu-mandelbrot.png "mandelbrot.png"
The well-known Mandelbrot shape: a large black heart with smaller circles on it, on dark blue, with a bright yellow edge that gets more and more detailed.
```

On our laptop, the calculation took about 15 thousandths of a second. The same thing with NumPy took 2 seconds. Here there are two numbers for each worker, `x` and `y`, because the shape is `(width, height)`.

Single numbers, such as `width`, you pass with their type: `np.int32(width)`. The card has to know exactly how many bytes it gets.

## Common mistakes

### The wrong type

NumPy normally makes numbers of 8 bytes (`float64`), and `float` in the kernel has 4. If they don't match, you don't get an error, but nonsense. So write `dtype=np.float32` for `float`, and `np.int32` for `int`.

### Sending data back and forth all the time

Bringing data to the card is slow. If you need several steps, leave the results in a `Buffer` on the card, and only bring the last one back.

### Two workers, one place

If all workers do `total[0] += a[i]`, they get in each other's way, as with threads ([[6.13|lesson 6.13]]). Give each one a place of its own, and add up afterwards.

### Measuring wrongly

`program.work(...)` doesn't wait. If you want to know how long it takes, call `queue.finish()` before you stop your stopwatch.

## Exercises

A kernel is a way of thinking: what does *one* worker do? You can practise that in Python. `run` calls your function for each worker.

::: exercise blur-kernel "A kernel that looks at its neighbours"
Write `blur(i, a, result)`, the work for one worker. It puts the average of `a[i]` and its two neighbours in `result[i]`. At the two ends, there's only one neighbour: take the average of two. A worker only writes in its own place. Don't use a loop over the whole array.

```starter
def run(kernel, count, *arrays):
    """What the card does, but one after the other."""
    for i in range(count):
        kernel(i, *arrays)

def blur(i, a, result):
    result[i] = a[i]

a = [0, 0, 9, 0, 0]
result = [0] * 5
run(blur, 5, a, result)
print(result)
```
hint: `max(0, i - 1)` and `min(len(a) - 1, i + 1)` are the first and last place that you need.
hint: A slice of three: `part = a[first:last + 1]`.
```solution
def run(kernel, count, *arrays):
    """What the card does, but one after the other."""
    for i in range(count):
        kernel(i, *arrays)

def blur(i, a, result):
    part = a[max(0, i - 1):i + 2]
    result[i] = sum(part) / len(part)

a = [0, 0, 9, 0, 0]
result = [0] * 5
run(blur, 5, a, result)
print(result)
```

```tests
def _go(a, order=None):
    _r = [None] * len(a)
    for _i in order or range(len(a)):
        _before = list(_r)
        blur(_i, a, _r)
        assert all(_r[_j] == _before[_j] for _j in range(len(a)) if _j != _i), f"Worker {_i} also wrote in the place of another worker."
    return _r
# In the middle
assert _go([0, 0, 9, 0, 0]) == [0, 3, 3, 3, 0], f"I got {_go([0, 0, 9, 0, 0])}."
# At the ends
assert _go([4, 8, 6]) == [6, 6, 7], f"For [4, 8, 6] I got {_go([4, 8, 6])}. The ends are the average of two numbers."
# The input stays the same
_a = [1, 2, 3]
_go(_a)
assert _a == [1, 2, 3], "The array a is only for reading."
# In any order
assert _go([5, 1, 7, 2], order=[2, 0, 3, 1]) == _go([5, 1, 7, 2]), "On a card, the workers run in any order. The result must be the same."
# One number
assert _go([5]) == [5]
```
```wrong
def run(kernel, count, *arrays):
    for i in range(count):
        kernel(i, *arrays)

def blur(i, a, result):
    result[i] = (a[i - 1] + a[i] + a[(i + 1) % len(a)]) / 3
```
:::

::: exercise add-in-pairs "Add up, without getting in each other's way"
How do thousands of workers add up one array? In rounds. In each round, worker `i` adds two neighbours: `a[2 * i] + a[2 * i + 1]`. Then there are half as many numbers left. Write `total(a)`, which returns `(sum, rounds)`. If there's an odd number, the last one goes to the next round as it is.

```starter
def total(a):
    return sum(a), 1

print(total([1, 2, 3, 4, 5]))
```
hint: One round: `[sum(a[i:i + 2]) for i in range(0, len(a), 2)]`. With an odd number, the last slice has one number.
hint: Go on while there's more than one number left.
```solution
def total(a):
    rounds = 0
    while len(a) > 1:
        a = [sum(a[i:i + 2]) for i in range(0, len(a), 2)]
        rounds += 1
    return (a[0] if a else 0), rounds

print(total([1, 2, 3, 4, 5]))
```

```tests
# A power of two
assert total([1, 2, 3, 4]) == (10, 2), f"For 4 numbers I got {total([1, 2, 3, 4])}. It takes 2 rounds."
# An odd number
assert total([1, 2, 3, 4, 5]) == (15, 3), f"For 5 numbers I got {total([1, 2, 3, 4, 5])}. It takes 3 rounds."
# Many numbers, few rounds
assert total(list(range(1000))) == (499500, 10), f"For 1000 numbers I got {total(list(range(1000)))}. It takes only 10 rounds."
# One, and none
assert total([7]) == (7, 0) and total([]) == (0, 0)
# The list stays the same
_a = [1, 2, 3]
total(_a)
assert _a == [1, 2, 3], "Your list has changed."
```
```wrong
def total(a):
    rounds = 0
    while len(a) > 1:
        a = [a[2 * i] + a[2 * i + 1] for i in range(len(a) // 2)]
        rounds += 1
    return (a[0] if a else 0), rounds
```
:::

## Where to go next

- `pyopencl.array` gives you arrays on the card that behave much like NumPy.
- In the [PyOpenCL documentation](https://documen.tician.de/pyopencl/) there are ready-made parts for sorting, adding up and random numbers.
- For a loop that's too slow in Python, try Numba first. It often needs just one line above your function.
