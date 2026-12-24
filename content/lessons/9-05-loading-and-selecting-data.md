---
id: 9.5
title: Loading and selecting data
summary: Read a file into a table, and pick exactly the rows and columns you need.
before: DataFrames (lesson 9.4) and CSV files (lesson 4.6)
related: 4.6, 7.5, 9.2, 9.4, 9.6
source: GE099 | Python for Data Analysis, 3rd edition | Wes McKinney | chapters 5 and 6, Getting Started with pandas, and Data Loading, Storage, and File Formats | https://wesmckinney.com/book/accessing-data.html
source: PA003 | pandas documentation | the pandas development team | Indexing and selecting data | https://pandas.pydata.org/docs/user_guide/indexing.html
---

## What it is and when to use it

Data comes in files: CSV, Excel, JSON, a database. pandas reads all of them in one line, and gives you a DataFrame. Then you ask your questions. "Which orders were above 100?", "the five most expensive", "only name and city". Selecting is what you'll do most of the time.

## The syntax

### Read and write

| Code | Reads or writes |
|---|---|
| `pd.read_csv("a.csv")` | CSV |
| `pd.read_excel("a.xlsx")` | Excel (needs `openpyxl`) |
| `pd.read_json("a.json")` | JSON |
| `pd.read_sql(query, db)` | a database |
| `df.to_csv("b.csv", index=False)` | writes CSV |

`read_csv` has many options. These are the ones you'll need:

| Option | For |
|---|---|
| `sep=";"` | another sign between the columns |
| `decimal=","` | numbers such as `2,50` |
| `parse_dates=["day"]` | make dates of this column |
| `usecols=["name", "city"]` | only these columns |
| `na_values=["-", "?"]` | signs that mean "unknown" |
| `encoding="cp1252"` | old Windows files |

### Select

```syntax
df[df["price"] > 10]
df.loc[df["price"] > 10, ["name", "price"]]
df.loc["Ana", "age"]
df.iloc[0:3]
---
df[df["price"] > 10] :: Rows that fit a condition.
df.loc[df["price"] > 10, ["name", "price"]] :: Rows **and** columns: first the rows, then a comma, then the columns.
df.loc["Ana", "age"] :: `loc` works with **labels**.
df.iloc[0:3] :: `iloc` works with **positions**: the first three rows.
```

Combine conditions as in NumPy, with `&`, `|` and `~`, and brackets around each. Handy extras: `.isin(["Oslo", "Lima"])`, `.between(10, 20)`, `.str.contains("tea")`.

## Examples

```given orders.csv "The file orders.csv"
order;customer;city;product;amount;price;day
1;Ana;Oslo;tea;4;2,50;2026-12-01
2;Bo;Lima;cake;1;18,00;2026-12-01
3;Cleo;Oslo;pie;2;12,00;2026-12-03
4;Ana;Oslo;cake;1;18,00;2026-12-04
5;Dee;Cairo;tea;10;2,50;2026-12-04
6;Bo;Lima;juice;3;-;2026-12-05
```

### Read it the right way

```python "A file from a European Excel"
import pandas as pd

raw = pd.read_csv("orders.csv")
print("Without options:", raw.shape)

orders = pd.read_csv("orders.csv", sep=";", decimal=",", na_values=["-"],
                     parse_dates=["day"], index_col="order")
print(orders)
print(orders["price"].dtype, "-", orders["day"].dtype.kind)
```
```output
Without options: (6, 1)
      customer   city product  amount  price        day
order                                                  
1          Ana   Oslo     tea       4    2.5 2026-12-01
2           Bo   Lima    cake       1   18.0 2026-12-01
3         Cleo   Oslo     pie       2   12.0 2026-12-03
4          Ana   Oslo    cake       1   18.0 2026-12-04
5          Dee  Cairo     tea      10    2.5 2026-12-04
6           Bo   Lima   juice       3    NaN 2026-12-05
float64 - M
```

