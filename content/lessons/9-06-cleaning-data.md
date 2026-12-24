---
id: 9.6
title: Cleaning data
summary: Find what's missing, wrong or double, and decide what to do about it.
before: loading and selecting data (lesson 9.5)
related: 4.1, 7.1, 9.5, 9.7, 9.15
source: GE099 | Python for Data Analysis, 3rd edition | Wes McKinney | chapter 7, Data Cleaning and Preparation | https://wesmckinney.com/book/data-cleaning.html
source: PA003 | pandas documentation | the pandas development team | Working with missing data | https://pandas.pydata.org/docs/user_guide/missing_data.html
---

## What it is and when to use it

Real data is a mess. Empty cells, "N/A", 31-02-2025, prices with a euro sign, the same customer three times with three spellings. People who work with data say that cleaning takes more time than everything else together.

It's also where the decisions are made that nobody sees. Do you throw away a row with something missing, or fill it in? Both change your results. So write down what you did, and count how many rows it was about.

The steps are nearly always the same:

1. Look: which types, what's missing, what's impossible?
2. Make the types right: numbers, dates, text.
3. Bring spellings to one form.
4. Deal with doubles.
5. Deal with what's missing.
6. Check.

## The syntax

### What's missing?

| Code | What it does |
|---|---|
| `df.isna().sum()` | how many are missing, per column |
| `df.dropna(subset=["price"])` | throw away rows without a price |
| `df["price"].fillna(0)` | fill in a value |
| `df["temp"].interpolate()` | fill in between neighbours |
| `df["city"].ffill()` | repeat the last known value |

A missing value is shown as `NaN`, or `NaT` for a date.

### Types, texts and doubles

```syntax
df["price"] = pd.to_numeric(df["price"], errors="coerce")
df["day"] = pd.to_datetime(df["day"], errors="coerce")
df["city"] = df["city"].str.strip().str.lower().replace({"nyc": "new york"})
df = df.drop_duplicates(subset=["email"], keep="last")
---
pd.to_numeric( :: Makes numbers of texts.
errors="coerce" :: What isn't a number becomes `NaN`, instead of an error. Count afterwards how many there are.
pd.to_datetime( :: The same, for dates. With `format="%d/%m/%Y"` you say what they look like.
.replace({"nyc": "new york"}) :: Replaces whole values, by means of a dictionary.
drop_duplicates(subset=["email"], keep="last") :: Keeps one row for each address: the last one.
```

## Examples

```given signups.csv "The file signups.csv"
name,email,age,city,joined
Ana,ana@example.com,31,Oslo,2026-01-05
Bo,BO@example.com,not given,lima,2026-01-07
Cleo,cleo@example.com,28, Oslo ,07/01/2026
Bo,bo@example.com,44,Lima,2026-02-01
Dee,,230,OSLO,2026-02-30
Eli,eli@example.com,19,,2026-02-11
```

### Look first

```python "What's wrong here?"
import pandas as pd

people = pd.read_csv("signups.csv")
print(people.isna().sum())
print(people["age"].tolist())
print(people["city"].unique().tolist())
```
```output
name      0
email     1
age       0
city      1
joined    0
dtype: int64
['31', 'not given', '28', '44', '230', '19']
['Oslo', 'lima', ' Oslo ', 'Lima', 'OSLO', nan]
```

There are at least six problems in six rows. Did you see them all?

### Types

```python "Numbers and dates"
import pandas as pd

people = pd.read_csv("signups.csv")

age = pd.to_numeric(people["age"], errors="coerce")
print("not a number:", people.loc[age.isna(), "age"].tolist())
age = age.where(age.between(0, 120))
print(age.tolist())

joined = pd.to_datetime(people["joined"], format="%Y-%m-%d", errors="coerce")
print("not a date:", people.loc[joined.isna(), "joined"].tolist())
```
```output
not a number: ['not given']
[31.0, nan, 28.0, 44.0, nan, 19.0]
not a date: ['07/01/2026', '2026-02-30']
```

Always show what `coerce` threw away. Here, `230` was a number, but not an age. `where` keeps what fits the condition, and makes the rest `NaN`. And with 07/01/2026, you have to find out: is it January or July?

### Fill in, or leave out?

```python "Three choices, three averages"
import pandas as pd

heat = pd.Series([12.0, None, 16.0, None, None, 22.0], name="temperature")

print("left out:", heat.mean().round(2))
print("with zeros:", heat.fillna(0).mean().round(2))
filled = heat.interpolate()
print("in between:", filled.mean().round(2), filled.tolist())
```
```output
left out: 16.67
with zeros: 8.33
in between: 17.0 [12.0, 14.0, 16.0, 18.0, 20.0, 22.0]
```

