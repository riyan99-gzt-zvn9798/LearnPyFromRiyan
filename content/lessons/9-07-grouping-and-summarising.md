---
id: 9.7
title: Grouping and summarising
summary: One answer per group: sales per city, average per month, best per team.
before: selecting data (lesson 9.5)
related: 4.6, 7.5, 9.5, 9.8, 9.9
source: GE099 | Python for Data Analysis, 3rd edition | Wes McKinney | chapter 10, Data Aggregation and Group Operations | https://wesmckinney.com/book/data-aggregation.html
source: GE097 | Python Data Science Handbook | Jake VanderPlas | Aggregation and Grouping | https://jakevdp.github.io/PythonDataScienceHandbook/03.08-aggregation-and-grouping.html
---

## What it is and when to use it

"What's the turnover?" is one number. "What's the turnover *per city*?" is one number for each city. As soon as you hear the word "per", you need `groupby`.

It always goes in three steps: **split** the table into groups, **calculate** something for each group, and **put** the answers together in a new table. You write all three in one line.

If you know SQL ([[7.5|lesson 7.5]]), it's the same as `GROUP BY`. If you know Excel, it's a pivot table.

## The syntax

```syntax
sales.groupby("city")["total"].sum()
sales.groupby("city", as_index=False).agg(
    orders=("total", "size"),
    turnover=("total", "sum"),
)
---
sales.groupby("city") :: Split: one group for each city.
["total"] :: Which column it's about.
.sum() :: What you want to know. Also: `mean`, `max`, `min`, `median`, `size`, `nunique`.
as_index=False :: Keeps `city` as an ordinary column. Otherwise it becomes the index.
orders=("total", "size") :: A new column `orders`: of the column `total`, the number of rows.
```

| Code | Gives |
|---|---|
| `df.groupby(["city", "month"])` | a group for each combination |
| `.size()` | how many rows |
| `.transform("mean")` | the group's average, next to **every row** |
| `.head(2)` | the first two rows of each group |
| `df.pivot_table(...)` | a cross table |

## See it happen

```picture "Split, calculate, put together"
---
rows = [["Oslo", 10], ["Lima", 40], ["Oslo", 25], ["Cairo", 5], ["Lima", 20]]
def table(rows, title, marks=None, look="", heads=("city", "total")):
    return grid(rows, title, size=28, heads=list(heads), **(marks or {}))
color = {"Oslo": "a", "Lima": "b", "Cairo": "c"}
marks = {}
for i, (city, _) in enumerate(rows):
    marks.setdefault(color[city], []).append((i, 0))
first = table(rows, "sales")
second = table(rows, "sales", marks)
split = Picture()
for city in ["Cairo", "Lima", "Oslo"]:
    part = [r for r in rows if r[0] == city]
    split = split + grid(part, size=28, **{color[city]: [(i, 0) for i in range(len(part))]})
answer = [["Cairo", 5], ["Lima", 60], ["Oslo", 35]]
last = grid(answer, "sum per city", size=28, heads=["city", "total"], a=[(2, 0)], b=[(1, 0)], c=[(0, 0)], good=[(0, 1), (1, 1), (2, 1)])
steps = [first, second, split, last]
---
- Five orders from three cities.
- `groupby("city")` looks at the city of each row.
- Split: each city gets its own little table.
- Calculate the sum of each, and put the answers in a new table. The cities are in alphabetical order.
```

## Examples

```given sales.csv "The file sales.csv"
city,month,product,total
Oslo,jan,tea,120
Oslo,jan,cake,80
Oslo,feb,tea,160
Lima,jan,tea,60
Lima,feb,tea,90
Lima,feb,cake,200
Cairo,feb,cake,40
```

### Per city

```python "One number per group"
import pandas as pd

sales = pd.read_csv("sales.csv")
print(sales.groupby("city")["total"].sum())
print(sales.groupby("city")["total"].sum().sort_values(ascending=False).index[0], "sells the most")
print(sales.groupby("product")["total"].mean().round(1).to_dict())
```
```output
city
Cairo     40
Lima     350
Oslo     360
Name: total, dtype: int64
Oslo sells the most
{'cake': 106.7, 'tea': 107.5}
```

### Several numbers at once

```python "A small report"
import pandas as pd

sales = pd.read_csv("sales.csv")
report = sales.groupby("city", as_index=False).agg(
    orders=("total", "size"),
    turnover=("total", "sum"),
    largest=("total", "max"),
    products=("product", "nunique"),
)
report["per_order"] = (report["turnover"] / report["orders"]).round(1)
print(report)
```
```output
    city  orders  turnover  largest  products  per_order
0  Cairo       1        40       40         1       40.0
1   Lima       3       350      200         2      116.7
2   Oslo       3       360      160         2      120.0
```

