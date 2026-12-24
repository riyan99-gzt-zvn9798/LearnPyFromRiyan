---
id: 9.10
title: Charts with Matplotlib
summary: Draw lines, bars, dots and distributions, and save them as a picture.
before: lists, NumPy arrays (lesson 9.1) and DataFrames (lesson 9.4)
related: 9.4, 9.9, 9.11, 9.12
source: GE099 | Python for Data Analysis, 3rd edition | Wes McKinney | chapter 9, Plotting and Visualization | https://wesmckinney.com/book/plotting-and-visualization.html
source: GE097 | Python Data Science Handbook | Jake VanderPlas | Simple Line Plots | https://jakevdp.github.io/PythonDataScienceHandbook/04.01-simple-line-plots.html
---

## What it is and when to use it

A column of a hundred numbers tells you nothing. Draw a line through them, and you see in a second that it goes up, with a dip in summer. People are good at seeing shapes, and bad at reading tables.

**Matplotlib** is the oldest and best known package for charts in Python. You'll use it for two things:

- **For yourself**, to get to know your data. Quick, ugly, a dozen in a row.
- **For others**, to show what you've found. Then every detail counts. That's [[9.11|the next lesson]].

Install it with `python -m pip install matplotlib`.

## The syntax

```syntax
import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(5, 3))
ax.plot([1, 2, 3], [4, 9, 6], label="Oslo")
ax.set_title("Visitors")
ax.set_xlabel("week")
ax.legend()
plt.show()
---
import matplotlib.pyplot as plt :: Everyone calls it `plt`.
fig, ax = plt.subplots(figsize=(5, 3)) :: `fig` is the sheet of paper, and `ax` the drawing on it. The size is in inches: width and height.
ax.plot([1, 2, 3], [4, 9, 6], label="Oslo") :: A line: first the positions across, and then the heights.
ax.set_title("Visitors") :: Also: `set_ylabel`, `set_ylim(0, 10)`.
ax.legend() :: Shows the labels.
plt.show() :: Shows the chart: in a window on your computer, and below the output here.
```

`fig.savefig("chart.png", dpi=200, bbox_inches="tight")` saves it. Use `.svg` or `.pdf` for print: those stay sharp at any size. Save it **before** `plt.show()`.

### Which one draws what?

| Code | Draws |
|---|---|
| `ax.plot(x, y)` | a line: how something changes |
| `ax.bar(names, values)` | bars: comparing amounts |
| `ax.barh(names, values)` | the same, lying down: for long names |
| `ax.scatter(x, y)` | dots: do two things go together? |
| `ax.hist(values, bins=20)` | a distribution: how often does it occur? |

You'll also see `plt.plot(...)` without an `ax`. It's shorter, and draws on "the latest chart". With more than one chart, that gets confusing, so use `ax`.

## Examples

### A line

```python "Two cities"
import matplotlib.pyplot as plt

weeks = [1, 2, 3, 4, 5, 6]
oslo = [120, 135, 128, 160, 172, 190]
lima = [90, 95, 110, 108, 125, 122]

fig, ax = plt.subplots(figsize=(5, 3))
ax.plot(weeks, oslo, marker="o", label="Oslo")
ax.plot(weeks, lima, marker="o", label="Lima")
ax.set_title("Visitors per week")
ax.set_xlabel("week")
ax.set_ylim(bottom=0)
ax.legend()
plt.show()
```
```output

```

Call `ax.plot` twice, and you get two lines in the same drawing, each with its own colour.

### Bars

```python "Sorted, and with the numbers"
import matplotlib.pyplot as plt

sales = {"tea": 420, "cake": 180, "pie": 260, "juice": 90}
sales = dict(sorted(sales.items(), key=lambda item: item[1]))

fig, ax = plt.subplots(figsize=(5, 2.6))
bars = ax.barh(list(sales), list(sales.values()))
ax.bar_label(bars, padding=3)
ax.set_title("Sold in June")
ax.spines[["top", "right"]].set_visible(False)
plt.show()
```
```output

```

Lying bars are easier to read, because the names have room. Sorting them turns a list of loose facts into an order. The **spines** are the four lines around the drawing. You can miss two of them.

### Straight from pandas

```python "One line per column"
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

rng = np.random.default_rng(4)
days = pd.date_range("2026-01-01", periods=120, freq="D")
heat = pd.DataFrame({"temperature": np.linspace(-2, 14, 120) + rng.normal(0, 3, 120)}, index=days)
heat["average of 14 days"] = heat["temperature"].rolling(14).mean()

ax = heat.plot(figsize=(5, 3), color=["lightgray", "tab:blue"])
ax.set_title("It's getting warmer")
ax.set_ylabel("degrees")
plt.show()
```
```output

```

