---
id: 12.13
title: Sales data report
summary: From a messy file to a page with numbers and charts that someone can decide with.
before: pandas (lessons 9.4 to 9.9) and charts (lessons 9.10 and 9.11)
related: 9.5, 9.6, 9.7, 9.8, 9.9, 9.11, 11.4
source: GE097 | Python Data Science Handbook | Jake VanderPlas | Data Manipulation with Pandas | https://jakevdp.github.io/PythonDataScienceHandbook/03.00-introduction-to-pandas.html
source: GE081 | Practice Python Projects | Sundeep Agarwal | Data cleansing | https://learnbyexample.github.io/practice_python_projects/poll_data_analysis/data_cleansing.html
---

## What you'll make

A tea shop has a file with three months of sales. The owner asks: **what goes well, what doesn't, and what do I have to do?** You make a report of one page:

```still "The numbers, and two charts"
Sales from 1 January to 31 March 2027: 5,523.00
January 1,777.00, February 1,700.00 (-4%), March 2,046.00 (+20%)
Best product: Mint tea (40% of the money)
Best day of the week: Saturday
Look at: Chai, 47% less in March than in January
```

The work is always in the same order, and that's worth remembering: **clean, check, count, show**. Usually, the first step is the most work. The file has the mistakes of real files: words in different spellings, missing values, amounts with a comma, and lines that are in there twice.

## Step by step

### Step 1: clean it

::: exercise sales-clean "From a mess to a table"
Write `clean(raw)`. `raw` is a DataFrame with only texts, with the columns `day`, `product`, `amount` and `price`. Return a new DataFrame:

- lines that are exactly the same are only in it once
- `product` without spaces around it, and with only the first letter a capital: `" mint TEA"` becomes `Mint tea`
- `day` is a date, `amount` a whole number, and `price` a number (`"2,50"` is 2.5)
- lines in which one of these can't be read are left out, and also lines with an amount of 0 or less
- a new column `total`: amount times price
- sorted by day, with a new index from 0

```starter
import pandas as pd

def clean(raw):
    return raw

raw = pd.DataFrame({
    "day": ["2027-01-03", "2027-01-02", "2027-01-02", "unknown"],
    "product": [" mint TEA", "Chai", "Chai", "Chai"],
    "amount": ["2", "1", "1", "3"],
    "price": ["2,50", "3.00", "3.00", "3.00"],
})
print(clean(raw))
```
hint: `pd.to_datetime(raw["day"], errors="coerce")` makes `NaT` of everything that isn't a date. `pd.to_numeric` has `errors="coerce"`, too.
hint: `.str.strip().str.capitalize()` for the product, and `.str.replace(",", ".")` for the price.
hint: `dropna()` takes out the lines with something missing. Then `astype(int)` works for the amount.
```solution
import pandas as pd

def clean(raw):
    raw = raw.drop_duplicates()
    table = pd.DataFrame({
        "day": pd.to_datetime(raw["day"], errors="coerce"),
        "product": raw["product"].str.strip().str.capitalize(),
        "amount": pd.to_numeric(raw["amount"], errors="coerce"),
        "price": pd.to_numeric(raw["price"].str.replace(",", "."), errors="coerce"),
    }).dropna()
    table = table[table["amount"] > 0].astype({"amount": int})
    table["total"] = table["amount"] * table["price"]
    return table.sort_values("day", kind="stable").reset_index(drop=True)

raw = pd.DataFrame({
    "day": ["2027-01-03", "2027-01-02", "2027-01-02", "unknown"],
    "product": [" mint TEA", "Chai", "Chai", "Chai"],
    "amount": ["2", "1", "1", "3"],
    "price": ["2,50", "3.00", "3.00", "3.00"],
})
print(clean(raw))
```

