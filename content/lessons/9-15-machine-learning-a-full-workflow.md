---
id: 9.15
title: Machine learning: a full workflow
summary: From a messy table to a model that you can trust and save.
before: predicting numbers and categories (lessons 9.13 and 9.14), and cleaning data (lesson 9.6)
related: 9.6, 9.13, 9.14, 9.16
source: GE097 | Python Data Science Handbook | Jake VanderPlas | Hyperparameters and Model Validation | https://jakevdp.github.io/PythonDataScienceHandbook/05.03-hyperparameters-and-model-validation.html
source: GE009 | An Introduction to Statistical Learning with Applications in Python | Gareth James, Daniela Witten, Trevor Hastie, Robert Tibshirani and Jonathan Taylor | chapter 5, Resampling Methods (cross-validation) | https://www.statlearning.com
---

## What it is and when to use it

Real tables have text in them, holes, and columns on different scales. A model wants numbers, and all of them. In between are the preparations. If you do those by hand, it's easy to make a mistake: you prepare the new data a little differently from the old, or you let the test part leak into the training.

A **pipeline** ties the preparation and the model together into one object. You `fit` it once, and it does the same with new data. Together with **cross-validation**, which tests several times instead of once, it's the standard way of working.

At the end of this lesson, there's something else: **clustering**, for when you have no answers at all, and want to know which groups there are.

## The syntax

```syntax
from sklearn.compose import make_column_transformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

prepare = make_column_transformer(
    (make_pipeline(SimpleImputer(strategy="median"), StandardScaler()), ["age", "income"]),
    (OneHotEncoder(handle_unknown="ignore"), ["city"]),
)
model = make_pipeline(prepare, LogisticRegression())
scores = cross_val_score(model, X, y, cv=5)
---
make_column_transformer( :: Different columns get a different treatment.
SimpleImputer(strategy="median") :: Fills the holes with the median of the column.
StandardScaler() :: Brings numbers to the same scale: average 0, spread 1.
OneHotEncoder(handle_unknown="ignore") :: Makes a column for each city, with 0 or 1. A city that it has never seen gives only zeros.
make_pipeline(prepare, LogisticRegression()) :: First prepare, and then the model. From here on, it's used like any model.
cross_val_score(model, X, y, cv=5) :: Trains and tests five times, each time with another fifth as the test.
```

## See it happen

```picture "Cross-validation"
---
def folds(done):
    rows = [[""] * 5 for _ in range(5)]
    marks = {"a": [], "c": [], "wait": []}
    for r in range(5):
        for c in range(5):
            (marks["wait"] if r >= done else marks["c"] if r == c else marks["a"]).append((r, c))
    for r in range(min(done, 5)):
        rows[r] = ["test" if r == c else "train" for c in range(5)]
    scores = [0.81, 0.77, 0.84, 0.79, 0.82]
    pic = grid(rows, size=30, **marks)
    pic = pic + words("scores: " + " ".join(f"{s:.2f}" for s in scores[:done]))
    return pic
last = folds(5)
steps = [folds(1), folds(2), folds(5), last + words("average 0.81, give or take 0.03", "good")]
---
- The data is cut into five parts. Train on four of them, and test on the fifth.
- Then again, with another part as the test.
- Five models, five scores. Every example has been in the test once.
- The average is a better measure than one score. And the spread tells you how much of it is luck.
```

## Examples

```given customers.csv "The file customers.csv (made up)"
age,income,city,visits,left
34,41,Oslo,12,no
51,,Lima,2,yes
29,28,Oslo,9,no
,55,Cairo,1,yes
45,60,Lima,7,no
38,33,Oslo,2,yes
61,48,Cairo,3,yes
27,25,Lima,14,no
55,71,Oslo,11,no
42,,Cairo,2,yes
33,39,Lima,8,no
48,52,Oslo,1,yes
36,44,Cairo,10,no
58,66,Lima,3,yes
25,22,Oslo,13,no
40,47,Lima,6,no
53,58,Cairo,2,yes
31,36,Oslo,9,no
47,,Lima,4,yes
29,31,Cairo,12,no
```

### From table to model

