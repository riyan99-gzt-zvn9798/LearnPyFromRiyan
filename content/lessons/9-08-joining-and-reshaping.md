---
id: 9.8
title: Joining and reshaping
summary: Put two tables together, and turn a wide table into a long one.
before: selecting and grouping (lessons 9.5 and 9.7)
related: 3.5, 7.5, 9.5, 9.7
source: GE099 | Python for Data Analysis, 3rd edition | Wes McKinney | chapter 8, Data Wrangling: Join, Combine, and Reshape | https://wesmckinney.com/book/data-wrangling.html
source: PA003 | pandas documentation | the pandas development team | Merge, join, concatenate and compare, and Reshaping and pivot tables | https://pandas.pydata.org/docs/user_guide/merging.html
---

## What it is and when to use it

Data is rarely in one table. The orders are in one file, and the customers in another. There's a file for each month. Or the table has the wrong shape: a column for every year, while your chart wants a column "year".

- **merge** puts two tables next to each other, by means of a column that they share. It's the `JOIN` of SQL, and the `VLOOKUP` of Excel.
- **concat** puts tables below each other.
- **melt** makes a wide table long, and **pivot** makes a long table wide.

## The syntax

```syntax
orders.merge(customers, on="customer_id", how="left")
pd.concat([january, february], ignore_index=True)
wide.melt(id_vars="city", var_name="year", value_name="visitors")
long.pivot(index="city", columns="year", values="visitors")
---
on="customer_id" :: The column that's in both tables. If the names differ: `left_on="id", right_on="customer"`.
how="left" :: Keep all rows of the left table, also those without a partner.
pd.concat([january, february] :: Below each other. Columns with the same name end up in the same column.
ignore_index=True :: Number the rows again from 0.
id_vars="city" :: What stays a column.
var_name="year" :: The old column **names** go in a new column with this name.
value_name="visitors" :: And the numbers go in this one.
```

### Which rows stay?

| `how=` | Keeps |
|---|---|
| `"inner"` (the default) | only what's in both |
| `"left"` | everything on the left |
| `"right"` | everything on the right |
| `"outer"` | everything |

## See it happen

```picture "Orders and customers"
---
L = [[1, "Ana"], [2, "Bo"], [3, "Eli"]]
R = [["Ana", "Oslo"], ["Bo", "Lima"], ["Cleo", "Cairo"]]
def both(a, b, ma=None, mb=None):
    left = grid(L, "orders", size=28, heads=["nr", "name"], **(ma or {}))
    right = grid(R, "customers", size=28, heads=["name", "city"], **(mb or {}))
    return left + right
steps = [
    both(L, R),
    both(L, R, {"a": [(0, 1)], "b": [(1, 1)], "bad": [(2, 1)]}, {"a": [(0, 0)], "b": [(1, 0)], "bad": [(2, 0)]}),
    grid([[1, "Ana", "Oslo"], [2, "Bo", "Lima"]], 'how="inner"', size=28, heads=["nr", "name", "city"], a=[(0, 1)], b=[(1, 1)]) + words("Eli and Cleo are gone", "dim"),
    grid([[1, "Ana", "Oslo"], [2, "Bo", "Lima"], [3, "Eli", "NaN"]], 'how="left"', size=28, heads=["nr", "name", "city"], a=[(0, 1)], b=[(1, 1)], wait=[(2, 2)]) + words("all the orders", "dim"),
    grid([[1, "Ana", "Oslo"], [2, "Bo", "Lima"], [3, "Eli", "NaN"], ["NaN", "Cleo", "Cairo"]], 'how="outer"', size=28, heads=["nr", "name", "city"], a=[(0, 1)], b=[(1, 1)], wait=[(2, 2), (3, 0)]) + words("everything", "dim"),
]
---
- Two tables that share the column `name`.
- Ana and Bo are in both. Eli has an order, but isn't a customer. Cleo is a customer without an order.
- `inner` keeps only the pairs. This is what you get if you say nothing.
- `left` keeps all the orders. What's unknown becomes `NaN`.
- `outer` keeps everything from both sides.
```

## Examples

### Look something up in another table