```tests
_raw = pd.DataFrame([
    ("2027-01-05", "chai", "2", "3,00"), ("2027-01-04", " Mint TEA ", "3", "2.50"), ("2027-01-05", "chai", "2", "3,00"),
    ("soon", "Chai", "1", "3.00"), ("2027-01-06", "Chai", "many", "3.00"), ("2027-01-07", "Chai", "-1", "3.00"),
    ("2027-01-08", "Chai", "1", None), ("2027-01-09", None, "1", "3.00"), ("2027-01-03", "Green tea", "1", "2")], columns=["day", "product", "amount", "price"])
_before = _raw.copy()
_t = clean(_raw)
# Which lines are left
assert len(_t) == 3, f"Three good lines should be left, and I got {len(_t)}:\n{_t}"
assert list(_t["product"]) == ["Green tea", "Mint tea", "Chai"], f"The products are {list(_t['product'])}, in the order of the days."
# The right types
assert pd.api.types.is_datetime64_any_dtype(_t["day"]) and pd.api.types.is_integer_dtype(_t["amount"]) and pd.api.types.is_float_dtype(_t["price"]), f"The types are:\n{_t.dtypes}"
# The total
assert "total" in _t and list(_t["total"]) == [2.0, 7.5, 6.0], "total should be the amount times the price."
# A new index, and the raw table stays the same
assert list(_t.index) == [0, 1, 2], f"The index is {list(_t.index)}."
pd.testing.assert_frame_equal(_raw, _before)
```
```wrong
import pandas as pd

def clean(raw):
    raw["product"] = raw["product"].str.strip().str.capitalize()
    raw["day"] = pd.to_datetime(raw["day"], errors="coerce")
    raw["amount"] = pd.to_numeric(raw["amount"], errors="coerce")
    raw["price"] = pd.to_numeric(raw["price"], errors="coerce")
    table = raw.dropna()
    table["total"] = table["amount"] * table["price"]
    return table.sort_values("day").reset_index(drop=True)
```
:::

### Step 2: per month

::: exercise sales-months "How are the months doing?"
Write `per_month(table)`. The table has a column `day` (dates) and `total`. Return a DataFrame with one row for each month, with the name of the month as the index (`January`), and the columns `total` and `change`: the change compared to the month before, in whole percents. The first month has a change of 0. A month without sales is there too, with a total of 0.

```starter
import pandas as pd

def per_month(table):
    return table

table = pd.DataFrame({"day": pd.to_datetime(["2027-01-05", "2027-01-20", "2027-02-03", "2027-03-01"]), "total": [100.0, 100.0, 150.0, 300.0]})
print(per_month(table))
```
hint: `table.set_index("day")["total"].resample("MS").sum()` gives a sum for each month, the empty ones too ([[9.9|lesson 9.9]]).
hint: `pct_change()` gives the change as a part of 1. After a month with 0, that's infinite. Make 0 of that.
```solution
import pandas as pd

def per_month(table):
    totals = table.set_index("day")["total"].resample("MS").sum()
    change = totals.pct_change().replace([float("inf"), float("-inf")], 0).fillna(0)
    result = pd.DataFrame({"total": totals, "change": (change * 100).round().astype(int)})
    result.index = totals.index.strftime("%B")
    return result

table = pd.DataFrame({"day": pd.to_datetime(["2027-01-05", "2027-01-20", "2027-02-03", "2027-03-01"]), "total": [100.0, 100.0, 150.0, 300.0]})
print(per_month(table))
```

```tests
def _table(**sales):
    return pd.DataFrame({"day": pd.to_datetime([_d.replace("_", "-")[1:] for _d in sales]), "total": [float(_x) for _x in sales.values()]})
_r = per_month(_table(d2027_01_05=100, d2027_01_20=100, d2027_02_03=150, d2027_03_01=300))
# The totals
assert list(_r.index) == ["January", "February", "March"] and list(_r["total"]) == [200, 150, 300], f"I got:\n{_r}"
# The change
assert list(_r["change"]) == [0, -25, 100], f"From 200 to 150 is -25%, and from 150 to 300 is +100%. I got {list(_r['change'])}."
assert pd.api.types.is_integer_dtype(_r["change"]), "The change should be a whole number."
# The order of the lines doesn't matter
assert list(per_month(_table(d2027_03_01=300, d2027_01_05=200))["total"])[0] == 200
# A month without sales
_r = per_month(_table(d2027_01_05=100, d2027_03_01=300))
assert list(_r["total"]) == [100, 0, 300] and list(_r["change"]) == [0, -100, 0], f"February without sales should be there with 0. I got:\n{_r}"
```
```wrong
import pandas as pd

def per_month(table):
    result = table.groupby(table["day"].dt.strftime("%B"), sort=False)[["total"]].sum()
    result["change"] = (result["total"].pct_change().fillna(0) * 100).round().astype(int)
    return result
```
:::

### Step 3: what needs attention?

::: exercise sales-watch "Which product is going down?"
Write `going_down(table, least=20)`. For each product, compare the total of the last month with that of the first month. Return a Series with the change in whole percents, only for products that went down by at least `least` percent, the worst first. A product that wasn't sold in the first month doesn't count. One that wasn't sold any more in the last month has -100.

