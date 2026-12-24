---
title: How do I deal with missing values in a table?
summary: Count them with `df.isna().sum()`, then use `dropna(subset=...)` or `fillna(...)`.
related: 9.6
source: GE099 | Python for Data Analysis, 3rd edition | Wes McKinney | chapter 7, Data Cleaning and Preparation | https://wesmckinney.com/book/data-cleaning.html
---

## Short answer

```python "Count, throw away, or fill in"
import pandas as pd

people = pd.DataFrame({"name": ["Ana", "Bo", None], "age": [31, None, 28]})

print(people.isna().sum())
print(people.dropna(subset=["name"]))
print(people["age"].fillna(people["age"].median()).tolist())
```
```output
name    1
age     1
dtype: int64
  name   age
0  Ana  31.0
1   Bo   NaN
[31.0, 29.5, 28.0]
```

## Which one do you choose?

- **Throw the row away** if the thing you need is missing, and it's only about a few rows.
- **Fill in** a middle value if the rest of the row is too valuable to lose. Then also add a column that says that it was filled in.
- **Leave it empty** if "unknown" is an answer too. `mean`, `sum` and `max` in pandas skip empty cells.

Don't fill in 0, unless it really means zero. It pulls the average down.

`people["age"] == None` doesn't find anything. Use `isna()`. Lesson [[9.6|9.6]] tells you more.