Filling in zeros makes it freezing cold. For a temperature, a value in between is reasonable. For the number of children in a family, it isn't. There's no best choice, only one that fits your question.

### A realistic one: the whole cleaning

```python "From raw to usable, with a report"
import pandas as pd

def clean(raw):
    data = raw.copy()
    report = {"rows": len(data)}

    data["email"] = data["email"].str.strip().str.lower()
    data["city"] = data["city"].str.strip().str.title()

    age = pd.to_numeric(data["age"], errors="coerce")
    data["age"] = age.where(age.between(0, 120))

    first = pd.to_datetime(data["joined"], format="%Y-%m-%d", errors="coerce")
    second = pd.to_datetime(data["joined"], format="%d/%m/%Y", errors="coerce")
    data["joined"] = first.fillna(second)
    report["unreadable dates"] = int(data["joined"].isna().sum())

    report["without email"] = int(data["email"].isna().sum())
    data = data.dropna(subset=["email"])

    before = len(data)
    data = data.sort_values("joined").drop_duplicates(subset="email", keep="last")
    report["doubles"] = before - len(data)
    report["left"] = len(data)
    return data.sort_index(), report

people, report = clean(pd.read_csv("signups.csv"))
print(people.to_string())
print(report)
```
```output
   name             email   age  city     joined
0   Ana   ana@example.com  31.0  Oslo 2026-01-05
2  Cleo  cleo@example.com  28.0  Oslo 2026-01-07
3    Bo    bo@example.com  44.0  Lima 2026-02-01
5   Eli   eli@example.com  19.0   NaN 2026-02-11
{'rows': 6, 'unreadable dates': 1, 'without email': 1, 'doubles': 1, 'left': 4}
```

Everything is in a function. If new data comes next month, you run it again. The original file is never changed. And the report tells you, and others, what was left out. If suddenly half of the rows are gone, you'll notice.

> **Try this:** Eli has no city. Would you leave it empty, throw the row away, or fill in "Unknown"? What does it depend on?

## Common mistakes

### Comparing with NaN

```python wrong "Never equal"
import pandas as pd

ages = pd.Series([31, None, 28])
print((ages == None).sum(), "missing?")
print(ages.isna().sum(), "missing!")
```
```output
0 missing?
1 missing!
```

`NaN` isn't equal to anything, not even to itself. Use `isna()` and `notna()`.

### Throwing away too much

```python wrong "Nearly everything is gone"
import pandas as pd

people = pd.read_csv("signups.csv", na_values=["not given"])
print(len(people), "->", len(people.dropna()))
```
```output
6 -> 3
```

`dropna()` removes every row in which *anything* is missing. Say which columns matter to you: `dropna(subset=["email"])`.

### A number that isn't one

Postcodes, phone numbers and product codes look like numbers. `01234` then becomes `1234`. Read them as text: `pd.read_csv(..., dtype={"postcode": str})`.

### Cleaning by hand in Excel

Next month you'll have to do it all over again, and you won't remember what you did. Write it in code, and leave the original as it was.

## Exercises

::: exercise count-missing "Where's something missing?"
Write `missing_report(table)`. It returns a dictionary with only the columns in which something is missing, and the **percentage** that's missing, rounded to a whole number.

```starter
import pandas as pd

def missing_report(table):
    return {}

table = pd.DataFrame({"name": ["Ana", "Bo", "Cleo"], "age": [31, None, None], "city": ["Oslo", None, "Lima"]})
print(missing_report(table))
```
hint: `table.isna().mean()` gives the part that's missing for each column: 0.5 is half.
hint: Loop over `.items()`, and keep what's above 0.
```solution
import pandas as pd

def missing_report(table):
    parts = table.isna().mean()
    return {column: round(part * 100) for column, part in parts.items() if part > 0}

table = pd.DataFrame({"name": ["Ana", "Bo", "Cleo"], "age": [31, None, None], "city": ["Oslo", None, "Lima"]})
print(missing_report(table))
```

```tests
_t = pd.DataFrame({"name": ["Ana", "Bo", "Cleo"], "age": [31, None, None], "city": ["Oslo", None, "Lima"]})
# Two columns
assert missing_report(_t) == {"age": 67, "city": 33}, f"I got {missing_report(_t)}."
# Nothing missing
assert missing_report(pd.DataFrame({"a": [1, 2]})) == {}, "A complete table should give an empty dictionary."
```
```wrong
import pandas as pd

def missing_report(table):
    return {column: int(count) for column, count in table.isna().sum().items() if count > 0}
```
:::

