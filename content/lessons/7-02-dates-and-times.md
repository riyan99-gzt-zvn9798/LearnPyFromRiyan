---
id: 7.2
title: Dates and times
summary: Calculate with days and hours, write dates in any form, and survive time zones.
before: classes and objects (lesson 5.1) and f-strings (lesson 1.8)
related: 4.7, 7.7, 9.9, how-to/calculate-days-between-two-dates
source: GE093 | Python documentation | Python Software Foundation | library, datetime and zoneinfo | https://docs.python.org/3/library/datetime.html
source: GE111 | Python 3 Module of the Week | Doug Hellmann | datetime, Date and Time Value Manipulation | https://pymotw.com/3/datetime/index.html
---

## What it is and when to use it

How many days until your birthday? What's the date in 30 days? When does a meeting at 15:00 in London start in Tokyo? With text and ordinary numbers, that's surprisingly hard: months have different lengths, there are leap years, and clocks change twice a year.

The module `datetime` knows all that. It has four types that you'll use:

- `date`: a day, such as 24 December 2026
- `time`: a time of day, without a date
- `datetime`: both together
- `timedelta`: a length of time, such as 3 days

## The syntax

```syntax
from datetime import date, datetime, timedelta

party = date(2026, 12, 31)
start = datetime(2026, 12, 31, 20, 30)
later = party + timedelta(days=30)
left = party - date.today()
---
date(2026, 12, 31) :: Year, month, day. The order never changes.
datetime(2026, 12, 31, 20, 30) :: And then hour, minute, and perhaps second.
timedelta(days=30) :: A length of time. It also takes `weeks`, `hours`, `minutes` and `seconds`.
date.today() :: Today. `datetime.now()` is this moment.
party - date.today() :: Two dates give a `timedelta`. Its `.days` is a number.
```

```values "What's in a date"
from datetime import date, datetime, timedelta
day = date(2026, 12, 24)
---
day.year, day.month, day.day :: (2026, 12, 24) :: its parts
day.weekday() :: 3 :: Monday is 0, so this is a Thursday
day.isoformat() :: '2026-12-24' :: the international way to write it
date.fromisoformat("2026-12-24") == day :: True :: and to read it
day.replace(day=1) :: datetime.date(2026, 12, 1) :: a copy with something changed
(date(2027, 1, 1) - day).days :: 8 :: days in between
timedelta(hours=25).total_seconds() :: 90000.0 :: a length in seconds
day < date(2027, 1, 1) :: True :: earlier is smaller
```

### Write and read other forms

```syntax
text = start.strftime("%d %B %Y, %H:%M")
start = datetime.strptime("31/12/2026", "%d/%m/%Y")
---
.strftime( :: From a date to text. The `f` is for format.
.strptime( :: From text to a date. The `p` is for parse. The pattern must fit exactly.
```

| Code | Means | Example |
|---|---|---|
| `%d` | day, two digits | `24` |
| `%m` | month as a number | `12` |
| `%B`, `%b` | name of the month | `December`, `Dec` |
| `%Y`, `%y` | year | `2026`, `26` |
| `%A`, `%a` | name of the day | `Thursday`, `Thu` |
| `%H`, `%M`, `%S` | hour, minute, second | `20`, `30`, `00` |

In an f-string, you can write them too: `f"{day:%d %B}"`.

### Time zones

```syntax
from zoneinfo import ZoneInfo

meeting = datetime(2026, 7, 1, 15, 0, tzinfo=ZoneInfo("Europe/London"))
meeting.astimezone(ZoneInfo("Asia/Tokyo"))
---
tzinfo=ZoneInfo("Europe/London") :: Says which clock you mean. The names are always continent and city.
.astimezone( :: The same moment, on another clock.
```

A `datetime` without a zone is called **naive**: it says 15:00, but not where. With a zone, it's **aware**.

## Examples

### How long until ...?

```python "Counting days"
from datetime import date, timedelta

today = date(2026, 12, 24)           # normally: date.today()
holiday = date(2027, 2, 13)

left = holiday - today
print(left.days, "days, so", left.days // 7, "weeks and", left.days % 7, "days")
print("Book before", holiday - timedelta(weeks=4))
print(f"It's on a {holiday:%A}")
```
```output
51 days, so 7 weeks and 2 days
Book before 2027-01-16
It's on a Saturday
```

### Read what people write