One column with everything in it is the sign of a wrong `sep`. If a number column turns out to be text, look for something that isn't a number, such as the `-` here. (`M` means that the column holds dates.)

### Rows, columns, or both

```python "loc and iloc"
import pandas as pd

orders = pd.read_csv("orders.csv", sep=";", decimal=",", na_values=["-"], index_col="order")

print(orders[orders["city"] == "Oslo"])
print(orders.loc[orders["amount"] >= 3, ["customer", "product", "amount"]])
print("Order 2 was for", orders.loc[2, "customer"], "and the first row is", orders.iloc[0]["customer"])
```
```output
      customer  city product  amount  price         day
order                                                  
1          Ana  Oslo     tea       4    2.5  2026-12-01
3         Cleo  Oslo     pie       2   12.0  2026-12-03
4          Ana  Oslo    cake       1   18.0  2026-12-04
      customer product  amount
order                         
1          Ana     tea       4
5          Dee     tea      10
6           Bo   juice       3
Order 2 was for Bo and the first row is Ana
```

The index holds order numbers here, so `loc[2]` is order number 2, while `iloc[2]` is the third row. With an ordinary index (0, 1, 2 ...) they look the same, until you sort or filter.

### Several conditions, and sorting

```python "Questions to the table"
import pandas as pd

orders = pd.read_csv("orders.csv", sep=";", decimal=",", na_values=["-"], index_col="order")
orders["total"] = orders["amount"] * orders["price"]

big = orders[(orders["total"] > 15) & (orders["city"] != "Cairo")]
print(big[["customer", "total"]])

print(orders[orders["product"].isin(["tea", "juice"])]["customer"].tolist())
print(orders.sort_values(["city", "total"], ascending=[True, False])[["city", "customer", "total"]])
print(orders.nlargest(2, "total")["customer"].tolist())
```
```output
      customer  total
order                
2           Bo   18.0
3         Cleo   24.0
4          Ana   18.0
['Ana', 'Dee', 'Bo']
        city customer  total
order                       
5      Cairo      Dee   25.0
2       Lima       Bo   18.0
6       Lima       Bo    NaN
3       Oslo     Cleo   24.0
4       Oslo      Ana   18.0
1       Oslo      Ana   10.0
['Dee', 'Cleo']
```

### A realistic one: change what you select

```python "A discount for some"
import pandas as pd

orders = pd.read_csv("orders.csv", sep=";", decimal=",", na_values=["-"], index_col="order")

orders.loc[orders["product"] == "juice", "price"] = 3.2
orders["discount"] = 0.0
orders.loc[orders["amount"] >= 4, "discount"] = 0.1
orders["to_pay"] = (orders["amount"] * orders["price"] * (1 - orders["discount"])).round(2)

print(orders[["customer", "discount", "to_pay"]])
orders.to_csv("invoices.csv")
print(open("invoices.csv", encoding="utf-8").readline().strip())
```
```output
      customer  discount  to_pay
order                           
1          Ana       0.1     9.0
2           Bo       0.0    18.0
3         Cleo       0.0    24.0
4          Ana       0.0    18.0
5          Dee       0.1    22.5
6           Bo       0.0     9.6
order,customer,city,product,amount,price,day,discount,to_pay
```

`df.loc[condition, column] = value` is the safe way to change some of the cells.

> **Try this:** save the file again with semicolons and decimal commas, so that it opens well in that same Excel.

## Common mistakes

### Changing a selection

```python wrong "Nothing happened"
import pandas as pd

df = pd.DataFrame({"name": ["Ana", "Bo"], "points": [5, 9]})
df[df["points"] < 6]["points"] = 6
print(df)
```
```output
main.py:4: ChainedAssignmentError: A value is being set on a copy of a DataFrame or Series through chained assignment.
Such chained assignment never works to update the original DataFrame or Series, because the intermediate object on which we are setting values always behaves as a copy (due to Copy-on-Write).

Try using '.loc[row_indexer, col_indexer] = value' instead, to perform the assignment in a single step.

See the documentation for a more detailed explanation: https://pandas.pydata.org/pandas-docs/stable/user_guide/copy_on_write.html#chained-assignment
  df[df["points"] < 6]["points"] = 6
  name  points
0  Ana       5
1   Bo       9
```