`df.plot()` uses Matplotlib, and gives you the `ax` back. So you can go on with everything from this lesson. pandas also writes sensible dates below it.

### A realistic one: four looks at the same data

```python "Get to know your data"
import matplotlib.pyplot as plt
import numpy as np

rng = np.random.default_rng(7)
size = rng.uniform(40, 150, 80)                          # square metres
price = 60 + 2.4 * size + rng.normal(0, 35, 80)          # thousands (made-up data)
district = rng.choice(["north", "south", "west"], 80, p=[0.5, 0.3, 0.2])

fig, axes = plt.subplots(2, 2, figsize=(6, 5))

axes[0, 0].hist(price, bins=12)
axes[0, 0].set_title("How are the prices spread?")

axes[0, 1].scatter(size, price, s=12)
axes[0, 1].set_title("Do larger homes cost more?")

names, counts = np.unique(district, return_counts=True)
axes[1, 0].bar(names, counts)
axes[1, 0].set_title("How many in each district?")

axes[1, 1].boxplot([price[district == name] for name in names], tick_labels=names)
axes[1, 1].set_title("Which district is dearest?")

fig.tight_layout()
plt.show()
```
```output

```

`plt.subplots(2, 2)` gives a small table of drawings. The titles are the questions that you ask your data. In the **box plot** at the bottom right, the box holds the middle half of the values, and the line in it is the median. The whiskers reach to the lowest and highest, and a value that's very far away gets a circle of its own. `tight_layout` keeps the titles from running into each other.

> **Try this:** give each district its own colour in the scatter plot, with a loop and a `label`.

## Common mistakes

### Nothing appears

In a program of your own, you need `plt.show()`, or `fig.savefig(...)`. Without one of them, the chart is made and thrown away. In a Jupyter notebook, it appears by itself.

### Everything in one drawing

```python wrong "Bars on top of a line"
import matplotlib.pyplot as plt

plt.figure(figsize=(4, 2.2))
plt.plot([1, 2, 3], [10, 20, 15])
plt.bar([1, 2, 3], [300, 200, 100])
plt.show()
```
```output

```

Without a new `plt.subplots()`, the bars land in the same chart as the line, and the line is crushed. Begin each chart with `fig, ax = plt.subplots()`.

### Lines between things without an order

```python wrong "What's between tea and pie?"
import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(4, 2.2))
ax.plot(["tea", "pie", "cake"], [42, 26, 18])
plt.show()
```
```output

```

A line says: there's something in between, and it goes from here to there. That's right for time, not for products. Use bars.

### Dates as text

If your dates are texts, Matplotlib writes every single one below the axis, on top of each other. Make real dates of them first, with `pd.to_datetime` ([[9.9|lesson 9.9]]).

## Exercises

In these exercises, your function returns `ax`. The checks look at what's in the drawing.

::: exercise first-line "Your first chart"
Write `draw(days, sales)`. It draws a line, with the title `"Sales"`, and `"day"` below the horizontal axis. Return `ax`.

```starter
import matplotlib.pyplot as plt

def draw(days, sales):
    fig, ax = plt.subplots(figsize=(4, 2.5))
    return ax

draw([1, 2, 3], [5, 9, 7])
plt.show()
```
hint: `ax.plot(days, sales)`, `ax.set_title(...)` and `ax.set_xlabel(...)`.
```solution
import matplotlib.pyplot as plt

def draw(days, sales):
    fig, ax = plt.subplots(figsize=(4, 2.5))
    ax.plot(days, sales)
    ax.set_title("Sales")
    ax.set_xlabel("day")
    return ax

draw([1, 2, 3], [5, 9, 7])
plt.show()
```

```tests
_ax = draw([1, 2, 4], [5, 9, 7])
# There's one line, with the right numbers
assert len(_ax.lines) == 1, f"There are {len(_ax.lines)} lines in the drawing."
assert list(_ax.lines[0].get_xdata()) == [1, 2, 4] and list(_ax.lines[0].get_ydata()) == [5, 9, 7], "The line doesn't go through the right points."
# The title
assert _ax.get_title() == "Sales", f"The title is {_ax.get_title()!r}."
# Below the axis
assert _ax.get_xlabel() == "day", f"Below the axis it says {_ax.get_xlabel()!r}."
```
```wrong
import matplotlib.pyplot as plt

def draw(days, sales):
    fig, ax = plt.subplots(figsize=(4, 2.5))
    ax.plot(sales, days)
    ax.set_title("Sales")
    ax.set_xlabel("day")
    return ax
```
:::

::: exercise sorted-bars "The largest on top"
Write `ranking(scores)`. `scores` is a dictionary. Draw lying bars, with the highest score at the **top**. Return `ax`.

