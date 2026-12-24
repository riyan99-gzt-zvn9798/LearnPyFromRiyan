---
id: 9.9
title: Dates in pandas
summary: Per day, per week, per month, and a moving average: data with a clock in it.
before: dates (lesson 7.2) and grouping (lesson 9.7)
related: 7.2, 9.5, 9.7, 9.10
source: GE099 | Python for Data Analysis, 3rd edition | Wes McKinney | chapter 11, Time Series | https://wesmckinney.com/book/time-series.html
source: PA003 | pandas documentation | the pandas development team | Time series / date functionality | https://pandas.pydata.org/docs/user_guide/timeseries.html
---

## What it is and when to use it

Sales per day, a temperature per minute, the price of a share. Much data has a moment to it. Then you get questions such as: what's the total per month? Is it going up? How does this week compare with last week? Is Monday always quiet?

pandas is very good at this. (It was first made for the financial world.) Once a column really holds dates, and not text, you can select by month, group by week, and smooth out the bumps.

## The syntax

```syntax
sales["day"] = pd.to_datetime(sales["day"])
sales = sales.set_index("day").sort_index()

sales.loc["2026-03"]
sales["total"].resample("MS").sum()
sales["total"].rolling(7).mean()
sales["total"].shift(1)
---
pd.to_datetime(sales["day"]) :: Makes real dates of texts.
set_index("day") :: The date becomes the label of the row. Then the rest is easy.
sales.loc["2026-03"] :: All of March. `loc["2026-03-01":"2026-03-07"]` is a week, with both ends included.
.resample("MS").sum() :: Group by month, and add up. It's `groupby` for time.
.rolling(7).mean() :: The average of the last 7 rows, for each row: a **moving average**.
.shift(1) :: Moves everything down one row. So next to today, you get yesterday.
```

### How large are the groups?

| Code | Per |
|---|---|
| `"D"` | day |
| `"W"` | week (until Sunday) |
| `"MS"` | month, with its first day as the label |
| `"QS"` | quarter |
| `"YS"` | year |
| `"h"`, `"15min"` | hour, quarter of an hour |

### Parts of a date

With `.dt` you get parts of a column of dates: `.dt.year`, `.dt.month`, `.dt.day_name()`, `.dt.hour`. For the index, leave out `.dt`: `sales.index.month`.

## Examples

### Per week and per month

```python "resample"
import pandas as pd

days = pd.date_range("2026-01-01", "2026-03-31", freq="D")
visitors = pd.Series(range(100, 100 + len(days)), index=days, name="visitors")

print(visitors.head(2))
print(visitors.resample("MS").agg(["sum", "mean", "max"]).round(1))
print("In the first week of March:", visitors.loc["2026-03-01":"2026-03-07"].sum())
```
```output
2026-01-01    100
2026-01-02    101
Freq: D, Name: visitors, dtype: int64
             sum   mean  max
2026-01-01  3565  115.0  130
2026-02-01  4046  144.5  158
2026-03-01  5394  174.0  189
In the first week of March: 1134
```

`date_range` makes a row of dates. That's useful for examples, and for finding days that are missing.

### Which day of the week?

```python "Is there a pattern?"
import pandas as pd

days = pd.date_range("2026-03-02", periods=28, freq="D")
visitors = pd.Series([50, 55, 60, 58, 90, 160, 140] * 4, index=days)

per_day = visitors.groupby(visitors.index.day_name()).mean()
print(per_day.reindex(["Monday", "Friday", "Saturday", "Sunday"]))

weekend = visitors.index.dayofweek >= 5
print("weekend:", visitors[weekend].mean(), "- other days:", round(visitors[~weekend].mean(), 1))
```
```output
Monday       50.0
Friday       90.0
Saturday    160.0
Sunday      140.0
dtype: float64
weekend: 150.0 - other days: 62.6
```

### Changes and moving averages

```python "Smooth out the bumps"
import pandas as pd

sales = pd.DataFrame(
    {"total": [10, 12, 11, 30, 12, 13, 14, 15]},
    index=pd.date_range("2026-05-01", periods=8, freq="D"),
)
sales["yesterday"] = sales["total"].shift(1)
sales["change"] = sales["total"].diff()
sales["percent"] = (sales["total"].pct_change() * 100).round(0)
sales["average3"] = sales["total"].rolling(3).mean().round(1)
print(sales.to_string())
```
```output
            total  yesterday  change  percent  average3
2026-05-01     10        NaN     NaN      NaN       NaN
2026-05-02     12       10.0     2.0     20.0       NaN
2026-05-03     11       12.0    -1.0     -8.0      11.0
2026-05-04     30       11.0    19.0    173.0      17.7
2026-05-05     12       30.0   -18.0    -60.0      17.7
2026-05-06     13       12.0     1.0      8.0      18.3
2026-05-07     14       13.0     1.0      8.0      13.0
2026-05-08     15       14.0     1.0      7.0      14.0
```