`df[...]` makes a new table, and the change goes into that one. It's gone at the end of the line. Do it in one step, with `loc`:

```python fixed "In one step"
import pandas as pd

df = pd.DataFrame({"name": ["Ana", "Bo"], "points": [5, 9]})
df.loc[df["points"] < 6, "points"] = 6
print(df)
```
```output
  name  points
0  Ana       6
1   Bo       9
```

### Forgetting the brackets

```python wrong "Which comes first?"
import pandas as pd

df = pd.DataFrame({"a": [1, 5, 9]})
print(df[df["a"] > 2 & df["a"] < 8])
```
```output
Traceback (most recent call last):
  File "main.py", line 4, in <module>
    print(df[df["a"] > 2 & df["a"] < 8])
             ^^^^^^^^^^^^^^^^^^^^^^^^^
  (lines inside Python's libraries left out)
ValueError: The truth value of a Series is ambiguous. Use a.empty, a.bool(), a.item(), a.any() or a.all().
```

`&` is worked out before `>`. Put brackets around each condition: `(df["a"] > 2) & (df["a"] < 8)`.

### The slice with loc includes the end

`df.loc[2:4]` gives the labels 2, 3 **and** 4. `df.iloc[2:4]` gives positions 2 and 3, as you're used to in Python.

### The index in the file

If you leave out `index=False`, `to_csv` writes the row numbers as a nameless first column. When you read it again, there's a column called `Unnamed: 0`.

## Exercises

::: exercise filter-orders "Large orders"
Write `large_orders(table, minimum)`. It returns a DataFrame with only the columns `customer` and `total`, for the rows in which `total` is at least `minimum`, highest first.

```starter
import pandas as pd

def large_orders(table, minimum):
    return table

table = pd.DataFrame({"customer": ["Ana", "Bo", "Cleo"], "city": ["Oslo", "Lima", "Oslo"], "total": [10, 40, 25]})
print(large_orders(table, 20))
```
hint: `table.loc[condition, ["customer", "total"]]`
hint: `.sort_values("total", ascending=False)`
```solution
import pandas as pd

def large_orders(table, minimum):
    chosen = table.loc[table["total"] >= minimum, ["customer", "total"]]
    return chosen.sort_values("total", ascending=False)

table = pd.DataFrame({"customer": ["Ana", "Bo", "Cleo"], "city": ["Oslo", "Lima", "Oslo"], "total": [10, 40, 25]})
print(large_orders(table, 20))
```

```tests
_t = pd.DataFrame({"customer": ["Ana", "Bo", "Cleo", "Dee"], "city": ["Oslo", "Lima", "Oslo", "Cairo"], "total": [10, 25, 40, 20]})
_got = large_orders(_t, 20)
# The right columns
assert list(_got.columns) == ["customer", "total"], f"The columns are {list(_got.columns)}."
# The right rows, in the right order
assert _got["customer"].tolist() == ["Cleo", "Bo", "Dee"], f"The customers are {_got['customer'].tolist()}."
# None
assert len(large_orders(_t, 100)) == 0
```
```wrong
import pandas as pd

def large_orders(table, minimum):
    chosen = table.loc[table["total"] > minimum, ["customer", "total"]]
    return chosen.sort_values("total", ascending=False)
```
:::

::: exercise read-options "Read a difficult file"
In `text` there's a file with semicolons, decimal commas, and `n/a` for unknown values. Write `load(text)`, which returns a DataFrame in which `price` is a number and `day` a date. You can read a text as if it were a file with `io.StringIO(text)`.

