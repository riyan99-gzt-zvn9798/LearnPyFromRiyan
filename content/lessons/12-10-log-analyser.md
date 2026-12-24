---
id: 12.10
title: Log file analyser
summary: Find out from thousands of lines what's broken, what's slow, and who's trying to get in.
before: generators (lesson 6.2), regular expressions (lesson 7.1), dates (lesson 7.2) and collections (lesson 7.3)
related: 6.2, 7.1, 7.2, 7.3, 7.7, 8.5, 10.15
source: GE111 | Python Module of the Week | Doug Hellmann | re: Regular Expressions | https://pymotw.com/3/re/index.html
source: GE011 | Automate the Boring Stuff with Python, 3rd Edition | Al Sweigart | Chapter 9: Text Pattern Matching with Regular Expressions | https://automatetheboringstuff.com/3e/chapter9.html
---

## What you'll make

Every web server writes down each visit. After a week, you have a file with a million lines like this one:

```still "One line of a log"
203.0.113.7 - - [24/Dec/2026:10:00:05 +0000] "GET /shop?page=2 HTTP/1.1" 200 5120 0.041
```

Who, when, what they asked for, how it ended, how many bytes, and how many seconds it took. Nobody can read a million of those. Your program makes a page out of it: the most popular pages, the errors, the slowest pages, and visitors who behave strangely.

The file may be larger than your memory. So you go through it **line by line**, and only keep what you've counted.

## Step by step

### Step 1: from a line to a record

