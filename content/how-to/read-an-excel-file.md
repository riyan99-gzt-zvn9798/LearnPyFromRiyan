---
title: How do I read an Excel file?
summary: Use `pd.read_excel("file.xlsx")` from pandas. It also needs the package `openpyxl`.
related: 9.5, 11.4, how-to/read-a-csv-file
source: GE099 | Python for Data Analysis, 3rd edition | Wes McKinney | chapter 6, Data Loading, Storage, and File Formats | https://wesmckinney.com/book/accessing-data.html
---

## Short answer

First, once: `python -m pip install pandas openpyxl`.

```local excel.py "Write one, and read it back"
import pandas as pd

table = pd.DataFrame({"product": ["tea", "cake"], "price": [2.5, 18.0]})
table.to_excel("prices.xlsx", sheet_name="June", index=False)

back = pd.read_excel("prices.xlsx", sheet_name="June")
print(back)
```
```output
  product  price
0     tea    2.5
1    cake   18.0
```

## Often useful

- All the sheets at once: `pd.read_excel("prices.xlsx", sheet_name=None)` gives a dictionary with a table for each sheet.
- A few lines of text above the table: `skiprows=3`.
- Only some columns: `usecols="A:C"`.
- Postcodes and phone numbers: `dtype={"postcode": str}`, so that zeros at the beginning aren't lost.

You get the *results* of formulas, not the formulas themselves. If you want to change cells, colours or formulas in an existing file, use `openpyxl` directly. See [[11.4|the guide on office files]].