### Compare each row with its group

```python "transform"
import pandas as pd

sales = pd.read_csv("sales.csv")
sales["city_total"] = sales.groupby("city")["total"].transform("sum")
sales["share"] = (sales["total"] / sales["city_total"] * 100).round(0).astype(int)
print(sales[["city", "product", "total", "share"]])

best = sales.loc[sales.groupby("city")["total"].idxmax(), ["city", "month", "product", "total"]]
print(best)
```
```output
    city product  total  share
0   Oslo     tea    120     33
1   Oslo    cake     80     22
2   Oslo     tea    160     44
3   Lima     tea     60     17
4   Lima     tea     90     26
5   Lima    cake    200     57
6  Cairo    cake     40    100
    city month product  total
6  Cairo   feb    cake     40
5   Lima   feb    cake    200
2   Oslo   feb     tea    160
```

`sum` gives one row per group. `transform("sum")` gives the same numbers, but next to every original row, so that you can go on calculating. And `idxmax` tells in which row each group has its highest value.

### A realistic one: a cross table

```python "Cities down, months across"
import pandas as pd

sales = pd.read_csv("sales.csv")
table = sales.pivot_table(index="city", columns="month", values="total",
                          aggfunc="sum", fill_value=0, margins=True, margins_name="all")
table = table[["jan", "feb", "all"]]
print(table)

growth = (table["feb"] / table["jan"].where(table["jan"] > 0) - 1) * 100
print(growth.round(0))
```
```output
month  jan  feb  all
city                
Cairo    0   40   40
Lima    60  290  350
Oslo   200  160  360
all    260  490  750
city
Cairo      NaN
Lima     383.0
Oslo     -20.0
all       88.0
dtype: float64
```

`margins=True` adds the totals. The months would be in alphabetical order, with February first, so we put the columns in the right order ourselves. And Cairo sold nothing in January, so there's no growth to calculate.

> **Try this:** make a cross table of product against city, with the *number* of orders instead of the total (`aggfunc="size"`).

## Common mistakes

### Rows without a group

```python wrong "Where did 100 go?"
import pandas as pd

sales = pd.DataFrame({"city": ["Oslo", None, "Oslo"], "total": [10, 100, 20]})
print(sales["total"].sum(), "and per city:", sales.groupby("city")["total"].sum().sum())
```
```output
130 and per city: 30
```

`groupby` leaves out the rows in which the group is unknown. Write `groupby("city", dropna=False)`, or fill in "unknown" first. A good habit: check if the parts add up to the whole.

### The average of averages

```python wrong "One order counts as much as a hundred"
import pandas as pd

sales = pd.DataFrame({"city": ["Oslo", "Oslo", "Oslo", "Lima"], "total": [10, 10, 10, 50]})
print(sales.groupby("city")["total"].mean().mean(), "or", sales["total"].mean())
```
```output
30.0 or 20.0
```

The first number says: Lima, with one order, counts as much as Oslo with three. The second one is the average order. Know which of the two you're asked for.

### A loop over the groups

You can write `for city, part in sales.groupby("city"):`, and for making one chart per city, that's fine. For calculating, `agg` is shorter and faster.

## Exercises

::: exercise mean-per-class "Average per class"
Write `class_report(table)`. The table has the columns `class` and `mark`. Return a DataFrame with the columns `class`, `students` (how many) and `average` (rounded to 1 decimal), with the best class first.

```starter
import pandas as pd

def class_report(table):
    return table.groupby("class").mean()

table = pd.DataFrame({"class": ["1a", "1b", "1a", "1b", "1b"], "mark": [6, 9, 7, 8, 7]})
print(class_report(table))
```
hint: `groupby("class", as_index=False).agg(students=("mark", "size"), average=("mark", "mean"))`
hint: Then round, and sort with `ascending=False`.
```solution
import pandas as pd

def class_report(table):
    report = table.groupby("class", as_index=False).agg(
        students=("mark", "size"),
        average=("mark", "mean"),
    )
    report["average"] = report["average"].round(1)
    return report.sort_values("average", ascending=False)

table = pd.DataFrame({"class": ["1a", "1b", "1a", "1b", "1b"], "mark": [6, 9, 7, 8, 7]})
print(class_report(table))
```

```tests
_t = pd.DataFrame({"class": ["1a", "1b", "1a", "1b", "1b", "1c"], "mark": [6, 9, 7, 8, 8, 10]})
_r = class_report(_t)
# The columns
assert list(_r.columns) == ["class", "students", "average"], f"The columns are {list(_r.columns)}."
# The best class first
assert _r["class"].tolist() == ["1c", "1b", "1a"], f"The order is {_r['class'].tolist()}."
# The numbers
assert _r["students"].tolist() == [1, 3, 2] and _r["average"].tolist() == [10, 8.3, 6.5], f"I got {_r['students'].tolist()} and {_r['average'].tolist()}."
```
```wrong
import pandas as pd

def class_report(table):
    report = table.groupby("class", as_index=False).agg(
        students=("mark", "nunique"),
        average=("mark", "mean"),
    )
    report["average"] = report["average"].round(1)
    return report.sort_values("average", ascending=False)
```
:::

