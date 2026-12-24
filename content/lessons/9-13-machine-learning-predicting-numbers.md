---
id: 9.13
title: Machine learning: predicting numbers
summary: Let the computer find a rule in examples, and check honestly how good it is.
before: NumPy and pandas (lessons 9.1 to 9.5), charts (lesson 9.10) and statistics (lesson 9.12)
related: 9.12, 9.14, 9.15
source: GE009 | An Introduction to Statistical Learning with Applications in Python | Gareth James, Daniela Witten, Trevor Hastie, Robert Tibshirani and Jonathan Taylor | chapters 2, 3 and 5 | https://www.statlearning.com
source: GE097 | Python Data Science Handbook | Jake VanderPlas | Introducing Scikit-Learn | https://jakevdp.github.io/PythonDataScienceHandbook/05.02-introducing-scikit-learn.html
---

## What it is and when to use it

Until now, you wrote the rules: "above 50 euros, you get 10 percent off". But what's the rule for the price of a house? You don't know it. You do have a thousand houses with their prices. With **machine learning**, you give the computer the examples, and it looks for a rule that fits.

This lesson is about predicting a **number**: a price, a temperature, how long a delivery takes. That's called **regression**. Predicting a **category**, such as spam or not spam, is [[9.14|the next lesson]].

Use it when there are many examples, and the rule is too complicated to write down. Don't use it if a simple rule does the job, or if nobody can check whether the answers are right.

The best known package for this is **scikit-learn**: `python -m pip install scikit-learn`.

### The words

- **Features**: what you know beforehand, such as the size and the age of a house. A table, usually called `X`.
- **Target**: what you want to predict: the price. One column, usually called `y`.
- **Model**: the rule that's been learned.
- **Training**: looking for the rule, in the examples.

## The syntax

All models in scikit-learn work in the same way:

```syntax
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=1)

model = LinearRegression()
model.fit(X_train, y_train)
predicted = model.predict(X_test)
---
train_test_split(X, y, test_size=0.25, random_state=1) :: Puts a quarter of the examples aside, chosen by chance. With `random_state`, it's the same quarter each time.
model = LinearRegression() :: Choose a kind of model. This one looks for a straight line.
model.fit(X_train, y_train) :: Learn from the examples.
model.predict(X_test) :: Use the rule for examples that the model has **never seen**.
```

### Why put some aside?

Someone who learned the answers by heart gets a 10 for the old exam, and may fail the new one. It's the same with a model. Only new examples show if it understood something. So: **never judge a model by the examples that it was trained on.**

### How far off is it?

| Measure | Tells |
|---|---|
| mean absolute error | "on average, it's 12 off", in the same unit as the target |
| R² (`model.score`) | 1 is perfect, 0 is no better than always guessing the average |

## See it happen

```picture "Looking for the line"
---
xs = [1, 2, 3, 4, 5, 6]
ys = [2.2, 2.6, 4.4, 4.6, 6.3, 6.9]
def base(line=None, errors=False, new=None, text=""):
    pic = Picture()
    X = lambda x: 14 + x * 34
    Y = lambda y: 150 - y * 18
    pic.line(14, 150, 262, 150, "dim")
    pic.line(14, 150, 14, 10, "dim")
    if line:
        a, b = line
        if errors:
            for x, y in zip(xs, ys):
                pic.line(X(x), Y(y), X(x), Y(a * x + b), "bad")
        pic.line(X(0.3), Y(a * 0.3 + b), X(7.1), Y(a * 7.1 + b), "good")
    for x, y in zip(xs, ys):
        pic.dot(X(x), Y(y), 5, "", "a")
    if new:
        x, y = new
        pic.line(X(x), 150, X(x), Y(y), "now", arrow=True)
        pic.dot(X(x), Y(y), 6, "", "c")
    pic.text(14, 172, text)
    pic.width, pic.height = 270, 178
    return pic
def total(a, b): return sum(abs(y - (a * x + b)) for x, y in zip(xs, ys)) / 6
import numpy as np
a, b = np.polyfit(xs, ys, 1)
steps = [
    base(text="size across, price up"),
    base((0, 4.5), True, text=f"average error {total(0, 4.5):.1f}"),
    base((0.6, 2.4), True, text=f"average error {total(0.6, 2.4):.1f}"),
    base((a, b), True, text=f"average error {total(a, b):.1f}"),
    base((a, b), False, (6.6, a * 6.6 + b), "a new house"),
]
---
- Six houses. Larger ones cost more, but not exactly in proportion.
- The simplest prediction: always say the average. The red lines are the errors.
- A line that slopes up is better already. All the errors have become smaller.
- `fit` finds the line with the smallest errors. (It adds up their squares, so that a large error counts extra.)
- And now a house whose price we don't know. We read it off the line.
```

