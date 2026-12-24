---
id: 9.4
title: Series and DataFrames
summary: Tables with names for the rows and columns: the heart of pandas.
before: NumPy arrays (lesson 9.1) and dictionaries (lesson 3.5)
related: 4.6, 9.1, 9.5, 9.6
source: GE099 | Python for Data Analysis, 3rd edition | Wes McKinney | chapter 5, Getting Started with pandas | https://wesmckinney.com/book/pandas-basics.html
source: PA003 | pandas documentation | the pandas development team | 10 minutes to pandas, and Intro to data structures | https://pandas.pydata.org/docs/user_guide/10min.html
---

## What it is and when to use it

NumPy knows numbers and positions. But your data has names: columns called "price" and "city", rows with a date. And some columns are text, others are numbers. **pandas** is made for that. It's like a spreadsheet, but in code: everything you do is written down, and you can do it again tomorrow with new data.

There are two types:

- A **DataFrame** is a table: rows, and columns with names.
- A **Series** is one column (or one row): values with a label for each.

The labels of the rows are called the **index**. If you don't give any, they're 0, 1, 2 and so on.

You'd use pandas for everything that you'd use a spreadsheet for, and that has to be repeated, or is too large, or has to be checked.

Install it with `python -m pip install pandas`.

## The syntax

```syntax
import pandas as pd

shop = pd.DataFrame({
    "product": ["tea", "cake", "pie"],
    "price": [2.5, 18.0, 12.0],
    "stock": [40, 3, 7],
})
prices = shop["price"]
shop["value"] = shop["price"] * shop["stock"]
---
import pandas as pd :: Everyone calls it `pd`.
pd.DataFrame({ :: Makes a table from a dictionary: the keys are the columns.
shop["price"] :: One column. That's a Series.
shop["value"] = :: A new column. It's calculated for all the rows at once.
```

### Get to know a table

| Code | Shows |
|---|---|
| `df.head(3)` | the first 3 rows |
| `df.shape` | rows and columns |
| `df.columns` | the names of the columns |
| `df.dtypes` | the type of each column |
| `df.info()` | types and missing values |
| `df.describe()` | count, average, lowest, highest ... |
| `df["city"].value_counts()` | how often each value occurs |

## Examples

### Your first table

```python "Look at it"
import pandas as pd

shop = pd.DataFrame({
    "product": ["tea", "cake", "pie", "juice"],
    "price": [2.5, 18.0, 12.0, 3.2],
    "stock": [40, 3, 7, 25],
})
print(shop)
print(shop.shape, list(shop.columns))
print(shop["price"].mean())
```
```output
  product  price  stock
0     tea    2.5     40
1    cake   18.0      3
2     pie   12.0      7
3   juice    3.2     25
(4, 3) ['product', 'price', 'stock']
8.925
```

The numbers on the left are the index. They aren't a column.

### New columns

```python "Calculated for every row"
import pandas as pd

shop = pd.DataFrame({
    "product": ["tea", "cake", "pie"],
    "price": [2.5, 18.0, 12.0],
    "stock": [40, 3, 7],
})
shop["value"] = shop["price"] * shop["stock"]
shop["name"] = shop["product"].str.capitalize()
shop["low"] = shop["stock"] < 10
print(shop)
print("Total value:", shop["value"].sum())
print("Low on stock:", shop["low"].sum(), "products")
```
```output
  product  price  stock  value  name    low
0     tea    2.5     40  100.0   Tea  False
1    cake   18.0      3   54.0  Cake   True
2     pie   12.0      7   84.0   Pie   True
Total value: 238.0
Low on stock: 2 products
```

For texts, there's `.str`, with the string methods you know: `.str.upper()`, `.str.contains("tea")`, `.str.replace(...)`. They work on the whole column.

### Labels that mean something

```python "An index of names"
import pandas as pd

population = pd.Series({"Oslo": 0.7, "Lima": 11.0, "Cairo": 22.6}, name="millions")
print(population)
print(population["Lima"], population.idxmax())

growth = pd.Series({"Cairo": 0.4, "Oslo": 0.01, "Paris": 0.02})
print(population + growth)
```
```output
Oslo      0.7
Lima     11.0
Cairo    22.6
Name: millions, dtype: float64
11.0 Cairo
Cairo    23.00
Lima       NaN
Oslo      0.71
Paris      NaN
dtype: float64
```