```python "merge"
import pandas as pd

orders = pd.DataFrame({"order": [1, 2, 3, 4], "customer": [10, 11, 10, 99], "total": [25, 40, 15, 60]})
customers = pd.DataFrame({"id": [10, 11, 12], "name": ["Ana", "Bo", "Cleo"], "city": ["Oslo", "Lima", "Oslo"]})

full = orders.merge(customers, left_on="customer", right_on="id", how="left").drop(columns="id")
print(full)
print("orders without a known customer:", full["name"].isna().sum())
print(full.groupby("city", dropna=False)["total"].sum())
```
```output
   order  customer  total name  city
0      1        10     25  Ana  Oslo
1      2        11     40   Bo  Lima
2      3        10     15  Ana  Oslo
3      4        99     60  NaN   NaN
orders without a known customer: 1
city
Lima    40
Oslo    40
NaN     60
Name: total, dtype: int64
```

With `how="inner"`, order 4 would have disappeared without a word, and with it 60 of the turnover.

### Files below each other

```given data/2026-01.csv "January"
city,visitors
Oslo,100
Lima,80
```

```given data/2026-02.csv "February"
city,visitors
Oslo,120
Lima,95
```

```python "A whole folder of files"
import pandas as pd
from pathlib import Path

parts = []
for path in sorted(Path("data").glob("*.csv")):
    part = pd.read_csv(path)
    part["month"] = path.stem
    parts.append(part)

visitors = pd.concat(parts, ignore_index=True)
print(visitors)
```
```output
   city  visitors    month
0  Oslo       100  2026-01
1  Lima        80  2026-01
2  Oslo       120  2026-02
3  Lima        95  2026-02
```

Before putting them together, each part gets a column that says where it came from. Otherwise you can't tell January from February any more.

### Wide and long

```python "melt and pivot"
import pandas as pd

wide = pd.DataFrame({"city": ["Oslo", "Lima"], "2024": [90, 60], "2025": [100, 75], "2026": [120, 95]})
print(wide)

long = wide.melt(id_vars="city", var_name="year", value_name="visitors")
long["year"] = long["year"].astype(int)
print(long)

print(long.groupby("year")["visitors"].sum())
print(long.pivot(index="year", columns="city", values="visitors"))
```
```output
   city  2024  2025  2026
0  Oslo    90   100   120
1  Lima    60    75    95
   city  year  visitors
0  Oslo  2024        90
1  Lima  2024        60
2  Oslo  2025       100
3  Lima  2025        75
4  Oslo  2026       120
5  Lima  2026        95
year
2024    150
2025    175
2026    215
Name: visitors, dtype: int64
city  Lima  Oslo
year            
2024    60    90
2025    75   100
2026    95   120
```

People like to read wide tables. Programs work better with long ones: **one row for each observation, and one column for each kind of information**. "2024" isn't a kind of information, it's a value of "year".

### A realistic one: check while you join

```python "validate and indicator"
import pandas as pd

students = pd.DataFrame({"nr": [1, 2, 3], "name": ["Ana", "Bo", "Cleo"]})
marks = pd.DataFrame({"nr": [1, 3, 3, 4], "mark": [8, 6, 7, 9]})

joined = students.merge(marks, on="nr", how="outer", indicator=True)
print(joined)
print(joined["_merge"].value_counts().to_dict())

try:
    students.merge(marks, on="nr", validate="one_to_one")
except pd.errors.MergeError as problem:
    print("Stopped:", str(problem).splitlines()[0][:60])

best = marks.groupby("nr", as_index=False)["mark"].max()
print(students.merge(best, on="nr", how="left", validate="one_to_one"))
```
```output
   nr  name  mark      _merge
0   1   Ana   8.0        both
1   2    Bo   NaN   left_only
2   3  Cleo   6.0        both
3   3  Cleo   7.0        both
4   4   NaN   9.0  right_only
{'both': 3, 'left_only': 1, 'right_only': 1}
Stopped: Merge keys are not unique in right dataset; not a one-to-one
   nr  name  mark
0   1   Ana   8.0
1   2    Bo   NaN
2   3  Cleo   7.0
```

`indicator=True` tells where each row came from. And `validate="one_to_one"` stops if someone appears twice, instead of quietly giving you double rows. Use it whenever you *think* that something is unique.

> **Try this:** which student number has a mark, but isn't in the list of students? Select it with the column `_merge`.

## Common mistakes

### Suddenly more rows