```starter
import pandas as pd

def going_down(table, least=20):
    return pd.Series(dtype=int)

table = pd.DataFrame({
    "day": pd.to_datetime(["2027-01-05", "2027-01-06", "2027-03-03", "2027-03-04"]),
    "product": ["Chai", "Mint tea", "Chai", "Mint tea"], "total": [200.0, 100.0, 110.0, 130.0]})
print(going_down(table))
```
hint: `table.pivot_table(index="product", columns=table["day"].dt.to_period("M"), values="total", aggfunc="sum", fill_value=0)` gives a row for each product, and a column for each month.
hint: The first month is `iloc[:, 0]`, and the last `iloc[:, -1]`.
```solution
import pandas as pd

def going_down(table, least=20):
    months = table["day"].dt.to_period("M").rename("month")
    totals = table.pivot_table(index="product", columns=months, values="total", aggfunc="sum", fill_value=0)
    first, last = totals.iloc[:, 0], totals.iloc[:, -1]
    first = first[first > 0]
    change = ((last[first.index] / first - 1) * 100).round().astype(int)
    return change[change <= -least].sort_values()

table = pd.DataFrame({
    "day": pd.to_datetime(["2027-01-05", "2027-01-06", "2027-03-03", "2027-03-04"]),
    "product": ["Chai", "Mint tea", "Chai", "Mint tea"], "total": [200.0, 100.0, 110.0, 130.0]})
print(going_down(table))
```

```tests
def _t(*rows):
    return pd.DataFrame([(pd.Timestamp(_d), _p, float(_x)) for _d, _p, _x in rows], columns=["day", "product", "total"])
_a = _t(("2027-01-05", "Chai", 200), ("2027-01-06", "Mint", 100), ("2027-02-01", "Chai", 999), ("2027-03-03", "Chai", 110), ("2027-03-04", "Mint", 130),
        ("2027-01-07", "Green", 100), ("2027-01-08", "Green", 100), ("2027-03-04", "Green", 60), ("2027-01-09", "Black", 100), ("2027-03-04", "Black", 81), ("2027-03-04", "New", 5), ("2027-01-02", "Old", 50))
_r = going_down(_a)
# Which ones, the worst first
assert list(_r.index) == ["Old", "Green", "Chai"], f"I got {dict(_r)}. Old wasn't sold any more, Green went from 200 to 60, and Chai from 200 to 110."
# By how much
assert list(_r) == [-100, -70, -45], f"The changes are {list(_r)}."
# Another limit
assert "Black" in going_down(_a, least=19).index and "Black" not in _r.index, "Black went down by 19%."
assert list(going_down(_a, least=50).index) == ["Old", "Green"]
# Nothing to worry about
assert len(going_down(_t(("2027-01-05", "Chai", 100), ("2027-02-05", "Chai", 100)))) == 0
```
```wrong
import pandas as pd

def going_down(table, least=20):
    first = table.groupby("product")["total"].first()
    last = table.groupby("product")["total"].last()
    change = ((last / first - 1) * 100).round().astype(int)
    return change[change <= -least].sort_values()
```
:::

## The whole program

Real files are full of surprises. So that you can try it here, the first part of the program makes such a file: random sales, and then a few mistakes on purpose.

