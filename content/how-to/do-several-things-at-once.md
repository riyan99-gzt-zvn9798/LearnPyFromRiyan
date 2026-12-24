---
title: How do I do several slow things at the same time?
summary: For downloads and other waiting, use `ThreadPoolExecutor().map(...)`. For heavy calculations, `ProcessPoolExecutor`.
related: 6.12, 6.13, 6.14
source: GE093 | Python documentation | Python Software Foundation | library, concurrent.futures | https://docs.python.org/3/library/concurrent.futures.html
---

## Short answer

Run this on your own computer. A browser can't start threads.

```local together.py "Eight at once"
import time
from concurrent.futures import ThreadPoolExecutor


def download(number):
    time.sleep(0.5)                  # your slow function
    return f"file {number}"


if __name__ == "__main__":
    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=8) as pool:
        files = list(pool.map(download, range(8)))
    print(files[0], "to", files[-1])
    print(f"{time.perf_counter() - start:.1f} seconds instead of 4")
```
```output
file 0 to file 7
0.5 seconds instead of 4
```

`map` gives the results in the order of the list, and raises the error if one of them failed.

## Threads or processes?

- It's **waiting**, for a website, a disk or a database: threads.
- It's **calculating**: use `ProcessPoolExecutor` instead. The rest of the code stays the same, but the `if __name__ == "__main__":` is then required.

Let the function *return* something. Don't let it change a shared list or counter. Lesson [[6.13|6.13]] shows what can go wrong.
