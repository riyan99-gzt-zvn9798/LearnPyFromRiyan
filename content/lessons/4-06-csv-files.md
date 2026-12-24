---
id: 4.6
title: CSV files
summary: Read and write tables that also open in Excel or Google Sheets.
before: reading files (lesson 4.3), dictionaries and lists of dictionaries
related: 4.3, 4.7, 3.8, 9.7
source: GE011 | Automate the Boring Stuff with Python | Al Sweigart | chapter 18, CSV, JSON, and XML Files | https://automatetheboringstuff.com/3e/chapter18.html
source: GE093 | Python documentation | Python Software Foundation | library, csv | https://docs.python.org/3/library/csv.html
---

## What it is and when to use it

A **CSV file** is a table as plain text. Every line is a row, and commas separate the columns. Banks, shops, schools and nearly every spreadsheet program can make one, so it's the most common way to get a table into Python, or out of it.

CSV looks so simple that you might think `line.split(",")` is enough. It isn't: a cell can hold a comma, or even a new line. The module `csv` knows the rules.

For large tables with a lot of calculating, there's a stronger tool: pandas, in module 9.

## The syntax

### Read

```syntax
import csv

with open("sales.csv", encoding="utf-8", newline="") as file:
    for row in csv.DictReader(file):
        print(row["product"], int(row["amount"]))
---
import csv :: The module comes with Python.
newline="" :: Leaves the line endings to `csv`. Always write it when you open a CSV file.
csv.DictReader(file) :: Takes the column names from the first line, and gives every other row as a dictionary.
row["product"] :: The cell in the column `product`.
int(row["amount"]) :: Everything comes in as text. Make numbers of it yourself.
```

### Write

```syntax
with open("out.csv", "w", encoding="utf-8", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=["name", "points"])
    writer.writeheader()
    writer.writerows(rows)
---
csv.DictWriter(file, fieldnames=["name", "points"]) :: The columns, in the order you want.
writer.writeheader() :: Writes the line with the column names.
writer.writerows(rows) :: Writes a list of dictionaries. For one row, there's `writer.writerow(row)`.
```

If a file has no line with names, use `csv.reader(file)` and `csv.writer(file)`. Then a row is a list, and you count the columns yourself.

## Examples

```given sales.csv "The file sales.csv"
date,product,amount,price
2026-12-01,tea,3,2.50
2026-12-01,"cake, large",1,18.00
2026-12-02,tea,2,2.50
2026-12-03,juice,4,1.95
```

Look at the second row. The cell holds a comma, so it's between quotes.

### Read the rows

```python "Dictionaries, with text in them"
import csv

with open("sales.csv", encoding="utf-8", newline="") as file:
    rows = list(csv.DictReader(file))

print(len(rows), "rows")
print(rows[0])
print(rows[1]["product"])
```
```output
4 rows
{'date': '2026-12-01', 'product': 'tea', 'amount': '3', 'price': '2.50'}
cake, large
```

`list(...)` reads everything at once, so that you can close the file and go on working with the rows.

### Calculate per group

```python "Turnover per product"
import csv

turnover = {}
with open("sales.csv", encoding="utf-8", newline="") as file:
    for row in csv.DictReader(file):
        money = int(row["amount"]) * float(row["price"])
        turnover[row["product"]] = turnover.get(row["product"], 0) + money

for product, money in sorted(turnover.items(), key=lambda pair: pair[1], reverse=True):
    print(f"{product:12} {money:6.2f}")
```
```output
cake, large   18.00
tea           12.50
juice          7.80
```

### Write a table

```python "Quotes where they're needed"
import csv

people = [
    {"name": "Ana", "city": "Lima"},
    {"name": "Bo", "city": "Paris, France"},
]

with open("people.csv", "w", encoding="utf-8", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=["name", "city"])
    writer.writeheader()
    writer.writerows(people)

with open("people.csv", encoding="utf-8") as file:
    print(file.read())
```
```output
name,city
Ana,Lima
Bo,"Paris, France"
```