```python "report.py"
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def make_example(path):
    """A file with three months of sales, and some mistakes in it."""
    rng = np.random.default_rng(18)
    prices = {"Mint tea": 3.0, "Green tea": 2.5, "Chai": 3.5, "Cake": 4.0}
    rows = []
    for day in pd.date_range("2027-01-01", "2027-03-31"):
        busy = 1.8 if day.dayofweek == 5 else 1
        weeks = (day - pd.Timestamp("2027-01-01")).days / 7
        for product, often in [("Mint tea", 5 + 0.35 * weeks), ("Green tea", 4), ("Chai", 5 - 0.25 * weeks), ("Cake", 2 + 0.1 * weeks)]:
            if amount := rng.poisson(often * busy):
                rows.append([f"{day:%Y-%m-%d}", product, str(amount), f"{prices[product]:.2f}"])
    for number in range(0, len(rows), 17):
        rows[number][1] = f" {rows[number][1].upper()} "
        rows[number][3] = rows[number][3].replace(".", ",")
    rows += [rows[5], rows[80], ["?", "Chai", "2", "3.50"], ["2027-02-10", "Cake", "", "4.00"]]
    pd.DataFrame(rows, columns=["day", "product", "amount", "price"]).to_csv(path, index=False)


def clean(raw):
    """The good lines, with real types and a total for each line."""
    raw = raw.drop_duplicates()
    table = pd.DataFrame({
        "day": pd.to_datetime(raw["day"], errors="coerce"),
        "product": raw["product"].str.strip().str.capitalize(),
        "amount": pd.to_numeric(raw["amount"], errors="coerce"),
        "price": pd.to_numeric(raw["price"].str.replace(",", "."), errors="coerce"),
    }).dropna()
    table = table[table["amount"] > 0].astype({"amount": int})
    table["total"] = table["amount"] * table["price"]
    return table.sort_values("day", kind="stable").reset_index(drop=True)


def per_month(table):
    totals = table.set_index("day")["total"].resample("MS").sum()
    change = totals.pct_change().replace([float("inf"), float("-inf")], 0).fillna(0)
    result = pd.DataFrame({"total": totals, "change": (change * 100).round().astype(int)})
    result.index = totals.index.strftime("%B")
    return result


def going_down(table, least=20):
    months = table["day"].dt.to_period("M").rename("month")
    totals = table.pivot_table(index="product", columns=months, values="total", aggfunc="sum", fill_value=0)
    first, last = totals.iloc[:, 0], totals.iloc[:, -1]
    first = first[first > 0]
    change = ((last[first.index] / first - 1) * 100).round().astype(int)
    return change[change <= -least].sort_values()


def write_report(table):
    first, last = table["day"].min(), table["day"].max()
    products = table.groupby("product")["total"].sum().sort_values(ascending=False)
    days = table.groupby(table["day"].dt.day_name())["total"].sum()
    months = per_month(table)
    print(f"Sales from {first.day} {first:%B} to {last.day} {last:%B %Y}: {table['total'].sum():,.2f}")
    print(", ".join(f"{name} {row.total:,.2f}" + (f" ({row.change:+}%)" if number else "")
                    for number, (name, row) in enumerate(zip(months.index, months.itertuples()))))
    print(f"Best product: {products.index[0]} ({products.iloc[0] / products.sum():.0%} of the money)")
    print(f"Best day of the week: {days.idxmax()}")
    for product, change in going_down(table).items():
        print(f"Look at: {product}, {-change}% less in {months.index[-1]} than in {months.index[0]}")


def draw_charts(table):
    figure, (left, right) = plt.subplots(1, 2, figsize=(8, 3.4))
    weeks = table.pivot_table(index=pd.Grouper(key="day", freq="W"), columns="product", values="total", aggfunc="sum")
    weeks = weeks.iloc[1:-1]                      # the first and last week aren't complete
    for product in weeks:
        falls = product in going_down(table).index
        left.plot(weeks.index, weeks[product], color="firebrick" if falls else "darkgray", linewidth=2.5 if falls else 1.5)
        left.annotate(product, (weeks.index[-1], weeks[product].iloc[-1]), xytext=(4, 0), textcoords="offset points", va="center", fontsize=8)
    left.set_title("Sales per week", loc="left")
    left.set_ylim(0)
    left.xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter("%b"))
    left.xaxis.set_major_locator(plt.matplotlib.dates.MonthLocator())

    order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    per_day = table.groupby("day")["total"].sum()
    average = per_day.groupby(per_day.index.day_name()).mean().reindex(order)
    right.bar([name[:2] for name in order], average, color=["seagreen" if v == average.max() else "darkgray" for v in average])
    right.set_title("Average per day of the week", loc="left")
    for axes in (left, right):
        axes.spines[["top", "right"]].set_visible(False)
    left.margins(x=0.22)
    figure.tight_layout()
    plt.show()


make_example("sales.csv")
raw = pd.read_csv("sales.csv", dtype=str)
table = clean(raw)
print(f"{len(raw)} lines in the file, {len(table)} of them good")
write_report(table)
draw_charts(table)
```
```output
349 lines in the file, 345 of them good
Sales from 1 January to 31 March 2027: 5,523.00
January 1,777.00, February 1,700.00 (-4%), March 2,046.00 (+20%)
Best product: Mint tea (40% of the money)
Best day of the week: Saturday
Look at: Chai, 47% less in March than in January
```

- The first line says how many lines were thrown away. Always look at that number. If half the file is gone, something is wrong with your cleaning, and not with the sales.
- In the chart, only what needs attention has a colour ([[9.11|lesson 9.11]]).
- `dtype=str` reads everything as text. Then you decide yourself what the types are, and pandas doesn't guess.

## Go further

- Write the report as a web page or a Word document ([[11.4|the guide on office files]]), and mail it every month.
- Is the difference between January and March real, or could it be chance? [[9.12|Lesson 9.12]] tells you how to find out.
- Predict April ([[9.13|lesson 9.13]]). How certain are you?
- Many cities publish real data. Look for "open data" and the name of your city, and make a report of it.