## Examples

### The first model

```python "From size to price"
import numpy as np
from sklearn.linear_model import LinearRegression

size = np.array([[50], [70], [80], [100], [120]])     # one column, five rows
price = np.array([150, 195, 225, 270, 320])

model = LinearRegression()
model.fit(size, price)

print("price per square metre:", model.coef_.round(2))
print("starting at:", round(model.intercept_, 1))
print("90 square metres:", model.predict([[90]]).round())
```
```output
price per square metre: [2.43]
starting at: 27.5
90 square metres: [247.]
```

`X` always has two dimensions: rows and columns, even if there's only one column. That explains the double brackets. This model is so simple that you can read it: 27.5 to begin with, and 2.43 for each square metre.

### An honest test

```python "Train, test, compare with a silly guess"
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split

rng = np.random.default_rng(3)
homes = pd.DataFrame({"size": rng.uniform(40, 160, 300), "age": rng.uniform(0, 80, 300), "floor": rng.integers(0, 8, 300)})
homes["price"] = 40 + 2.5 * homes["size"] - 0.8 * homes["age"] + rng.normal(0, 20, 300)     # made-up prices

X, y = homes[["size", "age", "floor"]], homes["price"]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=1)

model = LinearRegression().fit(X_train, y_train)
error = mean_absolute_error(y_test, model.predict(X_test))
silly = mean_absolute_error(y_test, [y_train.mean()] * len(y_test))

print(f"off by {error:.0f} on average. Always guessing the average: {silly:.0f}")
print("R2:", round(model.score(X_test, y_test), 2))
for name, value in zip(X.columns, model.coef_):
    print(f"  {name:6} {value:+.2f}")
```
```output
off by 15 on average. Always guessing the average: 60
R2: 0.93
  size   +2.52
  age    -0.86
  floor  +0.63
```

Always compare with a **silly guess**. "Off by 15" sounds good, but you only know that it is good because the average is off by 60. The model also found the rule that we'd hidden in the data: about 2.5 per square metre, and 0.8 less for each year. The floor has no influence at all. The 0.63 behind it is noise, and with more homes it would get closer to 0.

### When a straight line isn't enough

```python "Too simple, right, and too clever"
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler

rng = np.random.default_rng(11)
hour = np.sort(rng.uniform(0, 24, 24))
heat = 15 - 7 * np.cos((hour - 4) / 24 * 2 * np.pi) + rng.normal(0, 1.5, 24)
new_hour = np.linspace(1, 23, 100)
new_heat = 15 - 7 * np.cos((new_hour - 4) / 24 * 2 * np.pi)

for degree in [1, 4, 15]:
    model = make_pipeline(StandardScaler(), PolynomialFeatures(degree), LinearRegression())
    model.fit(hour.reshape(-1, 1), heat)
    seen = mean_absolute_error(heat, model.predict(hour.reshape(-1, 1)))
    unseen = mean_absolute_error(new_heat, model.predict(new_hour.reshape(-1, 1)))
    print(f"degree {degree:>2}: off by {seen:.1f} for what it has seen, {unseen:.1f} for new hours")
```
```output
degree  1: off by 4.1 for what it has seen, 2.9 for new hours
degree  4: off by 1.0 for what it has seen, 0.8 for new hours
degree 15: off by 0.4 for what it has seen, 1.2 for new hours
```

A line (degree 1) is too stiff for a temperature that goes up and down. A curve of degree 4 follows it well. With degree 15, the model wriggles through every dot, and learns the noise by heart. For what it has seen, it's the best of the three. For new hours, it isn't. That's **overfitting**, the most common mistake in machine learning.

(`reshape(-1, 1)` makes a column of a row. A **pipeline** puts several steps in a row: [[9.15|lesson 9.15]].)

### A realistic one: with a forest