::: exercise above-group "Better than their own team"
The table has the columns `name`, `team` and `points`. Write `above_team(table)`, which returns a list of the names of everyone with more points than the average of **their own** team.

```starter
import pandas as pd

def above_team(table):
    return table.loc[table["points"] > table["points"].mean(), "name"].tolist()

table = pd.DataFrame({"name": ["Ana", "Bo", "Cleo", "Dee"], "team": ["x", "x", "y", "y"], "points": [5, 3, 10, 20]})
print(above_team(table))
```
hint: `table.groupby("team")["points"].transform("mean")` gives, for each row, the average of its team.
```solution
import pandas as pd

def above_team(table):
    average = table.groupby("team")["points"].transform("mean")
    return table.loc[table["points"] > average, "name"].tolist()

table = pd.DataFrame({"name": ["Ana", "Bo", "Cleo", "Dee"], "team": ["x", "x", "y", "y"], "points": [5, 3, 10, 20]})
print(above_team(table))
```

```tests
_t = pd.DataFrame({"name": ["Ana", "Bo", "Cleo", "Dee"], "team": ["x", "x", "y", "y"], "points": [5, 3, 10, 20]})
# One in each team
assert above_team(_t) == ["Ana", "Dee"], f"I got {above_team(_t)}."
# Exactly the average isn't above it
assert above_team(pd.DataFrame({"name": ["a", "b"], "team": ["t", "t"], "points": [4, 4]})) == []
```
```wrong
import pandas as pd

def above_team(table):
    average = table.groupby("team")["points"].transform("median") - 0.5
    return table.loc[table["points"] > average, "name"].tolist()
```
:::

::: exercise cross-table "Who's off on which day?"
The table has the columns `name`, `day` and `hours`. Write `roster(table)`, which returns a DataFrame with names as the index, the days `mon`, `tue` and `wed` as columns (in this order), and the hours in it. Days without work are 0.

```starter
import pandas as pd

def roster(table):
    return table

table = pd.DataFrame({"name": ["Ana", "Bo", "Ana"], "day": ["wed", "mon", "mon"], "hours": [8, 4, 6]})
print(roster(table))
```
hint: `pivot_table(index="name", columns="day", values="hours", aggfunc="sum", fill_value=0)`
hint: Nobody works on Tuesday here, so that column is missing. `.reindex(columns=[...], fill_value=0)` adds it.
```solution
import pandas as pd

def roster(table):
    wide = table.pivot_table(index="name", columns="day", values="hours", aggfunc="sum", fill_value=0)
    return wide.reindex(columns=["mon", "tue", "wed"], fill_value=0)

table = pd.DataFrame({"name": ["Ana", "Bo", "Ana"], "day": ["wed", "mon", "mon"], "hours": [8, 4, 6]})
print(roster(table))
```

```tests
_t = pd.DataFrame({"name": ["Ana", "Bo", "Ana"], "day": ["wed", "mon", "mon"], "hours": [8, 4, 6]})
_r = roster(_t)
# All three days
assert list(_r.columns) == ["mon", "tue", "wed"], f"The columns are {list(_r.columns)}."
# The hours
assert _r.loc["Ana"].tolist() == [6, 0, 8] and _r.loc["Bo"].tolist() == [4, 0, 0], f"I got {_r.values.tolist()}."
# Two shifts on one day are added up
assert roster(pd.DataFrame({"name": ["x", "x"], "day": ["tue", "tue"], "hours": [3, 4]})).loc["x", "tue"] == 7
```
```wrong
import pandas as pd

def roster(table):
    return table.pivot_table(index="name", columns="day", values="hours", fill_value=0)
```
:::

## Quiz

```quiz
? How many rows does `df.groupby("city")["total"].sum()` give?
- As many as `df` has :: That's what `transform` does.
+ One for each city :: Each group becomes one number.
- One :: That's `df["total"].sum()`.

? You want to know, for each order, how large its share is of the turnover of its city. What do you use?
- `sum()` :: That gives one row per city, and then you can't divide row by row.
+ `transform("sum")` :: It puts the total of the city next to every order.
- A loop over the rows :: It works, but it's slow and long.

? What happens to rows in which the group is missing?
- They become a group called NaN :: Only with `dropna=False`.
+ They're left out, without a warning :: So check if the parts add up.
- You get an error :: No, and that makes it dangerous.
```