You don't have to think about the comma in "Paris, France". The writer puts quotes around it.

### A realistic one: check a table before you use it

```python "Good rows and bad rows"
import csv
import io

text = """name,age
Ana,31
Bo,unknown
,45
Cleo,28
"""

good, bad = [], []
for number, row in enumerate(csv.DictReader(io.StringIO(text)), start=2):
    try:
        row["age"] = int(row["age"])
        if not row["name"]:
            raise ValueError("no name")
    except ValueError as problem:
        bad.append(f"line {number}: {problem}")
    else:
        good.append(row)

print("Average age:", sum(row["age"] for row in good) / len(good))
print(*bad, sep="\n")
```
```output
Average age: 29.5
line 3: invalid literal for int() with base 10: 'unknown'
line 4: no name
```

`io.StringIO(text)` makes something out of a string that behaves like an open file. That's useful for trying things out. The numbering starts at 2, because line 1 holds the names.

> **Try this:** write the good rows to a new CSV file, with an extra column `adult` that says yes or no.

## Common mistakes

### Splitting on commas

```python wrong "Too many pieces"
line = '2026-12-01,"cake, large",1,18.00'
print(line.split(","))
```
```output
['2026-12-01', '"cake', ' large"', '1', '18.00']
```

```python fixed "csv knows the quotes"
import csv

line = '2026-12-01,"cake, large",1,18.00'
print(next(csv.reader([line])))
```
```output
['2026-12-01', 'cake, large', '1', '18.00']
```

`next(...)` takes the first row. `csv.reader` accepts a list of lines too, not only a file.

### Calculating with text

```python wrong "Longer, not more"
row = {"product": "tea", "amount": "3"}
print(row["amount"] * 2)
```
```output
33
```

Everything in a CSV file is text. Use `int(...)` or `float(...)` first.

### Semicolons

In many countries, the comma is used in numbers, such as `2,50`. Excel then saves CSV files with a `;` between the columns:

```python wrong "One big column"
import csv

lines = ["product;price", "tea;2,50"]
print(list(csv.DictReader(lines)))
```
```output
[{'product;price': 'tea;2', None: ['50']}]
```

```python fixed "Say which sign it is"
import csv

lines = ["product;price", "tea;2,50"]
for row in csv.DictReader(lines, delimiter=";"):
    print(row["product"], float(row["price"].replace(",", ".")))
```
```output
tea 2.5
```

### Empty lines between the rows

If Excel shows an empty row after every row, you forgot `newline=""` when you opened the file for writing on Windows.

And if Excel shows strange letters, save with `encoding="utf-8-sig"`. That puts a mark at the start by which Excel recognises UTF-8.

## Exercises

::: exercise total-amount "How many teas?"
Write `total_amount(name, product)`. It reads the CSV file and returns how many of this product were sold in all. For tea in `sales.csv`, that's 5.

```starter
import csv

def total_amount(name, product):
    return 0

print(total_amount("sales.csv", "tea"))
```
hint: Loop over `csv.DictReader(file)`, and use `if` to pick the right rows.
hint: `row["amount"]` is text.
```solution
import csv

def total_amount(name, product):
    total = 0
    with open(name, encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            if row["product"] == product:
                total += int(row["amount"])
    return total

print(total_amount("sales.csv", "tea"))
```

```tests
# 5 teas
assert total_amount("sales.csv", "tea") == 5, f"I got {total_amount('sales.csv', 'tea')!r}."
# The one with a comma in its name
assert total_amount("sales.csv", "cake, large") == 1, f"For 'cake, large' I got {total_amount('sales.csv', 'cake, large')!r}."
# A product that wasn't sold
assert total_amount("sales.csv", "cola") == 0
```
```wrong
import csv

def total_amount(name, product):
    total = 0
    with open(name, encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            if row["product"] == product:
                total += 1
    return total
```
:::

::: exercise write-scores "Save the scores"
Write `save_scores(name, scores)`. `scores` is a dictionary such as `{"Ana": 12, "Bo": 9}`. Write a CSV file with the columns `name` and `points`, with the highest score first.

