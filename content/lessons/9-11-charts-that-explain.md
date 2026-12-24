---
id: 9.11
title: Charts that explain
summary: From a drawing of numbers to a picture that tells the reader something, honestly.
before: charts with Matplotlib (lesson 9.10)
related: 9.10, 9.12
source: GE121 | Scientific Visualization: Python + Matplotlib | Nicolas P. Rougier | the chapter on ten simple rules | https://github.com/rougier/scientific-visualization-book
source: GE099 | Python for Data Analysis, 3rd edition | Wes McKinney | chapter 9, Plotting and Visualization | https://wesmckinney.com/book/plotting-and-visualization.html
---

## What it is and when to use it

A chart for yourself may be a mess: you know what it's about. A chart for others has a few seconds to make its point. So before you draw, finish this sentence: **"This chart shows that ..."** If you can't, you don't know yet what you want to say. If you can, that sentence is your title.

Then ask yourself of everything in the drawing: does this help to see it? If not, take it away.

Drawing is also a kind of power. With the same numbers, you can let something look terrible or fine. This lesson shows how that works, so that you won't do it, and will notice it when others do.

## The syntax

### Which chart?

| The question | The chart |
|---|---|
| How does it change? | line |
| Which one is the largest? | bars, sorted |
| Do they go together? | dots |
| How is it spread? | histogram or box plot |
| What part is it? | one or two bars, or just the number |
| It's one number | write the number, large |

A pie chart is only readable with two or three pieces. People are bad at comparing angles, and good at comparing lengths.

### The parts that explain

```syntax
ax.set_title("Oslo grew twice as fast as Lima", loc="left")
ax.annotate("new museum", xy=(4, 160), xytext=(2, 180), arrowprops={"arrowstyle": "->"})
ax.text(6.1, 190, "Oslo", va="center")
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", color="0.9")
---
"Oslo grew twice as fast as Lima" :: The title says what you see, not "Visitors per week".
ax.annotate("new museum", :: Words with an arrow, at the spot that matters.
ax.text(6.1, 190, "Oslo", :: A name right next to the line. Then nobody has to look things up in a legend.
ax.spines[["top", "right"]].set_visible(False) :: Takes away the lines that do nothing.
color="0.9" :: A text with a number is a grey: 0 is black, 1 is white.
```

### Colour

- **Grey for the rest, one colour for what it's about.** That's nearly always better than five colours.
- The same thing keeps the same colour in all your charts.
- For low to high, use one colour from light to dark, such as `cmap="Blues"`. Not a rainbow.
- One man in twelve doesn't see the difference between red and green. Never let a colour be the only sign.

## Examples

### Before and after

```python "The same numbers, twice"
import matplotlib.pyplot as plt

years = [2021, 2022, 2023, 2024, 2025, 2026]
visitors = {
    "Oslo": [80, 92, 110, 150, 171, 196],
    "Lima": [50, 53, 52, 57, 60, 58],
    "Cairo": [95, 90, 97, 93, 99, 96],
    "Paris": [70, 74, 72, 76, 74, 77],
}

fig, ax = plt.subplots(figsize=(5, 3))
for city, numbers in visitors.items():
    ax.plot(years, numbers, label=city)
ax.set_title("Visitors")
ax.legend()

fig, ax = plt.subplots(figsize=(5, 3))
for city, numbers in visitors.items():
    main = city == "Oslo"
    ax.plot(years, numbers, color="tab:blue" if main else "0.75", linewidth=2.5 if main else 1.5)
    ax.text(2026.1, numbers[-1], city, va="center", color="black" if main else "0.45",
            weight="bold" if main else "normal")
ax.set_title("Only Oslo keeps growing since the museum opened", loc="left")
ax.annotate("museum opens", xy=(2023, 112), xytext=(2021, 165), arrowprops={"arrowstyle": "->"})
ax.set_ylabel("visitors (thousands)")
ax.set_ylim(0, 210)
ax.spines[["top", "right"]].set_visible(False)
plt.show()
```
```output

```

Both charts are correct. For the first one, you have to go back and forth between the lines and the legend, and find out for yourself what's interesting. The second one says it. It also has a unit, and it starts at zero.

### Where does the axis begin?

```python "A small difference made large"
import matplotlib.pyplot as plt

parties = ["Blue", "Green"]
votes = [50.8, 49.2]

fig, (left, right) = plt.subplots(1, 2, figsize=(5.5, 2.8))
left.bar(parties, votes, color="tab:red")
left.set_ylim(49, 51)
left.set_title("Blue wins by a mile!")

right.bar(parties, votes, color="0.6")
right.set_ylim(0, 60)
right.set_title("Nearly equal")
for ax in (left, right):
    ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
plt.show()
```
```output

```

We compare **lengths** of bars. If the axis starts at 49, one bar is nine times as long, while the difference is 1.6 percent. So bars always start at 0. For a line it's different: there you look at the slope, and an axis that starts somewhere else can be fine, as long as you say so.

### Many small ones