```starter
import io
import pandas as pd

TEXT = """day;product;price
2026-01-05;tea;2,50
2026-01-06;pie;n/a
"""

def load(text):
    return pd.read_csv(io.StringIO(text))

print(load(TEXT))
```
hint: `sep=";"`, `decimal=","` and `parse_dates=["day"]`.
hint: pandas knows `n/a` as a missing value by itself.
```solution
import io
import pandas as pd

TEXT = """day;product;price
2026-01-05;tea;2,50
2026-01-06;pie;n/a
"""

def load(text):
    return pd.read_csv(io.StringIO(text), sep=";", decimal=",", parse_dates=["day"])

print(load(TEXT))
```

```tests
_d = load(TEXT)
# Three columns
assert list(_d.columns) == ["day", "product", "price"], f"The columns are {list(_d.columns)}."
# The price is a number
assert _d["price"].dtype.kind == "f" and _d["price"].iloc[0] == 2.5, "The price should be a number."
assert _d["price"].isna().tolist() == [False, True], "The price of the pie is unknown."
# The day is a date
assert _d["day"].dtype.kind == "M" and _d["day"].iloc[1].day == 6, "The day should be a date."
```
```wrong
import io
import pandas as pd

TEXT = """day;product;price
2026-01-05;tea;2,50
2026-01-06;pie;n/a
"""

def load(text):
    return pd.read_csv(io.StringIO(text), sep=";")
```
:::

::: exercise raise-low "Raise the low ones"
Write `raise_pay(table)`. It returns a copy in which everyone who earns less than 2000 gets 10 percent more, and everyone in the department `"care"` gets 100 extra on top of that. The column is `pay`.

```starter
import pandas as pd

def raise_pay(table):
    return table.copy()

staff = pd.DataFrame({"name": ["Ana", "Bo", "Cleo"], "department": ["care", "care", "shop"], "pay": [1500.0, 2500.0, 1000.0]})
print(raise_pay(staff))
```
hint: `result.loc[result["pay"] < 2000, "pay"] *= 1.1`
hint: Do the 10 percent first, and then the 100.
```solution
import pandas as pd

def raise_pay(table):
    result = table.copy()
    result.loc[result["pay"] < 2000, "pay"] *= 1.1
    result.loc[result["department"] == "care", "pay"] += 100
    return result

staff = pd.DataFrame({"name": ["Ana", "Bo", "Cleo"], "department": ["care", "care", "shop"], "pay": [1500.0, 2500.0, 1000.0]})
print(raise_pay(staff))
```

```tests
_s = pd.DataFrame({"name": ["Ana", "Bo", "Cleo"], "department": ["care", "care", "shop"], "pay": [1500.0, 2500.0, 1000.0]})
_got = raise_pay(_s)["pay"].round(2).tolist()
# Three people
assert _got == [1750, 2600, 1100], f"I got {_got}."
# Exactly 2000 isn't less than 2000
assert raise_pay(pd.DataFrame({"name": ["x"], "department": ["shop"], "pay": [2000.0]}))["pay"].tolist() == [2000]
# The original stays the same
assert _s["pay"].tolist() == [1500, 2500, 1000], "The original table changed."
```
```wrong
import pandas as pd

def raise_pay(table):
    result = table.copy()
    result.loc[result["department"] == "care", "pay"] += 100
    result.loc[result["pay"] < 2000, "pay"] *= 1.1
    return result
```
:::

## Quiz

```quiz
? What's the difference between `loc` and `iloc`?
- `loc` is for rows, `iloc` for columns :: Both can do both.
+ `loc` works with labels, `iloc` with positions :: The `i` is for integer.
- `iloc` is faster :: That's not what it's about.

? `read_csv` gives one column with everything in it. What's wrong?
- The file is damaged :: It's fine.
+ The separator isn't a comma :: Try `sep=";"`.
- There are too many rows :: That doesn't matter.

? How do you set all negative prices to 0?
- `df[df["price"] < 0]["price"] = 0` :: That changes a temporary table.
+ `df.loc[df["price"] < 0, "price"] = 0` :: Rows and column in one step.
- `df["price"] = 0` :: Then all of them are 0.
```
