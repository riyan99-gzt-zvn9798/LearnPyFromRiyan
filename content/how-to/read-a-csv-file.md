---
title: How do I read a CSV file?
summary: Use `csv.DictReader`. Every row becomes a dictionary with the column names as keys.
related: 4.6, 9.7, how-to/read-a-file
source: GE093 | Python documentation | Python Software Foundation | library, csv | https://docs.python.org/3/library/csv.html
---

## Short answer

```given people.csv "The file people.csv"
name,city,age
Ana,Lima,31
Bo,"Paris, France",28
```

```python "One dictionary per row"
import csv

with open("people.csv", encoding="utf-8", newline="") as file:
    people = list(csv.DictReader(file))

for person in people:
    print(person["name"], "lives in", person["city"])
print("Total age:", sum(int(person["age"]) for person in people))
```
```output
Ana lives in Lima
Bo lives in Paris, France
Total age: 59
```

Every cell is text, so make numbers of the ages yourself.

## Without column names

```python "Rows as lists"
import csv

with open("people.csv", encoding="utf-8", newline="") as file:
    rows = list(csv.reader(file))

print(rows[0])
print(rows[1])
```
```output
['name', 'city', 'age']
['Ana', 'Lima', '31']
```

## With semicolons

Files from Excel often have `;` between the columns. Write `csv.DictReader(file, delimiter=";")`. If the name of the first column looks strange, open the file with `encoding="utf-8-sig"`.

## Large tables

With thousands of rows and a lot of calculating, pandas is quicker: `pandas.read_csv("people.csv")`. That's in module 9.