The first rows have no yesterday, and no three days to take an average of, so they're `NaN`. The moving average shows the trend better than the loose days, but one odd day (30) pulls it up for three days. `rolling(3).median()` doesn't mind that so much.

### A realistic one: holes in the data

```given meter.csv "A sensor that sometimes sleeps"
time,degrees
2026-06-01 10:00,20.1
2026-06-01 10:10,20.4
2026-06-01 10:20,20.8
2026-06-01 10:50,21.9
2026-06-01 11:00,22.0
2026-06-01 11:10,35.0
2026-06-01 11:20,22.3
```

```python "Find them, mark them, fill them"
import pandas as pd

raw = pd.read_csv("meter.csv", parse_dates=["time"], index_col="time")["degrees"]

regular = raw.resample("10min").mean()
print("missing:", [f"{moment:%H:%M}" for moment in regular.index[regular.isna()]])

jump = (regular - regular.rolling(5, center=True, min_periods=1).median()).abs() > 5
print("suspicious:", [f"{moment:%H:%M}" for moment in regular.index[jump]])

clean = regular.mask(jump).interpolate(limit=2).round(1)
print(clean.tolist())
print(clean.resample("h").agg(["min", "max", "mean"]).round(1))
```
```output
missing: ['10:30', '10:40']
suspicious: ['11:10']
[20.1, 20.4, 20.8, 21.2, 21.5, 21.9, 22.0, 22.2, 22.3]
                      min   max  mean
time                                 
2026-06-01 10:00:00  20.1  21.9  21.0
2026-06-01 11:00:00  22.0  22.3  22.2
```

First everything is put on a regular clock, so that the holes become visible. The 35.0 is far from the median of its neighbours, so it's probably a mistake. `mask` makes it `NaN`, and `interpolate` fills short holes with values in between. With `limit=2`, long ones stay empty: we don't know what happened then.

> **Try this:** what happens with `limit=1`?

## Common mistakes

### Dates that are still text

```python wrong "Alphabetical order"
import pandas as pd

sales = pd.DataFrame({"day": ["9/1/2026", "10/1/2026", "1/2/2026"], "total": [1, 2, 3]})
print(sales.sort_values("day")["day"].tolist())
```
```output
['1/2/2026', '10/1/2026', '9/1/2026']
```

As text, "9/1" comes after "10/1". Make dates of them, and say what comes first:

```python fixed "Real dates"
import pandas as pd

sales = pd.DataFrame({"day": ["9/1/2026", "10/1/2026", "1/2/2026"], "total": [1, 2, 3]})
sales["day"] = pd.to_datetime(sales["day"], format="%d/%m/%Y")
print(sales.sort_values("day")["day"].dt.strftime("%d %b").tolist())
```
```output
['09 Jan', '10 Jan', '01 Feb']
```

### `rolling` counts rows, not days

`rolling(7)` takes the last 7 **rows**. If days are missing, that's more than a week. Resample first, or write `rolling("7D")`: then it looks at the dates.

### Half a month

The last month in your data is often not finished. Its total is low, and a chart then shows a terrible drop that isn't there. Leave out the unfinished one, or say so.

## Exercises

::: exercise monthly-total "Total per month"
Write `per_month(table)`. The table has the columns `day` (texts such as `2026-01-31`) and `amount`, in any order. Return a dictionary such as `{"2026-01": 30, "2026-02": 0, "2026-03": 5}`, also for months in between without any rows.

```starter
import pandas as pd

def per_month(table):
    return {}

table = pd.DataFrame({"day": ["2026-03-02", "2026-01-05", "2026-01-31"], "amount": [5, 10, 20]})
print(per_month(table))
```
hint: Make dates of `day`, use them as the index, and `resample("MS")`. That also gives the months in between.
hint: `f"{month:%Y-%m}"` makes the text for the key.
```solution
import pandas as pd

def per_month(table):
    amounts = table.set_index(pd.to_datetime(table["day"]))["amount"]
    return {f"{month:%Y-%m}": int(total) for month, total in amounts.resample("MS").sum().items()}

table = pd.DataFrame({"day": ["2026-03-02", "2026-01-05", "2026-01-31"], "amount": [5, 10, 20]})
print(per_month(table))
```