```python wrong "Where do these come from?"
import pandas as pd

orders = pd.DataFrame({"product": ["tea", "tea"], "amount": [1, 2]})
prices = pd.DataFrame({"product": ["tea", "tea"], "price": [2.5, 2.8]})
both = orders.merge(prices, on="product")
print(len(orders), "orders became", len(both))
```
```output
2 orders became 4
```

"tea" is twice in both, so you get all combinations: 2 × 2. With larger tables, thousands of rows become millions. Look at `len` before and after, or use `validate="many_to_one"`.

### Keys that look the same

```python wrong "No match at all"
import pandas as pd

a = pd.DataFrame({"city": ["Oslo", "Lima"], "x": [1, 2]})
b = pd.DataFrame({"city": ["oslo", "Lima "], "y": [3, 4]})
print(a.merge(b, on="city", how="left"))
```
```output
   city  x   y
0  Oslo  1 NaN
1  Lima  2 NaN
```

"Oslo" isn't "oslo", and "Lima" isn't "Lima " with a space. Bring the keys to one form first ([[9.6|lesson 9.6]]). Also watch out for `10` in one table, and `"10"` in the other.

### Forgetting `ignore_index`

After `concat`, there can be several rows with the label 0. Then `df.loc[0]` gives more than one row. Use `ignore_index=True`, unless the index means something.

## Exercises

::: exercise join-prices "Prices with the orders"
Write `invoice(orders, prices)`. `orders` has the columns `product` and `amount`, and `prices` has `product` and `price`. Return the total amount to pay. If a product has no price, raise a `ValueError` with the name of the product in the message.

```starter
import pandas as pd

def invoice(orders, prices):
    both = orders.merge(prices, on="product")
    return (both["amount"] * both["price"]).sum()

prices = pd.DataFrame({"product": ["tea", "cake"], "price": [2.5, 18]})
print(invoice(pd.DataFrame({"product": ["tea", "cake"], "amount": [4, 1]}), prices))
```
hint: With `how="left"`, orders without a price stay in the table, with `NaN`.
hint: `both.loc[both["price"].isna(), "product"]` gives the names.
```solution
import pandas as pd

def invoice(orders, prices):
    both = orders.merge(prices, on="product", how="left")
    unknown = both.loc[both["price"].isna(), "product"].tolist()
    if unknown:
        raise ValueError(f"no price for: {', '.join(unknown)}")
    return (both["amount"] * both["price"]).sum()

prices = pd.DataFrame({"product": ["tea", "cake"], "price": [2.5, 18]})
print(invoice(pd.DataFrame({"product": ["tea", "cake"], "amount": [4, 1]}), prices))
```

```tests
_p = pd.DataFrame({"product": ["tea", "cake"], "price": [2.5, 18]})
# Everything has a price
assert invoice(pd.DataFrame({"product": ["tea", "cake", "tea"], "amount": [4, 1, 2]}), _p) == 33
# A product without a price
try:
    _got = invoice(pd.DataFrame({"product": ["tea", "pie"], "amount": [1, 1]}), _p)
except ValueError as _problem:
    assert "pie" in str(_problem), "Put the name of the product in the message."
else:
    assert False, f"The pie has no price, but I got {_got}. It was left out without a word."
```
```wrong
import pandas as pd

def invoice(orders, prices):
    both = orders.merge(prices, on="product", how="left")
    if both["price"].isna().any():
        raise ValueError("a price is missing")
    return (both["amount"] * both["price"]).sum()
```
:::

::: exercise wide-to-long "Make it long"
Write `to_long(table)`. The table has the column `name`, and further a column for each test (`test1`, `test2` ...). Return a long table with the columns `name`, `test` and `mark`, sorted by name and then by test, with rows numbered from 0. Leave out marks that are missing.

```starter
import pandas as pd

def to_long(table):
    return table

table = pd.DataFrame({"name": ["Bo", "Ana"], "test1": [6, 8], "test2": [None, 9]})
print(to_long(table))
```
hint: `table.melt(id_vars="name", var_name="test", value_name="mark")`
hint: Then `.dropna()`, `.sort_values(["name", "test"])` and `.reset_index(drop=True)`.
```solution
import pandas as pd

def to_long(table):
    long = table.melt(id_vars="name", var_name="test", value_name="mark")
    return long.dropna().sort_values(["name", "test"]).reset_index(drop=True)

table = pd.DataFrame({"name": ["Bo", "Ana"], "test1": [6, 8], "test2": [None, 9]})
print(to_long(table))
```