Look at the last part. pandas doesn't add the first to the first. It looks for the **same label**. The order doesn't matter. If a label is missing on one side, the result is `NaN`: unknown. That's a great protection against rows that got mixed up.

### A realistic one: a first look at new data

```given bikes.csv "The file bikes.csv"
station,date,bikes,weather
Park,2026-06-01,120,sun
Park,2026-06-02,45,rain
Harbour,2026-06-01,310,sun
Harbour,2026-06-02,150,rain
Harbour,2026-06-03,290,sun
Zoo,2026-06-01,80,sun
```

```python "Five questions to ask any table"
import pandas as pd

rides = pd.read_csv("bikes.csv")

print("1. How large is it?", rides.shape)
print("2. What does it look like?")
print(rides.head(3))
print("3. What types are they?")
print(rides.dtypes)
print("4. What are the numbers like?")
print(rides["bikes"].describe().round(1))
print("5. Which values occur?")
print(rides["station"].value_counts())
```
```output
1. How large is it? (6, 4)
2. What does it look like?
   station        date  bikes weather
0     Park  2026-06-01    120     sun
1     Park  2026-06-02     45    rain
2  Harbour  2026-06-01    310     sun
3. What types are they?
station      str
date         str
bikes      int64
weather      str
dtype: object
4. What are the numbers like?
count      6.0
mean     165.8
std      110.0
min       45.0
25%       90.0
50%      135.0
75%      255.0
max      310.0
Name: bikes, dtype: float64
5. Which values occur?
station
Harbour    3
Park       2
Zoo        1
Name: count, dtype: int64
```

Always do this first. You see at once if the date is still text (it is here), if a number is impossibly high, or if "Harbour" is also spelled "harbor" somewhere.

> **Try this:** what does `rides.describe(include="all")` add?

## Common mistakes

### One bracket or two?

```python "A Series or a DataFrame"
import pandas as pd

shop = pd.DataFrame({"product": ["tea", "cake"], "price": [2.5, 18.0], "stock": [40, 3]})
print(type(shop["price"]).__name__)
print(type(shop[["price"]]).__name__)
print(shop[["product", "price"]])
```
```output
Series
DataFrame
  product  price
0     tea    2.5
1    cake   18.0
```

With a name you get one column, a Series. With a **list** of names, you get a DataFrame, also if there's only one name in the list.

### Columns of different lengths

```python wrong "It doesn't fit"
import pandas as pd

pd.DataFrame({"product": ["tea", "cake"], "price": [2.5, 18.0, 12.0]})
```
```output
Traceback (most recent call last):
  File "main.py", line 3, in <module>
    pd.DataFrame({"product": ["tea", "cake"], "price": [2.5, 18.0, 12.0]})
    ~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  (lines inside Python's libraries left out)
ValueError: All arrays must be of the same length
```

Each column needs a value for every row. Use `None` for what you don't know.

### A name that isn't there

```python wrong "Which column?"
import pandas as pd

shop = pd.DataFrame({"product": ["tea"], "price ": [2.5]})
print(shop["price"])
```
```output
Traceback (most recent call last):
  (lines inside Python's libraries left out)
KeyError: 'price'

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  File "main.py", line 4, in <module>
    print(shop["price"])
          ~~~~^^^^^^^^^
  (lines inside Python's libraries left out)
KeyError: 'price'
```

The last line of the error says which name pandas couldn't find. Here the column is called `"price "`, with a space at the end. That happens a lot in files from others. `print(list(shop.columns))` shows it, and `shop.columns = shop.columns.str.strip()` repairs it.

### A loop over the rows

`for i, row in df.iterrows()` is slow, and nearly always unnecessary. Think in columns: `df["total"] = df["price"] * df["amount"]`.

## Exercises

::: exercise make-frame "Make a table"
Write `marks_table(names, maths, english)`. It gets three lists, and returns a DataFrame with the columns `name`, `maths`, `english` and `average`.

```starter
import pandas as pd

def marks_table(names, maths, english):
    return pd.DataFrame({"name": names})

print(marks_table(["Ana", "Bo"], [8, 6], [7, 9]))
```
hint: First make a DataFrame with three columns.
hint: `table["average"] = (table["maths"] + table["english"]) / 2`
```solution
import pandas as pd

def marks_table(names, maths, english):
    table = pd.DataFrame({"name": names, "maths": maths, "english": english})
    table["average"] = (table["maths"] + table["english"]) / 2
    return table

print(marks_table(["Ana", "Bo"], [8, 6], [7, 9]))
```