```starter
import matplotlib.pyplot as plt

def ranking(scores):
    fig, ax = plt.subplots(figsize=(4, 2.5))
    ax.barh(list(scores), list(scores.values()))
    return ax

ranking({"Ana": 12, "Bo": 30, "Cleo": 21})
plt.show()
```
hint: `barh` starts at the bottom. So sort from low to high.
```solution
import matplotlib.pyplot as plt

def ranking(scores):
    names = sorted(scores, key=scores.get)
    fig, ax = plt.subplots(figsize=(4, 2.5))
    ax.barh(names, [scores[name] for name in names])
    return ax

ranking({"Ana": 12, "Bo": 30, "Cleo": 21})
plt.show()
```

```tests
_ax = ranking({"Ana": 12, "Bo": 30, "Cleo": 21, "Dee": 5})
_bars = sorted(_ax.patches, key=lambda b: b.get_y())
_names = [t.get_text() for t in _ax.get_yticklabels()]
# Four bars, lying down
assert len(_bars) == 4 and _bars[0].get_width() != _bars[1].get_width(), "There should be four lying bars. Use barh."
# From low to high
assert [b.get_width() for b in _bars] == [5, 12, 21, 30], f"From the bottom to the top, the bars are {[float(b.get_width()) for b in _bars]}."
# The names belong to the bars
assert _names == ["Dee", "Ana", "Cleo", "Bo"], f"From the bottom to the top, the names are {_names}."
```
```wrong
import matplotlib.pyplot as plt

def ranking(scores):
    fig, ax = plt.subplots(figsize=(4, 2.5))
    ax.barh(list(scores), sorted(scores.values()))
    return ax
```
:::

::: exercise two-groups "Two groups of dots"
Write `compare(table)`. The table has the columns `height`, `weight` and `team`. Draw a scatter plot of weight against height (height goes across), with a colour and a legend entry for each team. Return `ax`.

```starter
import matplotlib.pyplot as plt
import pandas as pd

def compare(table):
    fig, ax = plt.subplots(figsize=(4, 3))
    ax.scatter(table["height"], table["weight"])
    return ax

table = pd.DataFrame({"height": [170, 180, 165, 190], "weight": [65, 80, 60, 95], "team": ["a", "b", "a", "b"]})
compare(table)
plt.show()
```
hint: `for team, part in table.groupby("team"):` gives you one team at a time.
hint: Call `ax.scatter(...)` in the loop, with `label=team`. After the loop, `ax.legend()`.
```solution
import matplotlib.pyplot as plt
import pandas as pd

def compare(table):
    fig, ax = plt.subplots(figsize=(4, 3))
    for team, part in table.groupby("team"):
        ax.scatter(part["height"], part["weight"], label=team)
    ax.set_xlabel("height")
    ax.set_ylabel("weight")
    ax.legend()
    return ax

table = pd.DataFrame({"height": [170, 180, 165, 190], "weight": [65, 80, 60, 95], "team": ["a", "b", "a", "b"]})
compare(table)
plt.show()
```

```tests
_t = pd.DataFrame({"height": [170, 180, 165, 190, 175], "weight": [65, 80, 60, 95, 70], "team": ["a", "b", "a", "b", "c"]})
_ax = compare(_t)
# One group of dots for each team
assert len(_ax.collections) == 3, f"There are 3 teams, and {len(_ax.collections)} groups of dots."
# The right dots
assert _ax.collections[0].get_offsets().tolist() == [[170, 65], [165, 60]], f"The dots of the first team are at {_ax.collections[0].get_offsets().tolist()}."
# The legend
assert _ax.get_legend() is not None, "There's no legend."
assert [t.get_text() for t in _ax.get_legend().get_texts()] == ["a", "b", "c"], "The legend should have the names of the teams."
```
```wrong
import matplotlib.pyplot as plt
import pandas as pd

def compare(table):
    fig, ax = plt.subplots(figsize=(4, 3))
    for team in table["team"].unique():
        ax.scatter(table["height"], table["weight"], label=team)
    ax.legend()
    return ax
```
:::

## Quiz

```quiz
? You want to show how a temperature changed over a year. Which one fits?
+ `ax.plot` :: A line, because one moment leads to the next.
- `ax.bar` :: 365 bars are hard to read.
- `ax.hist` :: That shows how often each temperature occurs, not when.

? What's the difference between `fig` and `ax`?
- They're the same :: One holds the other.
+ `fig` is the whole picture, and `ax` is one drawing in it :: With `plt.subplots(2, 2)`, there are four drawings in one figure.
- `ax` is only the horizontal axis :: It's the whole drawing, with both axes.

? You want to know if people who sleep longer get better marks. What do you draw?
- Two lines :: People aren't in an order.
+ A scatter plot, with a dot for each person :: Then you see if the dots form a slope.
- A pie chart :: That shows parts of a whole.
```
