---
title: How do I calculate the days between two dates?
summary: Subtract two `date` objects, and take `.days` of the result.
related: 7.2, how-to/show-the-date-and-time
source: GE093 | Python documentation | Python Software Foundation | library, datetime | https://docs.python.org/3/library/datetime.html#date-objects
---

## Short answer

```python "Days in between"
from datetime import date

start = date(2026, 12, 24)
end = date(2027, 3, 1)
print((end - start).days)
```
```output
67
```

If the second date is earlier, the number is negative. `abs(...)` makes it positive. For the days until something, use `date.today()` as the start.

## From text

```python "Dates that come as text"
from datetime import date, datetime

a = date.fromisoformat("2026-12-24")
b = datetime.strptime("1/3/2027", "%d/%m/%Y").date()
print((b - a).days)
```
```output
67
```

## Later or earlier

```values "Add and subtract"
from datetime import date, timedelta
day = date(2026, 12, 24)
---
str(day + timedelta(days=30)) :: '2027-01-23' :: 30 days later
str(day - timedelta(weeks=2)) :: '2026-12-10' :: two weeks before
```

There's no `timedelta(months=1)`, because months have different lengths. Lesson [[7.2|7.2]] tells you more.