```python "How many bikes will be rented?"
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error

rng = np.random.default_rng(9)
days = pd.date_range("2024-01-01", "2025-12-31", freq="D")
heat = 11 - 9 * np.cos((days.dayofyear - 20) / 365 * 2 * np.pi) + rng.normal(0, 3, len(days))
rain = rng.random(len(days)) < 0.3
weekend = days.dayofweek >= 5
bikes = (60 + 14 * np.clip(heat, 0, 22) + 50 * weekend) * np.where(rain, 0.5, 1) + rng.normal(0, 20, len(days))
data = pd.DataFrame({"heat": heat, "rain": rain, "weekend": weekend, "month": days.month}, index=days)

train = data.index < "2025-07-01"                       # learn from the past, test on what came later
for model in [LinearRegression(), RandomForestRegressor(n_estimators=100, random_state=1)]:
    model.fit(data[train], bikes[train])
    error = mean_absolute_error(bikes[~train], model.predict(data[~train]))
    print(f"{type(model).__name__:22} off by {error:.0f} bikes")

tomorrow = pd.DataFrame({"heat": [21.0], "rain": [False], "weekend": [True], "month": [6]})
print("A sunny Saturday in June:", model.predict(tomorrow).round(-1))
print(pd.Series(model.feature_importances_, data.columns).round(2).to_dict())
```
```output
LinearRegression       off by 25 bikes
RandomForestRegressor  off by 18 bikes
A sunny Saturday in June: [410.]
{'heat': 0.72, 'rain': 0.25, 'weekend': 0.03, 'month': 0.01}
```

A **random forest** makes a hundred decision trees, and takes the average of their answers. It can find rules that aren't straight, such as "rain halves everything". It's a good second model to try, after the simple one.

With dates, don't choose the test days by chance. Train on the past, and test on what came after. That's how you'll use it too.

> **Try this:** leave out the column `rain`. How much worse does it get?

## Common mistakes

### Testing on what it has seen

```python wrong "Perfect!"
import numpy as np
from sklearn.tree import DecisionTreeRegressor

rng = np.random.default_rng(1)
X, y = rng.random((100, 3)), rng.random(100)            # pure noise: there's nothing to learn
model = DecisionTreeRegressor().fit(X, y)
print("score:", model.score(X, y))
print("for new noise:", model.score(rng.random((100, 3)), rng.random(100)) < 0)
```
```output
score: 1.0
for new noise: True
```

A score of 1.0 for noise. The tree has simply remembered all the answers. A score that's too good to be true usually isn't true.

### The answer is in the question

If you predict whether a loan will be paid back, and one of the columns is "number of reminders sent", the model will be brilliant. But you don't have that column yet when someone comes to ask for a loan. This is called **leakage**. For each column, ask: do I know this at the moment when I have to predict?

### One dimension too few

```python wrong "A row instead of a table"
import numpy as np
from sklearn.linear_model import LinearRegression

LinearRegression().fit(np.array([50, 70, 80]), np.array([150, 195, 225]))
```
```output
Traceback (most recent call last):
  File "main.py", line 4, in <module>
    LinearRegression().fit(np.array([50, 70, 80]), np.array([150, 195, 225]))
    ~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  (lines inside Python's libraries left out)
ValueError: Expected 2D array, got 1D array instead:
array=[50 70 80].
Reshape your data either using array.reshape(-1, 1) if your data has a single feature or array.reshape(1, -1) if it contains a single sample.
```

The features have to be a table. The message also says how to repair it: `size.reshape(-1, 1)`. With pandas: `df[["size"]]`, with double brackets.

### Predicting far outside your examples

Trained on homes from 40 to 160 square metres, the model will happily give you a price for 5000. Nothing says that the line goes on like that.

## Exercises

::: exercise own-error "How far off?"
Write `mean_error(real, predicted)`, the mean absolute error, without scikit-learn. It must work for lists and for arrays.

```starter
import numpy as np

def mean_error(real, predicted):
    return 0

print(mean_error([10, 20, 30], [12, 20, 24]))
```
hint: Subtract, take `abs`, and then the average.
```solution
import numpy as np

def mean_error(real, predicted):
    return np.abs(np.array(real) - np.array(predicted)).mean()

print(mean_error([10, 20, 30], [12, 20, 24]))
```

```tests
# Too high and too low
_got = mean_error([10, 20, 30], [12, 20, 24])
assert abs(_got - 8 / 3) < 1e-9, f"I got {_got}, and it should be {8 / 3:.3f}."
# Errors don't cancel each other out
assert mean_error(np.array([0, 0]), np.array([5, -5])) == 5, "5 too high and 5 too low is still 5 off."
# Perfect
assert mean_error([1, 2], [1, 2]) == 0
```
```wrong
import numpy as np

def mean_error(real, predicted):
    return abs((np.array(real) - np.array(predicted)).mean())
```
:::

::: exercise train-and-test "Train and test"
Write `evaluate(X, y)`. Split the data with `test_size=0.3` and `random_state=0`, train a `LinearRegression`, and return a tuple: the mean absolute error on the **test** part, and the error if you'd always guess the average of the **training** part.