::: exercise clean-prices "Prices from people"
Write `clean_prices(series)`. The texts look like `"€ 12,50"`, `"3.20"`, `"free"` and `" 7 "`. Return a Series with numbers. `"free"` becomes 0, and everything else that isn't a number becomes `NaN`.

```starter
import pandas as pd

def clean_prices(series):
    return pd.to_numeric(series, errors="coerce")

print(clean_prices(pd.Series(["€ 12,50", "3.20", "free", " 7 ", "ask"])).tolist())
```
hint: Take the `€` away and change the comma: `.str.replace("€", "").str.replace(",", ".")`. Then `.str.strip()`.
hint: Replace `"free"` with `"0"` before you make numbers of them.
```solution
import pandas as pd

def clean_prices(series):
    text = series.str.lower().str.replace("€", "").str.replace(",", ".").str.strip()
    return pd.to_numeric(text.replace({"free": "0"}), errors="coerce")

print(clean_prices(pd.Series(["€ 12,50", "3.20", "free", " 7 ", "ask"])).tolist())
```

```tests
_got = clean_prices(pd.Series(["€ 12,50", "3.20", "free", " 7 ", "ask"]))
# Numbers
assert _got.tolist()[:4] == [12.5, 3.2, 0, 7], f"I got {_got.tolist()}."
# Unknown stays unknown
assert pd.isna(_got[4]), "'ask' isn't a price, so it should be NaN."
# Capitals don't matter
assert clean_prices(pd.Series(["Free", "€1"])).tolist() == [0, 1], "'Free' with a capital is free as well."
```
```wrong
import pandas as pd

def clean_prices(series):
    text = series.str.replace("€", "").str.replace(",", ".").str.strip()
    return pd.to_numeric(text, errors="coerce").fillna(0)
```
:::

::: exercise latest-only "Only the latest"
A table has the columns `product`, `day` (a text such as `2026-12-24`) and `price`. There are several rows for some products. Write `latest_prices(table)`, which returns a dictionary with the most recent price for each product.

```starter
import pandas as pd

def latest_prices(table):
    return dict(zip(table["product"], table["price"]))

table = pd.DataFrame({"product": ["tea", "pie", "tea"], "day": ["2026-03-01", "2026-01-01", "2026-02-01"], "price": [2.8, 12, 2.5]})
print(latest_prices(table))
```
hint: Sort by day first. Dates written like this sort correctly as text.
hint: Then `drop_duplicates(subset="product", keep="last")`.
```solution
import pandas as pd

def latest_prices(table):
    latest = table.sort_values("day").drop_duplicates(subset="product", keep="last")
    return dict(zip(latest["product"], latest["price"]))

table = pd.DataFrame({"product": ["tea", "pie", "tea"], "day": ["2026-03-01", "2026-01-01", "2026-02-01"], "price": [2.8, 12, 2.5]})
print(latest_prices(table))
```

```tests
_t = pd.DataFrame({"product": ["tea", "pie", "tea"], "day": ["2026-03-01", "2026-01-01", "2026-02-01"], "price": [2.8, 12, 2.5]})
# The rows aren't in order
assert latest_prices(_t) == {"tea": 2.8, "pie": 12}, f"I got {latest_prices(_t)}."
# The most recent price isn't always the highest
assert latest_prices(pd.DataFrame({"product": ["a", "a"], "day": ["2026-01-02", "2026-01-01"], "price": [1, 9]})) == {"a": 1}
```
```wrong
import pandas as pd

def latest_prices(table):
    latest = table.sort_values("price").drop_duplicates(subset="product", keep="last")
    return dict(zip(latest["product"], latest["price"]))
```
:::

## Quiz

```quiz
? What does `errors="coerce"` do in `pd.to_numeric`?
- It repairs the wrong values :: It can't know what they should have been.
+ It makes `NaN` of what isn't a number :: So check afterwards how many there are.
- It stops with an error :: That's what happens without it.

? One column has 40 percent missing values, and you don't need it. What do you do?
- `df.dropna()` :: Then you lose 40 percent of the rows, for nothing.
+ Leave the rows as they are, or drop the column :: Only throw away rows if something is missing that you need.
- Fill everything with 0 :: That turns "unknown" into "zero".

? Why do you keep the original file?
- pandas requires it :: It doesn't.
+ If you made a wrong choice, you can start again :: And others can check what you did.
- It's needed for the index :: It isn't.
```
