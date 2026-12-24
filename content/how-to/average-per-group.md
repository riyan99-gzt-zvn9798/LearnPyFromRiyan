---
title: How do I calculate an average per group?
summary: With pandas, `df.groupby("city")["price"].mean()`. Without it, collect the values in a dictionary of lists.
related: 9.7, 7.3
source: GE099 | Python for Data Analysis, 3rd edition | Wes McKinney | chapter 10, Data Aggregation and Group Operations | https://wesmckinney.com/book/data-aggregation.html
---

## Short answer

```python "With pandas"
import pandas as pd

homes = pd.DataFrame({"city": ["Oslo", "Lima", "Oslo", "Lima"], "price": [300, 120, 340, 100]})
print(homes.groupby("city")["price"].mean())
```
```output
city
Lima    110.0
Oslo    320.0
Name: price, dtype: float64
```

Instead of `mean`, you can also use `sum`, `max`, `median` or `size` (how many). Several at once: `.agg(["mean", "size"])`.

## Without pandas

```python "With a dictionary of lists"
from collections import defaultdict
from statistics import mean

homes = [("Oslo", 300), ("Lima", 120), ("Oslo", 340), ("Lima", 100)]

prices = defaultdict(list)
for city, price in homes:
    prices[city].append(price)

print({city: mean(values) for city, values in prices.items()})
```
```output
{'Oslo': 320, 'Lima': 110}
```

For a few hundred rows, this is just as good, and you don't have to install anything.