```starter
import csv

def save_scores(name, scores):
    pass

save_scores("scores.csv", {"Bo": 9, "Ana": 12})
```
hint: `sorted(scores.items(), key=lambda pair: pair[1], reverse=True)` gives the pairs in the right order.
hint: With `csv.writer`, first write the row `["name", "points"]`.
```solution
import csv

def save_scores(name, scores):
    pairs = sorted(scores.items(), key=lambda pair: pair[1], reverse=True)
    with open(name, "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["name", "points"])
        writer.writerows(pairs)

save_scores("scores.csv", {"Bo": 9, "Ana": 12})
with open("scores.csv", encoding="utf-8") as file:
    print(file.read())
```

```tests
# The rows are right, with the best one first
save_scores("_s.csv", {"Bo": 9, "Ana": 12, "Cleo, Jr.": 10})
with open("_s.csv", encoding="utf-8", newline="") as _file:
    _rows = list(csv.reader(_file))
assert _rows[:1] == [["name", "points"]], f"The first row is {_rows[:1]}."
assert _rows[1:] == [["Ana", "12"], ["Cleo, Jr.", "10"], ["Bo", "9"]], f"The other rows are {_rows[1:]}."
```
```wrong
import csv

def save_scores(name, scores):
    with open(name, "w", encoding="utf-8") as file:
        file.write("name,points\n")
        for person, points in scores.items():
            file.write(f"{person},{points}\n")
```
:::

::: exercise add-column "A new column"
Write `with_totals(name, target)`. It reads the sales, and writes them to a new CSV file with one more column, `total`: the amount times the price, with two decimals.

```starter
import csv

def with_totals(name, target):
    pass

with_totals("sales.csv", "totals.csv")
```
hint: Read all the rows into a list first. Then give every row a new key: `row["total"] = ...`.
hint: `f"{number:.2f}"` gives two decimals. The names of the columns are the keys of the first row: `list(rows[0])`.
```solution
import csv

def with_totals(name, target):
    with open(name, encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    for row in rows:
        row["total"] = f"{int(row['amount']) * float(row['price']):.2f}"
    with open(target, "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

with_totals("sales.csv", "totals.csv")
with open("totals.csv", encoding="utf-8") as file:
    print(file.read())
```

```tests
# The new file has the old columns and the new one
with_totals("sales.csv", "_t.csv")
with open("_t.csv", encoding="utf-8", newline="") as _file:
    _rows = list(csv.DictReader(_file))
assert _rows and list(_rows[0]) == ["date", "product", "amount", "price", "total"], f"The columns are {list(_rows[0]) if _rows else 'missing'}."
# The totals are right
assert [_row["total"] for _row in _rows] == ["7.50", "18.00", "5.00", "7.80"], f"The totals are {[_row['total'] for _row in _rows]}."
```
```wrong
import csv

def with_totals(name, target):
    with open(name, encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    for row in rows:
        row["total"] = int(row["amount"]) * float(row["price"])
    with open(target, "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
```
:::

## Quiz

```quiz
? What does this print?
| import csv
| row = next(csv.DictReader(["name,age", "Ana,31"]))
| print(row["age"] + "1")
- `32` :: The cell is text, so `+` joins it.
+ `311` :: `"31" + "1"`. Everything from a CSV file is text.
- `age1` :: The first line gives the keys, not the values.

? Why not use `line.split(",")`?
- It's slower :: That isn't the point.
+ A cell can have a comma in it :: Then there are quotes around it, and `split` doesn't know that.
- It doesn't work for numbers :: It gives text, but so does `csv`.

? A CSV file has `;` between its columns. What do you write?
- `csv.DictReader(file, ";")` :: The second argument is the list of column names.
+ `csv.DictReader(file, delimiter=";")` :: The delimiter is the sign between the cells.
- `csv.DictReader(file.replace(";", ","))` :: A file has no `replace`, and it would break the numbers.
```