```python "One pipeline"
import pandas as pd
from sklearn.compose import make_column_transformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

customers = pd.read_csv("customers.csv")
X, y = customers.drop(columns="left"), customers["left"]

prepare = make_column_transformer(
    (make_pipeline(SimpleImputer(strategy="median"), StandardScaler()), ["age", "income", "visits"]),
    (OneHotEncoder(handle_unknown="ignore"), ["city"]),
)
model = make_pipeline(prepare, LogisticRegression()).fit(X, y)

print("prepared:", prepare.fit_transform(X).shape, "from", X.shape)
new = pd.DataFrame({"age": [50, None], "income": [None, 40], "city": ["Oslo", "Paris"], "visits": [1, 15]})
print(model.predict(new), model.predict_proba(new)[:, 1].round(2))
```
```output
prepared: (20, 6) from (20, 4)
['yes' 'no'] [0.92 0.02]
```

Four columns became six: three numbers, and one for each city. The new customers have holes in their data too, and one comes from a city that the model has never seen. The pipeline deals with all of that.

### Compare models fairly

```python "Five tests instead of one"
import pandas as pd
from sklearn.datasets import load_wine
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

X, y = load_wine(return_X_y=True)
models = {
    "always the same": DummyClassifier(),
    "neighbours, not scaled": KNeighborsClassifier(),
    "neighbours, scaled": make_pipeline(StandardScaler(), KNeighborsClassifier()),
    "logistic regression": make_pipeline(StandardScaler(), LogisticRegression()),
    "random forest": RandomForestClassifier(n_estimators=100, random_state=0),
}
for name, model in models.items():
    scores = cross_val_score(model, X, y, cv=5)
    print(f"{name:24} {scores.mean():.2f}  (from {scores.min():.2f} to {scores.max():.2f})")
```
```output
always the same          0.40  (from 0.39 to 0.43)
neighbours, not scaled   0.69  (from 0.64 to 0.77)
neighbours, scaled       0.95  (from 0.89 to 1.00)
logistic regression      0.98  (from 0.97 to 1.00)
random forest            0.98  (from 0.94 to 1.00)
```

178 wines, three kinds of grapes, 13 measurements. Scaling makes an enormous difference for the neighbours. And the last three are so close together that you can't say which one is best. Then choose the simplest.

### Find the best settings

```python "Grid search"
from sklearn.datasets import load_wine
from sklearn.model_selection import GridSearchCV, train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

X, y = load_wine(return_X_y=True)
X_train, X_test, y_train, y_test = train_test_split(X, y, random_state=0, stratify=y)

pipe = Pipeline([("scale", StandardScaler()), ("knn", KNeighborsClassifier())])
search = GridSearchCV(pipe, {"knn__n_neighbors": [1, 3, 5, 9, 15, 25], "knn__weights": ["uniform", "distance"]}, cv=5)
search.fit(X_train, y_train)

print("tried:", len(search.cv_results_["params"]), "combinations")
print("best:", search.best_params_, round(search.best_score_, 3))
print("on the test part, which it has never seen:", round(search.score(X_test, y_test), 3))
```
```output
tried: 12 combinations
best: {'knn__n_neighbors': 9, 'knn__weights': 'distance'} 0.955
on the test part, which it has never seen: 0.978
```

`GridSearchCV` tries all combinations with cross-validation. `knn__n_neighbors`, with two underscores, means: the setting `n_neighbors` of the step called `knn`. The test part is only used once, at the very end.

### A realistic one: groups without answers

```python "Which kinds of customers are there?"
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

rng = np.random.default_rng(12)
kinds = [(3, 150, 40), (20, 25, 60), (12, 80, 50)]                # hidden: visits, euros per visit, how many people
data = pd.DataFrame(
    np.vstack([np.column_stack([rng.normal(v, 2, n), rng.normal(e, 12, n)]) for v, e, n in kinds]),
    columns=["visits", "euros"])

scaled = StandardScaler().fit_transform(data)
for k in [2, 3, 4, 5]:
    groups = KMeans(k, n_init=10, random_state=0).fit_predict(scaled)
    print(k, "groups:", round(silhouette_score(scaled, groups), 2))

data["group"] = KMeans(3, n_init=10, random_state=0).fit_predict(scaled)
print(data.groupby("group").agg(people=("visits", "size"), visits=("visits", "mean"), euros=("euros", "mean")).round(0).sort_values("visits"))
```
```output
2 groups: 0.61
3 groups: 0.73
4 groups: 0.57
5 groups: 0.46
       people  visits  euros
group                       
1          40     3.0  151.0
2          50    12.0   83.0
0          60    20.0   24.0
```