```python "Several forms"
from datetime import datetime

FORMS = ["%Y-%m-%d", "%d/%m/%Y", "%d %B %Y"]

def read_date(text):
    for form in FORMS:
        try:
            return datetime.strptime(text.strip(), form).date()
        except ValueError:
            continue
    raise ValueError(f"I don't know this kind of date: {text!r}")

for text in ["2026-03-04", "4/3/2026", "4 March 2026"]:
    print(read_date(text))
try:
    read_date("31/2/2026")
except ValueError as problem:
    print(problem)
```
```output
2026-03-04
2026-03-04
2026-03-04
I don't know this kind of date: '31/2/2026'
```

31 February doesn't exist, so Python refuses it. A regular expression would have let it through.

### Around the world

```python "One moment, three clocks"
from datetime import datetime
from zoneinfo import ZoneInfo

meeting = datetime(2026, 7, 1, 15, 0, tzinfo=ZoneInfo("Europe/London"))
for city in ["Europe/London", "America/New_York", "Asia/Tokyo"]:
    there = meeting.astimezone(ZoneInfo(city))
    print(f"{city:18} {there:%a %H:%M}")

winter = meeting.replace(month=12)
print(winter.astimezone(ZoneInfo("Asia/Tokyo")).strftime("%a %H:%M"))
```
```output
Europe/London      Wed 15:00
America/New_York   Wed 10:00
Asia/Tokyo         Wed 23:00
Wed 00:00
```

In winter it's an hour later in Tokyo, because the clocks change in London, and not in Japan. `ZoneInfo` knows when.

### A realistic one: working days

```python "When will it arrive?"
from datetime import date, timedelta

HOLIDAYS = {date(2026, 12, 25), date(2027, 1, 1)}

def add_working_days(start, days):
    day = start
    while days > 0:
        day += timedelta(days=1)
        if day.weekday() < 5 and day not in HOLIDAYS:
            days -= 1
    return day

ordered = date(2026, 12, 23)
for days in [1, 2, 5]:
    arrival = add_working_days(ordered, days)
    print(f"{days} working days: {arrival:%a %d %b}")
```
```output
1 working days: Thu 24 Dec
2 working days: Mon 28 Dec
5 working days: Thu 31 Dec
```

Walking day by day looks slow, but it's easy to check, and for a few hundred days it's fast enough.

> **Try this:** what should happen if you order on a Saturday? Try it with `days=0`.

## Common mistakes

### Day and month swapped

```python wrong "4 March or 3 April?"
from datetime import datetime

print(datetime.strptime("04/03/2026", "%m/%d/%Y").strftime("%d %B"))
```
```output
03 April
```

In the US, the month comes first, and in Europe the day. Python can't see which one is meant, and gives no error. Ask where the data comes from. For your own files, always write `2026-03-04`. That's clear everywhere, and it sorts correctly too.

### Comparing with and without a zone

```python wrong "Which 12 o'clock?"
from datetime import datetime, timezone

print(datetime(2026, 1, 1, 12) < datetime(2026, 1, 1, 12, tzinfo=timezone.utc))
```
```output
Traceback (most recent call last):
  File "main.py", line 3, in <module>
    print(datetime(2026, 1, 1, 12) < datetime(2026, 1, 1, 12, tzinfo=timezone.utc))
          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
TypeError: can't compare offset-naive and offset-aware datetimes
```

Python can't know which one is earlier. A good rule: inside your program and in files, use **UTC**, the world time without summer time: `datetime.now(timezone.utc)`. Change it to a local clock only when you show it.

### A month isn't a number of days

```python wrong "31 January plus a month?"
from datetime import date

day = date(2026, 1, 31)
print(day.replace(month=day.month + 1))
```
```output
Traceback (most recent call last):
  File "main.py", line 4, in <module>
    print(day.replace(month=day.month + 1))
          ~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^
ValueError: day 31 must be in range 1..28 for month 2 in year 2026
```

There's no 31 February. `timedelta` has no `months` for the same reason. You have to decide what you want: 30 days later, or the last day of February. `calendar.monthrange(2026, 2)[1]` gives the number of days in a month.

## Exercises

::: exercise weekday-name "Which day was it?"
Write `weekday_name(text)`. It gets a date such as `"2026-12-24"` and returns the name of the day: `"Thursday"`.

```starter
from datetime import date

def weekday_name(text):
    return text

print(weekday_name("2026-12-24"))
```
hint: `date.fromisoformat(text)` makes a date of it.
hint: `%A` gives the name of the day.
```solution
from datetime import date

def weekday_name(text):
    return date.fromisoformat(text).strftime("%A")

print(weekday_name("2026-12-24"))
```