```starter
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split

def evaluate(X, y):
    model = LinearRegression().fit(X, y)
    return mean_absolute_error(y, model.predict(X)), 0

rng = np.random.default_rng(0)
X = rng.random((60, 2))
y = 3 * X[:, 0] + rng.normal(0, 0.1, 60)
print(evaluate(X, y))
```
hint: `train_test_split` returns four things: `X_train, X_test, y_train, y_test`.
hint: For the silly guess: `np.full(len(y_test), y_train.mean())`.
```solution
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split

def evaluate(X, y):
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=0)
    model = LinearRegression().fit(X_train, y_train)
    error = mean_absolute_error(y_test, model.predict(X_test))
    silly = mean_absolute_error(y_test, np.full(len(y_test), y_train.mean()))
    return error, silly

rng = np.random.default_rng(0)
X = rng.random((60, 2))
y = 3 * X[:, 0] + rng.normal(0, 0.1, 60)
print(evaluate(X, y))
```

```tests
_r = np.random.default_rng(3)
_X = _r.random((50, 2))
_y = 5 * _X[:, 1] + _r.normal(0, 0.5, 50)
_a, _b, _c, _d = train_test_split(_X, _y, test_size=0.3, random_state=0)
_e, _s = evaluate(_X, _y)
# The error on the test part
_want = mean_absolute_error(_d, LinearRegression().fit(_a, _c).predict(_b))
assert abs(_e - _want) < 1e-9, f"I got an error of {_e:.4f}, and it should be {_want:.4f}. Train on the training part, and test on the test part."
# The silly guess
_want = abs(_d - _c.mean()).mean()
assert abs(_s - _want) < 1e-9, f"The silly guess is {_s:.4f} off, and it should be {_want:.4f}. Use the average of the training part."
```
```wrong
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split

def evaluate(X, y):
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=0)
    model = LinearRegression().fit(X, y)
    error = mean_absolute_error(y_test, model.predict(X_test))
    silly = mean_absolute_error(y_test, np.full(len(y_test), y_test.mean()))
    return error, silly
```
:::

::: exercise nearest-homes "Without a formula"
Another way to predict: look for the examples that are most alike, and take their average. Write `predict(X, y, new, k=3)` for one new example, with NumPy only. `X` is a table, `new` a row. Use the distance of [[9.3|lesson 9.3]].

```starter
import numpy as np

def predict(X, y, new, k=3):
    return y.mean()

X = np.array([[50, 1], [60, 1], [100, 3], [110, 3], [120, 4]])
y = np.array([100, 120, 200, 220, 240])
print(predict(X, y, np.array([108, 3])))
```
hint: `((X - new) ** 2).sum(axis=1)` gives how far each example is.
hint: `argsort()` gives the positions from near to far. Take the first `k`.
```solution
import numpy as np

def predict(X, y, new, k=3):
    distance = ((X - new) ** 2).sum(axis=1)
    nearest = distance.argsort()[:k]
    return y[nearest].mean()

X = np.array([[50, 1], [60, 1], [100, 3], [110, 3], [120, 4]])
y = np.array([100, 120, 200, 220, 240])
print(predict(X, y, np.array([108, 3])))
```
This model is called **k nearest neighbours**. scikit-learn has it as `KNeighborsRegressor`.

```tests
_X = np.array([[50, 1], [60, 1], [100, 3], [110, 3], [120, 4]])
_y = np.array([100, 120, 200, 220, 240])
# The three nearest
assert predict(_X, _y, np.array([108, 3])) == 220, f"I got {predict(_X, _y, np.array([108, 3]))}."
# Another k
assert predict(_X, _y, np.array([52, 1]), k=1) == 100 and predict(_X, _y, np.array([54, 1]), k=2) == 110, "With k=1, only the nearest one counts."
# All columns count
assert predict(np.array([[0, 0], [0, 9], [5, 5]]), np.array([1, 2, 3]), np.array([0, 8]), k=1) == 2, "Look at all the columns."
```
```wrong
import numpy as np

def predict(X, y, new, k=3):
    distance = abs(X[:, 0] - new[0])
    nearest = distance.argsort()[:k]
    return y[nearest].mean()
```
:::

## Quiz

```quiz
? Why do you keep some examples apart?
- To make the training faster :: That's a side effect.
+ To see how good the model is for examples that it hasn't seen :: That's what you'll use it for.
- Because scikit-learn requires it :: It doesn't, and that makes it easy to forget.

? A model is off by 2 on the training part, and by 40 on the test part. What's going on?
- The test part is wrong :: That's possible, but not very likely.
+ Overfitting: it learned the examples by heart :: Try a simpler model, or more data.
- The model is excellent :: It's excellent at things that you already knew.

? You want to predict how late a train will be, one hour before it leaves. Which column can't you use?
- The weather forecast :: You have that beforehand.
- The day of the week :: You know that.
+ The time at which it really arrived :: You don't have that yet, and the answer is in it.
```