There's no `y` here. **KMeans** looks for groups of points that are close together. You have to say how many groups. The **silhouette** helps to choose: the higher, the better the groups are separated. It found the three kinds that we'd hidden: people who come seldom and spend a lot, people who come often and spend little, and a group in between.

But be careful: KMeans always finds groups, also when there aren't any. The question is whether they mean something, and you have to answer that yourself.

> **Try this:** what happens if you don't scale the data first?

## Save and use it

```python "A model in a file"
import joblib
from sklearn.datasets import load_iris
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

X, y = load_iris(return_X_y=True)
joblib.dump(make_pipeline(StandardScaler(), LogisticRegression()).fit(X, y), "flowers.joblib")

later = joblib.load("flowers.joblib")
print(later.predict(X[:3]), later.predict(X[-3:]))
```
```output
[0 0 0] [2 2 2]
```

`joblib` comes along with scikit-learn. Use the same version of scikit-learn for saving and loading. And never load a model file from someone you don't trust: loading it can run code on your computer.

## Common mistakes

### Preparing before splitting

```still wrong "The test part leaks into the training"
X = StandardScaler().fit_transform(X)           # sees all the data
X_train, X_test, ... = train_test_split(X, y)
```

The average and the spread were calculated with the test part included. So the training knows something about the test. With scaling, the effect is small. With filling holes, or choosing columns, it can be large. Put the preparation in the pipeline. Then `cross_val_score` does it right, by itself.

### Numbers for names

```python wrong "Is Cairo less than Oslo?"
import pandas as pd

cities = pd.Series(["Oslo", "Lima", "Cairo", "Oslo"])
print(cities.astype("category").cat.codes.tolist())
```
```output
[2, 1, 0, 2]
```

Now a model may think that Lima lies halfway between Cairo and Oslo. Use `OneHotEncoder`. Only if there really is an order, such as small, medium, large, are numbers fine.

### Once made, never looked at again

People change, prices change, and slowly the model gets worse. Keep an eye on how well it does in real use, and train it again now and then.

## Exercises

::: exercise build-pipeline "Build a pipeline"
Write `make_model()`. It returns a pipeline that fills holes with the median, then scales, and then uses `LogisticRegression`. (All the columns are numbers.)

```starter
import numpy as np
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

def make_model():
    return LogisticRegression()

X = np.array([[1, 200], [2, np.nan], [8, 900], [9, 850]])
model = make_model()
```
hint: `make_pipeline(first, second, third)`, in this order.
```solution
import numpy as np
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

def make_model():
    return make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), LogisticRegression())

X = np.array([[1, 200], [2, np.nan], [8, 900], [9, 850]])
model = make_model().fit(X, [0, 0, 1, 1])
print(model.predict([[1, np.nan], [9, 900]]))
```

```tests
_X = np.array([[1, 200], [2, np.nan], [8, 900], [9, 850], [np.nan, 100], [7, 5000]])
# It can deal with holes
try:
    _m = make_model().fit(_X, [0, 0, 1, 1, 0, 1])
except ValueError as _problem:
    raise AssertionError(f"With a hole in the data it stops: {str(_problem).splitlines()[0]}") from None
assert _m.predict([[1, np.nan], [9, 900]]).tolist() == [0, 1]
# The right steps, in the right order
_steps = [type(_s).__name__ for _s in _m.named_steps.values()]
assert _steps == ["SimpleImputer", "StandardScaler", "LogisticRegression"], f"The steps are {_steps}."
# The median, not the mean
assert _m[0].statistics_[1] == 850, f"The hole in the second column is filled with {_m[0].statistics_[1]}. The median is 850."
```
```wrong
import numpy as np
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

def make_model():
    return make_pipeline(SimpleImputer(), StandardScaler(), LogisticRegression())
```
:::