::: exercise log-parse "Take a line apart"
Write `parse(line)`. It returns a `Visit` with `ip` (text), `time` (a `datetime` with time zone), `method`, `path` (without what's behind the `?`), `status` (int) and `seconds` (float). If the line doesn't look like this, return `None`.

```starter
import re
from datetime import datetime
from typing import NamedTuple

class Visit(NamedTuple):
    ip: str
    time: datetime
    method: str
    path: str
    status: int
    seconds: float

LINE = '203.0.113.7 - - [24/Dec/2026:10:00:05 +0000] "GET /shop?page=2 HTTP/1.1" 200 5120 0.041'

def parse(line):
    return None

print(parse(LINE))
```
hint: Build the pattern with names: `(?P<ip>\S+) \S+ \S+ \[(?P<time>[^\]]+)\] "(?P<method>[A-Z]+) (?P<path>[^ ?"]+)...`
hint: Behind the path: `[^"]*" (?P<status>\d{3}) (?:\d+|-) (?P<seconds>\d+\.\d+)`. The number of bytes may also be a `-`.
hint: `datetime.strptime(text, "%d/%b/%Y:%H:%M:%S %z")`
```solution
import re
from datetime import datetime
from typing import NamedTuple

class Visit(NamedTuple):
    ip: str
    time: datetime
    method: str
    path: str
    status: int
    seconds: float

LINE = '203.0.113.7 - - [24/Dec/2026:10:00:05 +0000] "GET /shop?page=2 HTTP/1.1" 200 5120 0.041'

PATTERN = re.compile(r'(?P<ip>\S+) \S+ \S+ \[(?P<time>[^\]]+)\] "(?P<method>[A-Z]+) (?P<path>[^ ?"]+)[^"]*" (?P<status>\d{3}) (?:\d+|-) (?P<seconds>\d+\.\d+)')

def parse(line):
    found = PATTERN.fullmatch(line.strip())
    if not found:
        return None
    try:
        time = datetime.strptime(found["time"], "%d/%b/%Y:%H:%M:%S %z")
    except ValueError:
        return None
    return Visit(found["ip"], time, found["method"], found["path"], int(found["status"]), float(found["seconds"]))

print(parse(LINE))
```

```tests
from datetime import timezone as _tz, timedelta as _td
_v = parse(LINE)
# All the parts
assert _v is not None, "The example line gives None."
assert (_v.ip, _v.method, _v.path, _v.status, _v.seconds) == ("203.0.113.7", "GET", "/shop", 200, 0.041), f"I got {_v}."
assert _v.time == datetime(2026, 12, 24, 10, 0, 5, tzinfo=_tz.utc), f"The time is {_v.time!r}."
# A user name, no bytes, and a new line at the end
_v = parse('2001:db8::1 - ana [01/Jan/2027:00:00:00 +0100] "POST /login HTTP/1.1" 302 - 1.500\n')
assert _v and _v.ip == "2001:db8::1" and _v.status == 302 and _v.seconds == 1.5, f"For a line with a name and without bytes I got {_v}."
assert _v.time.utcoffset() == _td(hours=1)
# Other lines
for _x in ["", "hello", LINE.replace("GET ", ""), LINE.replace(" 0.041", ""), LINE.replace("24/Dec", "99/Dec")]:
    assert parse(_x) is None, f"This isn't a good line, but I got {parse(_x)}:\n{_x}"
```
```wrong
import re
from datetime import datetime
from typing import NamedTuple

class Visit(NamedTuple):
    ip: str
    time: datetime
    method: str
    path: str
    status: int
    seconds: float

LINE = '203.0.113.7 - - [24/Dec/2026:10:00:05 +0000] "GET /shop?page=2 HTTP/1.1" 200 5120 0.041'

def parse(line):
    parts = line.split()
    if len(parts) != 11:
        return None
    time = datetime.strptime(parts[3] + " " + parts[4], "[%d/%b/%Y:%H:%M:%S %z]")
    return Visit(parts[0], time, parts[5][1:], parts[6].split("?")[0], int(parts[8]), float(parts[10]))
```
:::

### Step 2: count while you read

::: exercise log-summary "One time through the file"
Write `summarise(visits)`. `visits` can be a generator: you can only go through it once. Return a dictionary with:

- `"count"`: the number of visits
- `"pages"`: a list with the 3 most visited paths, as `(path, count)`
- `"errors"`: a dictionary with, for each path that had a status of 500 or higher, how often
- `"slow"`: a list with the 3 paths with the highest average time, as `(path, average)`, highest first

```starter
from collections import Counter, defaultdict
from typing import NamedTuple

class Visit(NamedTuple):
    path: str
    status: int
    seconds: float

def summarise(visits):
    return {"count": len(visits)}

visits = [Visit("/", 200, 0.1), Visit("/shop", 500, 0.3), Visit("/", 200, 0.3)]
print(summarise(visits))
```
hint: A `Counter` for the pages, one for the errors, and a `defaultdict(float)` with the sum of the seconds.
hint: You only need one loop. Work out the averages after it.
```solution
from collections import Counter, defaultdict
from typing import NamedTuple

class Visit(NamedTuple):
    path: str
    status: int
    seconds: float

def summarise(visits):
    pages, errors, seconds = Counter(), Counter(), defaultdict(float)
    for visit in visits:
        pages[visit.path] += 1
        seconds[visit.path] += visit.seconds
        if visit.status >= 500:
            errors[visit.path] += 1
    averages = [(path, seconds[path] / count) for path, count in pages.items()]
    return {
        "count": pages.total(),
        "pages": pages.most_common(3),
        "errors": dict(errors),
        "slow": sorted(averages, key=lambda pair: -pair[1])[:3],
    }

visits = [Visit("/", 200, 0.1), Visit("/shop", 500, 0.3), Visit("/", 200, 0.3)]
print(summarise(visits))
```

```tests
_v = [Visit("/", 200, 0.1), Visit("/", 200, 0.3), Visit("/", 404, 0.2), Visit("/shop", 500, 0.5), Visit("/shop", 200, 1.5), Visit("/buy", 503, 0.4), Visit("/old", 404, 0.01)]
_s = summarise(_v)
# How many, and the most visited
assert _s["count"] == 7 and _s["pages"][:2] == [("/", 3), ("/shop", 2)] and len(_s["pages"]) == 3, f"I got {_s['count']} visits, and the pages {_s['pages']}."
# Errors: only from 500 up
assert _s["errors"] == {"/shop": 1, "/buy": 1}, f"The errors are {_s['errors']}. A 404 doesn't count here."
# The slowest
assert [_p for _p, _a in _s["slow"]] == ["/shop", "/buy", "/"], f"The slowest pages are {_s['slow']}."
assert abs(_s["slow"][0][1] - 1.0) < 1e-9 and abs(_s["slow"][2][1] - 0.2) < 1e-9, "Take the average time, and not the sum or the highest."
# A generator
assert summarise(_x for _x in _v) == _s, "With a generator, I get something else. You can only go through it once."
# Nothing
assert summarise([]) == {"count": 0, "pages": [], "errors": {}, "slow": []}, f"For an empty file I got {summarise([])}."
```
```wrong
from collections import Counter
from typing import NamedTuple

class Visit(NamedTuple):
    path: str
    status: int
    seconds: float

def summarise(visits):
    pages = Counter(v.path for v in visits)
    errors = Counter(v.path for v in visits if v.status >= 400)
    slow = {}
    for v in visits:
        slow[v.path] = max(slow.get(v.path, 0), v.seconds)
    return {"count": sum(pages.values()), "pages": pages.most_common(3), "errors": dict(errors), "slow": sorted(slow.items(), key=lambda p: -p[1])[:3]}
```
:::

### Step 3: who's trying to get in?

Someone who types a wrong password once is a person. Someone who does it five times in ten seconds is a program.

::: exercise log-guard "Too many in a short time"
Write the class `Guard(limit, seconds)`. For each failed attempt, you call `failed(ip, now)`, with the time in seconds. It returns `True` if this visitor has now had `limit` or more failures in the last `seconds` seconds, this one included. A failure that's exactly `seconds` ago doesn't count any more. The calls come in the order of time.

```starter
class Guard:
    def __init__(self, limit, seconds):
        self.limit, self.seconds = limit, seconds

    def failed(self, ip, now):
        return False

guard = Guard(limit=3, seconds=10)
print([guard.failed("a", now) for now in (0, 4, 8, 30)])
```
hint: Keep a `deque` of times for each visitor ([[8.5|lesson 8.5]]), in a `defaultdict(deque)`.
hint: Add the new time at the right, and take the old ones away at the left: `while times[0] <= now - self.seconds: times.popleft()`.
```solution
from collections import defaultdict, deque

class Guard:
    def __init__(self, limit, seconds):
        self.limit, self.seconds = limit, seconds
        self.times = defaultdict(deque)

    def failed(self, ip, now):
        times = self.times[ip]
        times.append(now)
        while times[0] <= now - self.seconds:
            times.popleft()
        return len(times) >= self.limit

guard = Guard(limit=3, seconds=10)
print([guard.failed("a", now) for now in (0, 4, 8, 30)])
```

```tests
# Three in ten seconds
_g = Guard(3, 10)
assert [_g.failed("a", _n) for _n in (0, 4, 8, 30)] == [False, False, True, False], "The third one within 10 seconds is too much. After a long pause, it's fine again."
# Exactly on the edge
_g = Guard(2, 10)
assert [_g.failed("a", _n) for _n in (0, 10, 19)] == [False, False, True], "A failure exactly 10 seconds ago doesn't count any more. One 9 seconds ago does."
# A moving window
_g = Guard(3, 10)
assert [_g.failed("a", _n) for _n in (8, 9, 11, 17, 19)] == [False, False, True, True, True], "The ten seconds move along with the time. They don't begin at 0, 10 and 20."
# Different visitors
_g = Guard(2, 10)
assert [_g.failed(_i, _n) for _n, _i in enumerate("abca")] == [False, False, False, True], "Each visitor has their own count."
# Old times are thrown away
_g = Guard(3, 10)
for _n in range(1000): _g.failed("a", _n * 20)
assert max((len(_x) for _v in vars(_g).values() if hasattr(_v, "values") for _x in _v.values() if hasattr(_x, "__len__")), default=0) < 5, "You keep all the old times. With a large file, your memory fills up."
```
```wrong
from collections import Counter

class Guard:
    def __init__(self, limit, seconds):
        self.limit, self.seconds = limit, seconds
        self.counts = Counter()

    def failed(self, ip, now):
        self.counts[ip, now // self.seconds] += 1
        return self.counts[ip, now // self.seconds] >= self.limit
```
:::

## The whole program

A small log to try it with:

```given access.log "A few minutes of visits"
203.0.113.7 - - [24/Dec/2026:10:00:01 +0000] "GET / HTTP/1.1" 200 5120 0.041
203.0.113.7 - - [24/Dec/2026:10:00:05 +0000] "GET /shop?page=2 HTTP/1.1" 200 8231 0.180
198.51.100.4 - - [24/Dec/2026:10:00:09 +0000] "GET /shop HTTP/1.1" 200 8204 0.172
192.0.2.66 - - [24/Dec/2026:10:00:10 +0000] "POST /login HTTP/1.1" 401 88 0.310
192.0.2.66 - - [24/Dec/2026:10:00:11 +0000] "POST /login HTTP/1.1" 401 88 0.305
192.0.2.66 - - [24/Dec/2026:10:00:12 +0000] "POST /login HTTP/1.1" 401 88 0.312
this line was cut off when the
198.51.100.4 - bo [24/Dec/2026:10:00:14 +0000] "POST /buy HTTP/1.1" 500 120 2.410
192.0.2.66 - - [24/Dec/2026:10:00:15 +0000] "POST /login HTTP/1.1" 401 88 0.299
198.51.100.4 - bo [24/Dec/2026:10:00:40 +0000] "POST /buy HTTP/1.1" 500 120 2.388
203.0.113.9 - - [24/Dec/2026:10:01:02 +0000] "GET / HTTP/1.1" 200 5120 0.039
203.0.113.9 - - [24/Dec/2026:10:01:20 +0000] "POST /login HTTP/1.1" 401 88 0.301
203.0.113.9 - ana [24/Dec/2026:10:01:41 +0000] "POST /login HTTP/1.1" 302 - 0.322
203.0.113.9 - ana [24/Dec/2026:10:01:44 +0000] "GET /shop HTTP/1.1" 200 8204 0.169
```

```python "analyse.py"
import re
from collections import Counter, defaultdict, deque
from datetime import datetime
from typing import NamedTuple

PATTERN = re.compile(r"""
    (?P<ip>\S+)\ \S+\ \S+\                                       # who
    \[(?P<time>[^\]]+)\]\                                        # when
    "(?P<method>[A-Z]+)\ (?P<path>[^ ?"]+)[^"]*"\                # what
    (?P<status>\d{3})\ (?:\d+|-)\ (?P<seconds>\d+\.\d+)          # how it ended
    """, re.VERBOSE)


class Visit(NamedTuple):
    ip: str
    time: datetime
    method: str
    path: str
    status: int
    seconds: float


def parse(line):
    """A Visit, or None if this isn't a good line."""
    found = PATTERN.fullmatch(line.strip())
    if not found:
        return None
    try:
        time = datetime.strptime(found["time"], "%d/%b/%Y:%H:%M:%S %z")
    except ValueError:
        return None
    return Visit(found["ip"], time, found["method"], found["path"], int(found["status"]), float(found["seconds"]))


class Guard:
    """Remembers who failed how often in the last `seconds` seconds."""

    def __init__(self, limit, seconds):
        self.limit, self.seconds = limit, seconds
        self.times = defaultdict(deque)

    def failed(self, ip, now):
        times = self.times[ip]
        times.append(now)
        while times[0] <= now - self.seconds:
            times.popleft()
        return len(times) >= self.limit


class Report:
    """Grows with each line. It never keeps the lines themselves."""

    def __init__(self):
        self.pages, self.errors, self.seconds = Counter(), Counter(), defaultdict(float)
        self.unreadable, self.suspects = 0, Counter()
        self.guard = Guard(limit=3, seconds=60)
        self.first = self.last = None

    def add(self, line):
        visit = parse(line)
        if visit is None:
            self.unreadable += bool(line.strip())
            return
        self.first, self.last = self.first or visit.time, visit.time
        self.pages[visit.path] += 1
        self.seconds[visit.path] += visit.seconds
        if visit.status >= 500:
            self.errors[visit.path] += 1
        if visit.status == 401 and self.guard.failed(visit.ip, visit.time.timestamp()):
            self.suspects[visit.ip] += 1

    def lines(self):
        yield f"{self.pages.total()} visits, from {self.first:%d %B %H:%M} to {self.last:%H:%M}"
        if self.unreadable:
            yield f"lines that couldn't be read: {self.unreadable}"
        yield "\npages"
        for path, count in self.pages.most_common(5):
            bar = "#" * round(20 * count / self.pages.most_common(1)[0][1])
            yield f"  {path:10} {count:4}  {self.seconds[path] / count:5.2f} s  {bar}"
        for title, counter in [("\nbroken", self.errors), ("\ntoo many wrong passwords", self.suspects)]:
            if counter:
                yield title
                yield from (f"  {name:14} {count} x" for name, count in counter.most_common())


report = Report()
with open("access.log", encoding="utf-8", errors="replace") as file:
    for line in file:
        report.add(line)
print("\n".join(report.lines()))
```
```output
13 visits, from 24 December 10:00 to 10:01
lines that couldn't be read: 1

pages
  /login        6   0.31 s  ####################
  /shop         3   0.17 s  ##########
  /             2   0.04 s  #######
  /buy          2   2.40 s  #######

broken
  /buy           2 x

too many wrong passwords
  192.0.2.66     2 x
```

In a second, you see that `/buy` is broken, and that someone at `192.0.2.66` is guessing passwords. Ana's one mistake isn't counted.

With `re.VERBOSE`, you can spread a pattern over several lines, with comments. A real space then needs a `\` in front of it.

## Go further

- Let people give the file name and the limits on the command line ([[4.12|lesson 4.12]]). Read `.gz` files as well: `gzip.open(path, "rt")` works like `open`.
- Let it follow the file while the server is running: at the end, wait a second, and try again.
- Count the visits per hour, and draw it with Matplotlib ([[9.10|lesson 9.10]]).
- `/product/17` and `/product/18` are the same page. Replace the numbers by `<n>` before you count.
- Make a file with a million lines, and find out how fast it is ([[7.11|lesson 7.11]]).