```tests
# Christmas Eve 2026
assert weekday_name("2026-12-24") == "Thursday", f"I got {weekday_name('2026-12-24')!r}."
# The day people first walked on the moon
assert weekday_name("1969-07-20") == "Sunday", f"For 1969-07-20 I got {weekday_name('1969-07-20')!r}."
```
```wrong
from datetime import date

def weekday_name(text):
    names = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
    return names[date.fromisoformat(text).weekday()]
```
:::

::: exercise age "How old are you?"
Write `age(born, today)`. Both are dates. It returns the age in whole years. Someone born on 24 December 2000 turns 26 on 24 December 2026, and is still 25 the day before.

```starter
from datetime import date

def age(born, today):
    return today.year - born.year

print(age(date(2000, 12, 24), date(2026, 12, 23)))
```
hint: Take the difference in years, and subtract 1 if the birthday hasn't come yet this year.
hint: Compare tuples: `(today.month, today.day) < (born.month, born.day)`.
```solution
from datetime import date

def age(born, today):
    years = today.year - born.year
    if (today.month, today.day) < (born.month, born.day):
        years -= 1
    return years

print(age(date(2000, 12, 24), date(2026, 12, 23)))
```

```tests
# The day before, and the day itself
_b = date(2000, 12, 24)
assert age(_b, date(2026, 12, 23)) == 25, f"The day before the birthday I got {age(_b, date(2026, 12, 23))}."
assert age(_b, date(2026, 12, 24)) == 26, f"On the birthday I got {age(_b, date(2026, 12, 24))}."
# Born on 29 February
assert age(date(2004, 2, 29), date(2025, 2, 28)) == 20 and age(date(2004, 2, 29), date(2025, 3, 1)) == 21, "Someone born on 29 February should have a birthday too."
```
```wrong
from datetime import date

def age(born, today):
    return (today - born).days // 365
```
:::

::: exercise flight "How long is the flight?"
Write `flight_time(leaves, from_zone, arrives, to_zone)`. The times are texts such as `"2026-07-01 10:00"`, on the clock of the place itself. Return a `timedelta` with how long the flight takes.

```starter
from datetime import datetime
from zoneinfo import ZoneInfo

def flight_time(leaves, from_zone, arrives, to_zone):
    return datetime.fromisoformat(arrives) - datetime.fromisoformat(leaves)

print(flight_time("2026-07-01 10:00", "Europe/Paris", "2026-07-01 12:30", "America/New_York"))
```
hint: Give each time its zone: `datetime.fromisoformat(leaves).replace(tzinfo=ZoneInfo(from_zone))`.
hint: If both have a zone, you can simply subtract them.
```solution
from datetime import datetime
from zoneinfo import ZoneInfo

def flight_time(leaves, from_zone, arrives, to_zone):
    start = datetime.fromisoformat(leaves).replace(tzinfo=ZoneInfo(from_zone))
    end = datetime.fromisoformat(arrives).replace(tzinfo=ZoneInfo(to_zone))
    return end - start

print(flight_time("2026-07-01 10:00", "Europe/Paris", "2026-07-01 12:30", "America/New_York"))
```

```tests
from datetime import timedelta as _td
# Paris to New York
_got = flight_time("2026-07-01 10:00", "Europe/Paris", "2026-07-01 12:30", "America/New_York")
assert _got == _td(hours=8, minutes=30), f"I got {_got}."
# To the other side of the world, and the next day
_got = flight_time("2026-01-01 22:00", "Asia/Tokyo", "2026-01-01 14:30", "America/Los_Angeles")
assert _got == _td(hours=9, minutes=30), f"From Tokyo to Los Angeles I got {_got}."
```
```wrong
from datetime import datetime, timedelta

def flight_time(leaves, from_zone, arrives, to_zone):
    return datetime.fromisoformat(arrives) - datetime.fromisoformat(leaves) + timedelta(hours=6)
```
:::

## Quiz

```quiz
? What does this print?
| from datetime import date, timedelta
| print(date(2028, 2, 28) + timedelta(days=1))
+ `2028-02-29` :: 2028 is a leap year, and Python knows.
- `2028-03-01` :: That's right for most years, but not for this one.
- `2028-02-29 00:00:00` :: A `date` has no time.

? What's the difference between `strftime` and `strptime`?
- They do the same :: They go in opposite directions.
+ `strftime` makes text of a date, `strptime` makes a date of text :: f for format, p for parse.
- `strptime` is for times only :: Both work with dates and times.

? In what form do you save a moment in a file or a database?
- As `24/12/26 3:00 PM` :: Nobody knows where that is, and it doesn't sort.
+ In UTC, written as `2026-12-24T15:00:00+00:00` :: Clear for everyone, everywhere.
- As the local time, without a zone :: Twice a year, an hour doesn't exist, or exists twice.
```
