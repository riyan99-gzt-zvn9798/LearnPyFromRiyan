---
title: How do I show today's date and the time?
summary: Use `datetime.now()`, and write it the way you like with an f-string or `strftime`.
related: 7.2, 1.8, how-to/calculate-days-between-two-dates
source: GE093 | Python documentation | Python Software Foundation | library, datetime, strftime() and strptime() behavior | https://docs.python.org/3/library/datetime.html#strftime-and-strptime-behavior
---

## Short answer

```still "Now"
from datetime import date, datetime

print(date.today())                       # 2026-12-24
print(datetime.now().strftime("%H:%M"))   # 15:30
```

## In your own form

```values "With a fixed moment, so that you can compare"
from datetime import datetime
now = datetime(2026, 12, 24, 15, 5)
---
f"{now:%d/%m/%Y}" :: '24/12/2026' :: day, month, year
f"{now:%A %d %B}" :: 'Thursday 24 December' :: with names
f"{now:%H:%M}" :: '15:05' :: hours and minutes
now.isoformat(timespec="minutes") :: '2026-12-24T15:05' :: for files and other programs
f"{now:%Y-%m-%d_%H%M}" :: '2026-12-24_1505' :: safe in a file name
```

The names of days and months are in English. For another language, use a dictionary with your own names, or the package `babel`.

## Somewhere else in the world

`datetime.now(ZoneInfo("Asia/Tokyo"))`, after `from zoneinfo import ZoneInfo`. On Windows you may first have to install the package `tzdata`.