```python "Small multiples"
import matplotlib.pyplot as plt
import numpy as np

rng = np.random.default_rng(3)
months = np.arange(1, 13)
cities = {"Oslo": (6, 11), "Rome": (16, 9), "Cairo": (22, 8), "Sydney": (18, -6), "Paris": (12, 8), "Delhi": (25, 9)}

fig, axes = plt.subplots(2, 3, figsize=(6, 3.6), sharex=True, sharey=True)
for ax, (city, (middle, swing)) in zip(axes.flat, cities.items()):
    heat = middle - swing * np.cos((months - 1) / 12 * 2 * np.pi) + rng.normal(0, 0.6, 12)
    ax.plot(months, heat, color="tab:blue")
    ax.set_title(city, fontsize=10)
    ax.spines[["top", "right"]].set_visible(False)
axes[1, 0].set_xticks([1, 6, 12])
axes[0, 0].set_ylabel("degrees")
fig.suptitle("In Sydney, it's cold in July", x=0.02, ha="left")
fig.tight_layout()
plt.show()
```
```output

```

(The numbers are rough averages, with some noise.) Six lines in one chart is a plate of spaghetti. Six small charts with the **same axes** (`sharex`, `sharey`) can be compared at a glance.

### A realistic one: one function for all your charts

```python "Your own style, once"
import matplotlib.pyplot as plt

def bar_story(values, title, highlight, unit=""):
    """Lying bars, largest on top, with one of them in colour."""
    names = sorted(values, key=values.get)
    colors = ["tab:blue" if name == highlight else "0.8" for name in names]
    fig, ax = plt.subplots(figsize=(5, 0.45 * len(names) + 0.6))
    bars = ax.barh(names, [values[name] for name in names], color=colors, height=0.7)
    ax.bar_label(bars, labels=[f"{values[name]:,}{unit}" for name in names], padding=4)
    ax.set_title(title, loc="left", weight="bold")
    ax.spines[:].set_visible(False)
    ax.tick_params(left=False, bottom=False, labelbottom=False)
    return fig

fig = bar_story(
    {"bus": 24, "bike": 41, "on foot": 13, "car": 18, "train": 4},
    "Four in ten people come by bike", highlight="bike", unit="%")
fig.savefig("how-people-come.png", dpi=200, bbox_inches="tight")
plt.show()
```
```output

```

Because the numbers are next to the bars, the axis can go. With a function like this, all the charts in your report look alike, and you only think about it once.

> **Try this:** write the title for the same chart, if you want to say something about cars.

## Common mistakes

### A title that says nothing

"Graph 1", or "Visitors per week per city 2021-2026". That describes the axes. Say what there is to *see*. If you have to write it neutrally, for a scientific article for instance, put the message in the caption.

### Two axes, left and right

A chart with euros on the left and people on the right can "prove" anything. You choose where the two lines cross, by choosing the scales. Make two charts, one below the other.

### Choosing the period that suits you

```python "It depends on where you start"
import matplotlib.pyplot as plt

years = list(range(2016, 2027))
value = [50, 58, 66, 75, 90, 60, 63, 65, 68, 70, 74]

fig, (left, right) = plt.subplots(1, 2, figsize=(5.8, 2.6), sharey=True)
left.plot(years[5:], value[5:], color="tab:green")
left.set_title("Up every year!")
right.plot(years, value, color="0.4")
right.set_title("Still below 2020")
right.set_xticks([2016, 2020, 2026])
for ax in (left, right):
    ax.set_ylim(0, 100)
    ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
plt.show()
```
```output

```

Both are true. Show the whole period, or say why you begin where you begin.

### Too much of everything

3D bars, shadows, a photo behind it, ten colours, a frame around a frame. Each of them makes it harder to see the numbers.

## Exercises

::: exercise honest-axis "An honest chart"
This chart makes a small difference look huge. Repair `draw`: the axis must start at 0, the colour of all bars is `"0.6"`, except the highest, which is `"tab:blue"`. Return `ax`.

```starter
import matplotlib.pyplot as plt

def draw(names, values):
    fig, ax = plt.subplots(figsize=(4, 2.6))
    ax.bar(names, values, color="red")
    ax.set_ylim(min(values) - 1, max(values) + 1)
    return ax

draw(["A", "B", "C"], [97, 99, 98])
plt.show()
```
hint: `color` can be a list, with one colour for each bar.
hint: `["tab:blue" if value == max(values) else "0.6" for value in values]`
```solution
import matplotlib.pyplot as plt

def draw(names, values):
    colors = ["tab:blue" if value == max(values) else "0.6" for value in values]
    fig, ax = plt.subplots(figsize=(4, 2.6))
    ax.bar(names, values, color=colors)
    ax.set_ylim(bottom=0)
    return ax

draw(["A", "B", "C"], [97, 99, 98])
plt.show()
```