```tests
_r = to_long(pd.DataFrame({"name": ["Bo", "Ana"], "test1": [6, 8], "test2": [None, 9]}))
# The columns
assert list(_r.columns) == ["name", "test", "mark"], f"The columns are {list(_r.columns)}."
# The rows
assert _r.values.tolist() == [["Ana", "test1", 8], ["Ana", "test2", 9], ["Bo", "test1", 6]], f"I got {_r.values.tolist()}."
# Numbered from 0
assert _r.index.tolist() == [0, 1, 2], f"The labels of the rows are {_r.index.tolist()}."
# Another number of tests
assert len(to_long(pd.DataFrame({"name": ["x"], "a": [1], "b": [2], "c": [3]}))) == 3
```
```wrong
import pandas as pd

def to_long(table):
    long = table.melt(id_vars="name", var_name="test", value_name="mark")
    return long.sort_values(["test", "name"]).reset_index(drop=True)
```
:::

::: exercise compare-lists "What changed?"
`old` and `new` are tables with the columns `product` and `price`. Write `changes(old, new)`. It returns a dictionary with three sorted lists of product names: `"added"`, `"removed"` and `"changed"` (in both, but with another price).

```starter
import pandas as pd

def changes(old, new):
    return {"added": [], "removed": [], "changed": []}

old = pd.DataFrame({"product": ["tea", "pie", "cake"], "price": [2.5, 12, 18]})
new = pd.DataFrame({"product": ["tea", "cake", "juice"], "price": [2.8, 18, 3.2]})
print(changes(old, new))
```
hint: `old.merge(new, on="product", how="outer", indicator=True, suffixes=("_old", "_new"))`
hint: `_merge` is `"left_only"`, `"right_only"` or `"both"`.
```solution
import pandas as pd

def changes(old, new):
    both = old.merge(new, on="product", how="outer", indicator=True, suffixes=("_old", "_new"))
    pick = lambda rows: sorted(both.loc[rows, "product"])
    return {
        "added": pick(both["_merge"] == "right_only"),
        "removed": pick(both["_merge"] == "left_only"),
        "changed": pick((both["_merge"] == "both") & (both["price_old"] != both["price_new"])),
    }

old = pd.DataFrame({"product": ["tea", "pie", "cake"], "price": [2.5, 12, 18]})
new = pd.DataFrame({"product": ["tea", "cake", "juice"], "price": [2.8, 18, 3.2]})
print(changes(old, new))
```

```tests
_o = pd.DataFrame({"product": ["tea", "pie", "cake"], "price": [2.5, 12, 18]})
_n = pd.DataFrame({"product": ["tea", "cake", "juice"], "price": [2.8, 18, 3.2]})
_r = changes(_o, _n)
# Added and removed
assert _r["added"] == ["juice"] and _r["removed"] == ["pie"], f"I got {_r}."
# Changed: only the tea
assert _r["changed"] == ["tea"], f"Changed is {_r['changed']}, and it should only be the tea."
# No changes
assert changes(_o, _o) == {"added": [], "removed": [], "changed": []}
```
```wrong
import pandas as pd

def changes(old, new):
    both = old.merge(new, on="product", how="outer", suffixes=("_old", "_new"))
    return {
        "added": sorted(both.loc[both["price_old"].isna(), "product"]),
        "removed": sorted(both.loc[both["price_new"].isna(), "product"]),
        "changed": sorted(both.loc[both["price_old"] != both["price_new"], "product"]),
    }
```
:::

## Quiz

```quiz
? You join orders with customers, and want to keep all the orders. Which `how`?
- `"inner"` :: Then orders without a known customer disappear.
+ `"left"`, with the orders on the left :: Unknown customers become `NaN`.
- `"right"`, with the orders on the left :: That keeps all the customers.

? After a `merge`, you have more rows than before. What's the most likely reason?
- pandas made a mistake :: It did what you asked.
+ A key occurs more than once in the other table :: Each combination gives a row.
- You used `how="left"` :: That alone never adds rows.

? What's a "long" table?
- One with many rows :: It's about its shape, not its size.
+ One with a row for each observation, and a column for each kind of information :: Most tools want it that way.
- One without column names :: It has names.
```