```tests
_t = pd.DataFrame({"day": ["2026-03-02", "2026-01-05", "2026-01-31"], "amount": [5, 10, 20]})
# Three months, with February in between
assert per_month(_t) == {"2026-01": 30, "2026-02": 0, "2026-03": 5}, f"I got {per_month(_t)}."
# Two different years
assert per_month(pd.DataFrame({"day": ["2025-12-31", "2026-01-01"], "amount": [1, 2]})) == {"2025-12": 1, "2026-01": 2}
```
```wrong
import pandas as pd

def per_month(table):
    months = table["day"].str[:7]
    return {month: int(total) for month, total in table.groupby(months)["amount"].sum().items()}
```
:::

::: exercise best-weekday "The best day of the week"
Write `best_weekday(sales)`. `sales` is a Series with dates as its index. Return the name of the day of the week with the highest **average**.

```starter
import pandas as pd

def best_weekday(sales):
    return sales.idxmax().day_name()

days = pd.date_range("2026-03-02", periods=14, freq="D")
print(best_weekday(pd.Series([1, 2, 3, 4, 9, 6, 5, 1, 2, 3, 4, 9, 6, 5], index=days)))
```
hint: `sales.groupby(sales.index.day_name()).mean()`
hint: `idxmax()` gives the label of the highest value.
```solution
import pandas as pd

def best_weekday(sales):
    return sales.groupby(sales.index.day_name()).mean().idxmax()

days = pd.date_range("2026-03-02", periods=14, freq="D")
print(best_weekday(pd.Series([1, 2, 3, 4, 9, 6, 5, 1, 2, 3, 4, 9, 6, 5], index=days)))
```

```tests
_d = pd.date_range("2026-03-02", periods=14, freq="D")
# A regular pattern
assert best_weekday(pd.Series([1, 2, 3, 4, 9, 6, 5] * 2, index=_d)) == "Friday"
# One very good Monday isn't enough
assert best_weekday(pd.Series([30, 20, 1, 1, 1, 1, 1, 0, 20, 1, 1, 1, 1, 1], index=_d)) == "Tuesday", f"I got {best_weekday(pd.Series([30, 20, 1, 1, 1, 1, 1, 0, 20, 1, 1, 1, 1, 1], index=_d))}. Look at the average."
# The average, not the total
_e = pd.date_range("2026-03-02", periods=8, freq="D")
assert best_weekday(pd.Series([4, 6, 1, 1, 1, 1, 1, 4], index=_e)) == "Tuesday", "There are two Mondays here, so the total isn't fair."
```
```wrong
import pandas as pd

def best_weekday(sales):
    return sales.groupby(sales.index.day_name()).sum().idxmax()
```
:::

::: exercise find-gaps "Which days are missing?"
Write `missing_days(dates)`. It gets a list of texts such as `"2026-05-01"`, and returns a list of the days that are missing between the first and the last, in the same form.

```starter
import pandas as pd

def missing_days(dates):
    return []

print(missing_days(["2026-05-01", "2026-05-04", "2026-05-03"]))
```
hint: `pd.date_range(first, last)` gives all the days.
hint: `all_days.difference(known)` gives what's in the first and not in the second.
```solution
import pandas as pd

def missing_days(dates):
    known = pd.to_datetime(dates)
    everything = pd.date_range(known.min(), known.max())
    return [f"{day:%Y-%m-%d}" for day in everything.difference(known)]

print(missing_days(["2026-05-01", "2026-05-04", "2026-05-03"]))
```

```tests
# One day is missing
assert missing_days(["2026-05-01", "2026-05-04", "2026-05-03"]) == ["2026-05-02"], f"I got {missing_days(['2026-05-01', '2026-05-04', '2026-05-03'])}."
# Across the end of a month
assert missing_days(["2026-02-27", "2026-03-02"]) == ["2026-02-28", "2026-03-01"]
# Nothing is missing
assert missing_days(["2026-05-01", "2026-05-02"]) == [] and missing_days(["2026-05-01"]) == []
```
```wrong
import pandas as pd

def missing_days(dates):
    return [f"2026-05-{day:02}" for day in range(1, 5) if f"2026-05-{day:02}" not in dates]
```
:::

## Quiz

```quiz
? What does `sales.resample("W").sum()` give?
- The total of the last week :: It gives all the weeks.
+ One total for each week :: It's `groupby`, but for time.
- Seven totals, one for each day of the week :: For that, you group by `day_name()`.

? What's a moving average good for?
- Predicting the future exactly :: Nothing can do that.
+ Seeing the trend through the bumps :: Each point is the average of the last few.
- Making the data smaller :: There are just as many points.

? Your chart shows that sales collapsed this month. It's the 5th today. What's going on?
- Call the director :: Not yet.
+ The month has only just begun :: Compare with the first 5 days of other months, or leave it out.
- The dates are text :: Then the chart would look different.
```
