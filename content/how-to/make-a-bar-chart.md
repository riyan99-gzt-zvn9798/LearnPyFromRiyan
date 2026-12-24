---
title: How do I make a bar chart?
summary: Use `ax.bar(names, values)` from Matplotlib, or `ax.barh` for lying bars.
related: 9.10, 9.11
source: GE099 | Python for Data Analysis, 3rd edition | Wes McKinney | chapter 9, Plotting and Visualization | https://wesmckinney.com/book/plotting-and-visualization.html
---

## Short answer

```python "With the numbers above the bars"
import matplotlib.pyplot as plt

sales = {"tea": 420, "cake": 180, "pie": 260}

fig, ax = plt.subplots(figsize=(4.5, 2.8))
bars = ax.bar(list(sales), list(sales.values()))
ax.bar_label(bars)
ax.set_title("Tea sells best")
plt.show()
```
```output

```

On your own computer, install it first: `python -m pip install matplotlib`.

## Save it as a picture

```still "Before plt.show()"
fig.savefig("sales.png", dpi=200, bbox_inches="tight")
```

## Often useful

- Long names: `ax.barh(names, values)` makes lying bars.
- Largest first: sort the data before you draw it.
- Two bars next to each other: `df.plot.bar()`, with a pandas DataFrame that has two columns.
- One bar in another colour: `color=["0.7", "tab:blue", "0.7"]`.

Always let bars begin at 0. Lesson [[9.11|9.11]] shows why.