```tests
_t = marks_table(["Ana", "Bo"], [8, 6], [9, 7])
# The right columns
assert list(_t.columns) == ["name", "maths", "english", "average"], f"The columns are {list(_t.columns)}."
# The averages
assert _t["average"].tolist() == [8.5, 6.5], f"The averages are {_t['average'].tolist()}."
assert marks_table(["x"], [10], [5])["average"].tolist() == [7.5]
```
```wrong
import pandas as pd

def marks_table(names, maths, english):
    table = pd.DataFrame({"name": names, "maths": maths, "english": english})
    table["average"] = (table["maths"].mean() + table["english"].mean()) / 2
    return table
```
:::

::: exercise text-column "Tidy up a text column"
Write `tidy(table)`. It returns a copy of the table in which the texts in the column `city` have no spaces around them, and start with a capital, with the rest in small letters. The original stays the same.

```starter
import pandas as pd

def tidy(table):
    return table

print(tidy(pd.DataFrame({"city": [" oslo", "LIMA "], "n": [1, 2]})))
```
hint: `table.copy()` makes a copy.
hint: `.str.strip()` and then `.str.capitalize()`.
```solution
import pandas as pd

def tidy(table):
    result = table.copy()
    result["city"] = result["city"].str.strip().str.capitalize()
    return result

print(tidy(pd.DataFrame({"city": [" oslo", "LIMA "], "n": [1, 2]})))
```

```tests
_t = pd.DataFrame({"city": [" oslo", "LIMA ", "Cairo"], "n": [1, 2, 3]})
_got = tidy(_t)
# Tidy names
assert _got["city"].tolist() == ["Oslo", "Lima", "Cairo"], f"I got {_got['city'].tolist()}."
# The rest is still there
assert _got["n"].tolist() == [1, 2, 3]
# The original stays the same
assert _t["city"].tolist() == [" oslo", "LIMA ", "Cairo"], "The original table changed."
```
```wrong
import pandas as pd

def tidy(table):
    table["city"] = table["city"].str.strip().str.capitalize()
    return table
```
:::

::: exercise align-stock "Two lists of stock"
`shop` and `store` are Series with product names as labels. Write `total_stock(shop, store)`. It returns a Series with the stock of both together, for **all** products. If a product is missing in one of them, it counts as 0.

```starter
import pandas as pd

def total_stock(shop, store):
    return shop + store

print(total_stock(pd.Series({"tea": 5, "pie": 2}), pd.Series({"tea": 40, "cake": 10})))
```
hint: `shop + store` gives `NaN` for what's missing on one side.
hint: `shop.add(store, fill_value=0)` does the same, and uses 0 for what's missing.
```solution
import pandas as pd

def total_stock(shop, store):
    return shop.add(store, fill_value=0)

print(total_stock(pd.Series({"tea": 5, "pie": 2}), pd.Series({"tea": 40, "cake": 10})))
```

```tests
_got = total_stock(pd.Series({"tea": 5, "pie": 2}), pd.Series({"tea": 40, "cake": 10}))
# All three products
assert _got.to_dict() == {"cake": 10, "pie": 2, "tea": 45}, f"I got {_got.to_dict()}."
# The order doesn't matter
assert total_stock(pd.Series({"a": 1, "b": 2}), pd.Series({"b": 20, "a": 10})).to_dict() == {"a": 11, "b": 22}
```
```wrong
import pandas as pd

def total_stock(shop, store):
    return (shop + store).fillna(0)
```
:::

## Quiz

```quiz
? What's the index of a DataFrame?
- The first column :: It's shown on the left, but it isn't a column.
+ The labels of the rows :: Numbers from 0, unless you choose something else.
- A list of the columns :: That's `df.columns`.

? What do you get from `df["price"]`?
- A list :: It's more than that.
+ A Series: one column with its labels :: With `df[["price"]]`, you'd get a DataFrame.
- The first row :: That's `df.iloc[0]`, in the next lesson.

? You add two Series with the same labels in a different order. What happens?
- The first is added to the first :: That's how NumPy does it.
+ Values with the same label are added :: So the order doesn't matter.
- An error :: It works fine.
```