```tests
from matplotlib.colors import to_hex as _hex
_ax = draw(["A", "B", "C"], [97, 99, 98])
# From zero
assert _ax.get_ylim()[0] == 0, f"The axis starts at {_ax.get_ylim()[0]}."
assert _ax.get_ylim()[1] >= 99, "The bars should fit in the drawing."
# The colours
_c = [_hex(p.get_facecolor()) for p in _ax.patches]
assert _c == [_hex("0.6"), _hex("tab:blue"), _hex("0.6")], "Only the highest bar should be blue, and the others 0.6."
# It works for other numbers too
_c = [_hex(p.get_facecolor()) for p in draw(["x", "y"], [5, 2]).patches]
assert _c == [_hex("tab:blue"), _hex("0.6")], "With [5, 2], the first bar should be blue."
```
```wrong
import matplotlib.pyplot as plt

def draw(names, values):
    fig, ax = plt.subplots(figsize=(4, 2.6))
    ax.bar(names, values, color=["0.6", "tab:blue", "0.6"][:len(values)])
    ax.set_ylim(bottom=0)
    return ax
```
:::

::: exercise pick-chart "Which chart?"
Write `choose_chart(question)`. The argument is one of `"change"`, `"compare"`, `"relation"`, `"spread"` and `"single"`. Return `"line"`, `"bar"`, `"scatter"`, `"hist"` or `"number"`. For anything else, raise a `ValueError`.

```starter
def choose_chart(question):
    return "pie"

print(choose_chart("change"))
```
hint: A dictionary is the shortest way.
```solution
CHARTS = {"change": "line", "compare": "bar", "relation": "scatter", "spread": "hist", "single": "number"}

def choose_chart(question):
    if question not in CHARTS:
        raise ValueError(f"I don't know a chart for {question!r}")
    return CHARTS[question]

print(choose_chart("change"))
```

```tests
# All five
_got = [choose_chart(_q) for _q in ["change", "compare", "relation", "spread", "single"]]
assert _got == ["line", "bar", "scatter", "hist", "number"], f"I got {_got}."
# Something else
try:
    choose_chart("beauty")
except ValueError:
    pass
except KeyError:
    raise AssertionError("For an unknown question, raise a ValueError, not a KeyError.") from None
else:
    assert False, "For an unknown question, there should be a ValueError."
```
```wrong
def choose_chart(question):
    return {"change": "line", "compare": "bar", "relation": "scatter", "spread": "hist", "single": "number"}[question]
```
:::

::: exercise label-ends "Names at the end of the lines"
Write `lines_with_names(x, series)`. `series` is a dictionary with a name and a list of values. Draw each line, and write its name at its end, 0.1 to the right of the last point. No legend. Return `ax`.

```starter
import matplotlib.pyplot as plt

def lines_with_names(x, series):
    fig, ax = plt.subplots(figsize=(4.5, 2.8))
    for name, values in series.items():
        ax.plot(x, values, label=name)
    ax.legend()
    return ax

lines_with_names([1, 2, 3], {"tea": [3, 4, 6], "pie": [5, 4, 2]})
plt.show()
```
hint: `ax.text(x[-1] + 0.1, values[-1], name, va="center")`
```solution
import matplotlib.pyplot as plt

def lines_with_names(x, series):
    fig, ax = plt.subplots(figsize=(4.5, 2.8))
    for name, values in series.items():
        ax.plot(x, values)
        ax.text(x[-1] + 0.1, values[-1], name, va="center")
    ax.spines[["top", "right"]].set_visible(False)
    return ax

lines_with_names([1, 2, 3], {"tea": [3, 4, 6], "pie": [5, 4, 2]})
plt.show()
```

```tests
_ax = lines_with_names([1, 2, 5], {"tea": [3, 4, 6], "pie": [5, 4, 2]})
# Two lines, no legend
assert len(_ax.lines) == 2 and _ax.get_legend() is None, "There should be two lines, and no legend."
# The names at the ends
_t = {t.get_text(): t.get_position() for t in _ax.texts}
assert set(_t) == {"tea", "pie"}, f"The words in the drawing are {sorted(_t)}."
assert abs(_t["tea"][0] - 5.1) < 1e-6 and _t["tea"][1] == 6 and _t["pie"][1] == 2, f"The names are at {_t}."
```
```wrong
import matplotlib.pyplot as plt

def lines_with_names(x, series):
    fig, ax = plt.subplots(figsize=(4.5, 2.8))
    for name, values in series.items():
        ax.plot(x, values)
        ax.text(len(x) + 0.1, max(values), name, va="center")
    return ax
```
:::

## Quiz

```quiz
? What's the best title for a chart that shows that sales fell by half in May?
- "Sales per month" :: That's what the axes say already.
+ "Sales halved in May" :: The reader knows at once what to look for.
- "Figure 3" :: That doesn't help anyone.

? A bar chart has an axis that runs from 95 to 100. What's wrong?
- Nothing, that shows the difference better :: It makes it look much larger than it is.
+ The lengths of the bars no longer match the numbers :: Bars start at 0.
- The numbers should be in percent :: That's not the problem.

? Your chart has six lines, and it's a mess. What do you do?
- Six bright colours :: Then you have a colourful mess.
+ Make the important one stand out and the rest grey, or draw six small charts :: Both make it readable.
- Make the lines thicker :: They'd still cross each other.
```