::: exercise own-folds "Make the folds yourself"
Write `folds(n, k)`. It divides the positions 0 to `n - 1` into `k` tests. Return a list of pairs `(train, test)`, both lists of positions. Position `i` belongs to test number `i % k`.

```starter
def folds(n, k):
    return [(list(range(n)), list(range(n)))] * k

for train, test in folds(5, 2):
    print(train, test)
```
hint: For test number `t`: the test positions are those with `i % k == t`, and all the others are for training.
```solution
def folds(n, k):
    pairs = []
    for t in range(k):
        test = [i for i in range(n) if i % k == t]
        train = [i for i in range(n) if i % k != t]
        pairs.append((train, test))
    return pairs

for train, test in folds(5, 2):
    print(train, test)
```

```tests
_f = folds(5, 2)
# Two folds
assert [tuple(map(list, _p)) for _p in _f] == [([1, 3], [0, 2, 4]), ([0, 2, 4], [1, 3])], f"I got {_f}."
# Every position is in exactly one test
_f = folds(11, 4)
assert sorted(i for _, test in _f for i in test) == list(range(11)), "Each position should be tested exactly once."
# Training and test never overlap
assert all(not set(a) & set(b) and len(a) + len(b) == 11 for a, b in _f), "What's in the test may not be in the training."
```
```wrong
def folds(n, k):
    size = n // k
    pairs = []
    for t in range(k):
        test = list(range(t * size, (t + 1) * size))
        pairs.append(([i for i in range(n) if i not in test], test))
    return pairs
```
:::

::: exercise pick-simplest "Good enough, and simple"
`results` is a list of `(name, scores)`, from the simplest to the most complicated model. Write `choose(results, margin=0.01)`. Find the highest average score. Then return the name of the **first** (so the simplest) model whose average is at most `margin` lower than that.

```starter
def choose(results, margin=0.01):
    return max(results, key=lambda pair: sum(pair[1]))[0]

print(choose([("line", [0.90, 0.92]), ("forest", [0.91, 0.92])]))
```
hint: First calculate all the averages. Then loop from the beginning, and return the first one that's good enough.
```solution
def choose(results, margin=0.01):
    averages = [(name, sum(scores) / len(scores)) for name, scores in results]
    best = max(average for _, average in averages)
    for name, average in averages:
        if average >= best - margin - 1e-12:
            return name

print(choose([("line", [0.90, 0.92]), ("forest", [0.91, 0.92])]))
```

```tests
_r = [("line", [0.90, 0.92]), ("tree", [0.80, 0.70]), ("forest", [0.91, 0.92])]
# Hardly any difference: take the simple one
assert choose(_r) == "line", f"I got {choose(_r)!r}."
# A real difference
assert choose([("line", [0.80, 0.82]), ("forest", [0.91, 0.92])]) == "forest"
# Another margin
assert choose([("line", [0.80]), ("tree", [0.88]), ("forest", [0.90])], margin=0.05) == "tree", "With a margin of 0.05, the tree is good enough, and simpler than the forest."
```
```wrong
def choose(results, margin=0.01):
    best = None
    for name, scores in results:
        average = sum(scores) / len(scores)
        if best is None or average > best[1]:
            best = (name, average)
    return best[0]
```
:::

## Quiz

```quiz
? What's the advantage of a pipeline?
- It makes the model smarter :: The model itself is the same.
+ The same preparation is done for training, testing and new data :: And the test part can't leak into the training.
- It draws charts :: It doesn't.

? What does `cross_val_score(..., cv=5)` do?
- It trains one model on five computers :: It trains five models.
+ It trains and tests five times, each time with another part as the test :: So you see how much the score depends on luck.
- It tests one model five times on the same data :: Then you'd get the same score five times.

? What's different about clustering?
- It only works for numbers :: So do most models.
+ There are no right answers to learn from :: The groups come out of the data itself.
- It's always right :: You can't even say what "right" means.
```
