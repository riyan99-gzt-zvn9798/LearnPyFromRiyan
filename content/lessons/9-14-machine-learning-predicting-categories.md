---
id: 9.14
title: Machine learning: predicting categories
summary: Spam or not, which flower, ill or healthy: teach a model to choose, and see what it gets wrong.
before: predicting numbers (lesson 9.13)
related: 9.12, 9.13, 9.15, 9.16
source: GE009 | An Introduction to Statistical Learning with Applications in Python | Gareth James, Daniela Witten, Trevor Hastie, Robert Tibshirani and Jonathan Taylor | chapter 4, Classification | https://www.statlearning.com
source: GE097 | Python Data Science Handbook | Jake VanderPlas | Introducing Scikit-Learn, and Hyperparameters and Model Validation | https://jakevdp.github.io/PythonDataScienceHandbook/05.03-hyperparameters-and-model-validation.html
---

## What it is and when to use it

Will this customer leave? Is this mail spam? Which flower is this? The answer isn't a number, but one of a few **classes**. Predicting that is called **classification**.

You work in the same way as in [[9.13|the previous lesson]]: features, a target, split, `fit`, `predict`. What's different is how you measure success. "95 percent right" sounds great. But if only 5 in 100 people have the illness, a "model" that always says *healthy* is also 95 percent right, and it never finds anyone. So you have to look at *which* mistakes it makes.

## The syntax

```syntax
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.neighbors import KNeighborsClassifier

model = KNeighborsClassifier(n_neighbors=5)
model.fit(X_train, y_train)
model.score(X_test, y_test)
model.predict_proba(X_test)
confusion_matrix(y_test, model.predict(X_test))
---
KNeighborsClassifier(n_neighbors=5) :: Looks at the 5 examples that are most alike, and lets them vote.
model.score(X_test, y_test) :: The part that's right: the **accuracy**.
model.predict_proba(X_test) :: How sure it is: a probability for each class.
confusion_matrix( :: A table: what it really was (rows) against what the model said (columns).
```

### Four well-known models

- `LogisticRegression` gives each feature a weight. It's simple and quick, and a good start.
- `KNeighborsClassifier` asks: who looks most like this? Bring the features to the same scale first.
- `DecisionTreeClassifier` asks a series of questions. You can read it, but it overfits easily.
- `RandomForestClassifier` lets a hundred trees vote. It's strong, without much tuning.

### Two kinds of mistakes

For a yes-or-no question, such as "is it spam?":

- **Precision**: when it says spam, how often is that right?
- **Recall**: of all the spam, how much does it find?

You can't have both at 100 percent. A strict filter lets some spam through. A keen one throws away good mail. Which mistake is worse? That depends on what it's for, and you decide that, not the computer.

## Examples

### Which flower is it?

```python "150 irises"
from sklearn.datasets import load_iris
from sklearn.metrics import confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier

iris = load_iris()
print(iris.feature_names)
print(iris.target_names, iris.data.shape)

X_train, X_test, y_train, y_test = train_test_split(
    iris.data, iris.target, test_size=0.3, random_state=4, stratify=iris.target)

model = KNeighborsClassifier(n_neighbors=5).fit(X_train, y_train)
print("right:", f"{model.score(X_test, y_test):.0%}")
print(confusion_matrix(y_test, model.predict(X_test)))

flower = [[5.9, 3.0, 4.9, 1.7]]
print(iris.target_names[model.predict(flower)], model.predict_proba(flower))
```
```output
['sepal length (cm)', 'sepal width (cm)', 'petal length (cm)', 'petal width (cm)']
['setosa' 'versicolor' 'virginica'] (150, 4)
right: 98%
[[15  0  0]
 [ 0 14  1]
 [ 0  0 15]]
['virginica'] [[0.  0.4 0.6]]
```

This famous little dataset comes with scikit-learn. In the table, each row is a real kind, and each column what the model said. On the diagonal, it was right. One versicolor was taken for a virginica.

`stratify` makes sure that each kind is equally present in both parts.

### 97 percent right, and useless

```python "A rare illness"
import numpy as np
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import precision_score, recall_score
from sklearn.model_selection import train_test_split

rng = np.random.default_rng(2)
ill = rng.random(5000) < 0.03
X = np.column_stack([rng.normal(0, 1, 5000) + 2.0 * ill, rng.normal(0, 1, 5000) + 1.2 * ill])
X_train, X_test, y_train, y_test = train_test_split(X, ill, random_state=1, stratify=ill)

models = {
    "always says healthy": DummyClassifier(strategy="most_frequent"),
    "ordinary model": LogisticRegression(),
    "takes illness seriously": LogisticRegression(class_weight="balanced"),
}
for name, model in models.items():
    said = model.fit(X_train, y_train).predict(X_test)
    print(f"{name:24} right {(said == y_test).mean():.0%}, "
          f"finds {recall_score(y_test, said):.0%} of the ill, "
          f"right about {precision_score(y_test, said, zero_division=0):.0%} of those")
```
```output
always says healthy      right 97%, finds 0% of the ill, right about 0% of those
ordinary model           right 98%, finds 26% of the ill, right about 69% of those
takes illness seriously  right 87%, finds 88% of the ill, right about 15% of those
```

Look only at "right", and the first model is nearly as good as the second, though it never finds anyone. With `class_weight="balanced"`, a missed patient counts as heavily as a false alarm. It finds most of them, and in return it worries many healthy people: only one in seven alarms is right. For a first test, followed by a better one, that may be just what you want.

### A tree that you can read

```python "Questions and answers"
import pandas as pd
from sklearn.tree import DecisionTreeClassifier, export_text

visits = pd.DataFrame({
    "pages":   [1, 2, 9, 12, 3, 15, 8, 1, 11, 2, 7, 14],
    "minutes": [1, 1, 6, 2, 9, 12, 7, 2, 8, 1, 2, 9],
    "member":  [0, 0, 1, 0, 1, 1, 0, 0, 1, 1, 0, 0],
    "buys":    ["no", "no", "yes", "no", "yes", "yes", "yes", "no", "yes", "no", "no", "yes"],
})
X = visits[["pages", "minutes", "member"]]
tree = DecisionTreeClassifier(max_depth=2, random_state=0).fit(X, visits["buys"])

print(export_text(tree, feature_names=list(X.columns)))
print(tree.predict(pd.DataFrame({"pages": [2], "minutes": [5], "member": [0]})))
```
```output
|--- minutes <= 4.00
|   |--- class: no
|--- minutes >  4.00
|   |--- class: yes

['yes']
```

The model has found that one question is enough: do they stay longer than 4 minutes? Models like this are popular where you have to explain a decision. (Twelve visits are far too few for a real conclusion, of course.)

### A realistic one: how strict should the model be?

```python "Simple or complicated, strict or keen"
import numpy as np
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

data = load_breast_cancer()
X_train, X_test, y_train, y_test = train_test_split(data.data, data.target, random_state=0, stratify=data.target)

for k in [1, 5, 15, 150]:
    model = make_pipeline(StandardScaler(), KNeighborsClassifier(k)).fit(X_train, y_train)
    print(f"{k:>3} neighbours: training {model.score(X_train, y_train):.0%}, test {model.score(X_test, y_test):.0%}")

model = make_pipeline(StandardScaler(), KNeighborsClassifier(15)).fit(X_train, y_train)
sure = model.predict_proba(X_test)[:, 0]              # how sure is it that the tumour is malignant?
malignant = y_test == 0
for border in [0.5, 0.2]:
    alarm = sure >= border
    print(f"alarm from {border:.0%}: missed {(malignant & ~alarm).sum()} of {malignant.sum()}, "
          f"false alarms {(~malignant & alarm).sum()} of {(~malignant).sum()}")
```
```output
  1 neighbours: training 100%, test 95%
  5 neighbours: training 98%, test 95%
 15 neighbours: training 98%, test 95%
150 neighbours: training 91%, test 90%
alarm from 50%: missed 6 of 53, false alarms 1 of 90
alarm from 20%: missed 2 of 53, false alarms 13 of 90
```

With 1 neighbour, the model knows the training part by heart: 100 percent. That says nothing, because for new cases it does no better than with 5 or 15. With 150, it's too coarse.

And then: from which probability do you sound the alarm? At 50 percent, some sick people are missed. At 20 percent, fewer are missed, and there are more false alarms. That choice belongs to a doctor, not to the default setting of a package. (This is an exercise with a well-known dataset. A real medical test needs a great deal more.)

> **Try this:** at which border does it miss nobody? How many false alarms does that cost?

## Common mistakes

### Only looking at the accuracy

If one class is much larger than the other, a high accuracy means nothing. Always look at the confusion matrix, and compare with a `DummyClassifier`.

### Features on different scales

```python wrong "Income shouts, age whispers"
import numpy as np
from sklearn.neighbors import KNeighborsClassifier

X = np.array([[20, 30000], [22, 60000], [61, 31000], [65, 59000]])       # age and income
y = ["young", "young", "old", "old"]
model = KNeighborsClassifier(1).fit(X, y)
print(model.predict([[21, 58900]]))
```
```output
['old']
```

Someone of 21 is "old"? For the distance, 100 euros difference in income counts far more than 44 years. Bring the columns to the same scale, with `StandardScaler` in a pipeline:

```python fixed "Both count equally"
import numpy as np
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

X = np.array([[20, 30000], [22, 60000], [61, 31000], [65, 59000]])
y = ["young", "young", "old", "old"]
model = make_pipeline(StandardScaler(), KNeighborsClassifier(1)).fit(X, y)
print(model.predict([[21, 58900]]))
```
```output
['young']
```

### The past in your data

A model that learns from old decisions learns the old prejudices too. If a company hired mostly men, a model trained on that will prefer men, even if you leave out the column "sex": it finds hobbies and schools that go with it. If a model decides about people, check how it does for different groups, and let a person have the last word.

### Different categories in training and use

If a class never occurs in the training data, the model will never predict it. It can't say "I've never seen anything like this". It always chooses one of the classes it knows.

## Exercises

::: exercise own-confusion "Count the mistakes"
Write `counts(real, said)` for a yes-or-no question. Both are lists of `True` and `False`. Return a dictionary with `"hits"` (really true, and said so), `"missed"`, `"false alarms"` and `"correct no"`.

```starter
def counts(real, said):
    return {"hits": 0, "missed": 0, "false alarms": 0, "correct no": 0}

print(counts([True, True, False, False], [True, False, True, False]))
```
hint: `zip(real, said)`, and four cases.
```solution
def counts(real, said):
    names = {(True, True): "hits", (True, False): "missed", (False, True): "false alarms", (False, False): "correct no"}
    result = {name: 0 for name in names.values()}
    for pair in zip(real, said):
        result[names[pair]] += 1
    return result

print(counts([True, True, False, False], [True, False, True, False]))
```

```tests
# One of each
assert counts([True, True, False, False], [True, False, True, False]) == {"hits": 1, "missed": 1, "false alarms": 1, "correct no": 1}
# Missed and false alarms aren't the same
_got = counts([True, True, True, False], [False, False, True, False])
assert _got == {"hits": 1, "missed": 2, "false alarms": 0, "correct no": 1}, f"I got {_got}."
# Nothing
assert counts([], []) == {"hits": 0, "missed": 0, "false alarms": 0, "correct no": 0}
```
```wrong
def counts(real, said):
    pairs = list(zip(real, said))
    return {
        "hits": pairs.count((True, True)),
        "missed": pairs.count((False, True)),
        "false alarms": pairs.count((True, False)),
        "correct no": pairs.count((False, False)),
    }
```
:::

::: exercise precision-recall "Precision and recall"
Write `quality(real, said)`, which returns `(precision, recall)`. If the model never says "yes", the precision is 0. If there was nothing to find, the recall is 0.

```starter
def quality(real, said):
    return 1.0, 1.0

print(quality([1, 1, 1, 0, 0], [1, 1, 0, 1, 0]))
```
hint: Precision: hits divided by everything that it said yes to.
hint: Recall: hits divided by everything that was really yes.
```solution
def quality(real, said):
    hits = sum(1 for r, s in zip(real, said) if r and s)
    alarms, there = sum(map(bool, said)), sum(map(bool, real))
    return (hits / alarms if alarms else 0), (hits / there if there else 0)

print(quality([1, 1, 1, 0, 0], [1, 1, 0, 1, 0]))
```

```tests
# Two of the three
_p, _r = quality([1, 1, 1, 0, 0], [1, 1, 0, 1, 0])
assert abs(_p - 2 / 3) < 1e-9 and abs(_r - 2 / 3) < 1e-9, f"I got {(_p, _r)}."
# They're different things
_p, _r = quality([1, 1, 1, 1, 0], [1, 0, 0, 0, 0])
assert (_p, _r) == (1, 0.25), f"It's careful but misses a lot: that should give (1, 0.25), and I got {(_p, _r)}."
# Never a yes, and nothing to find
assert tuple(quality([1, 0], [0, 0])) == (0, 0) and tuple(quality([0, 0], [1, 0])) == (0, 0)
```
```wrong
def quality(real, said):
    hits = sum(1 for r, s in zip(real, said) if r and s)
    return hits / max(1, sum(real)), hits / max(1, sum(said))
```
:::

::: exercise best-k "Find the best number of neighbours"
Write `best_k(X_train, y_train, X_check, y_check, options)`. Train a `KNeighborsClassifier` for each number in `options`, and return the one with the highest score on the **check** part. If two are equally good, take the first.

```starter
from sklearn.neighbors import KNeighborsClassifier

def best_k(X_train, y_train, X_check, y_check, options):
    return options[0]
```
hint: `max(options, key=...)` returns the first of the best ones.
```solution
from sklearn.neighbors import KNeighborsClassifier

def best_k(X_train, y_train, X_check, y_check, options):
    def score(k):
        return KNeighborsClassifier(k).fit(X_train, y_train).score(X_check, y_check)
    return max(options, key=score)
```
The part that you use for choosing isn't an honest test any more: you've picked what works best for it. So you need three parts: to train, to choose, and for the final test. Or cross-validation, in [[9.15|the next lesson]].

```tests
import numpy as np
_r = np.random.default_rng(4)
_X = _r.normal(0, 1, (300, 2))
_y = (_X[:, 0] + _r.normal(0, 0.9, 300) > 0).astype(int)
_a, _b, _c, _d = _X[:150], _y[:150], _X[150:], _y[150:]
_scores = {k: KNeighborsClassifier(k).fit(_a, _b).score(_c, _d) for k in (1, 5, 25, 149)}
_want = max(_scores, key=_scores.get)
# The best one on the check part
assert best_k(_a, _b, _c, _d, [1, 5, 25, 149]) == _want, f"I got {best_k(_a, _b, _c, _d, [1, 5, 25, 149])}, and the scores are {_scores}."
# Not on the training part, where 1 always wins
assert best_k(_a, _b, _c, _d, [1, 25]) == 25, "With 1 neighbour, the training part is always perfect. Look at the check part."
# Equally good: the first
assert best_k([[0], [9]], [0, 1], [[1], [8]], [0, 1], [1, 1]) == 1
```
```wrong
from sklearn.neighbors import KNeighborsClassifier

def best_k(X_train, y_train, X_check, y_check, options):
    def score(k):
        return KNeighborsClassifier(k).fit(X_train, y_train).score(X_train, y_train)
    return max(options, key=score)
```
:::

## Quiz

```quiz
? One in a thousand transactions is fraud. A model is 99.9 percent right. Is it good?
- Yes, that's nearly perfect :: Always saying "no fraud" is just as right.
+ You can't tell :: Ask how much of the fraud it finds.
- No, it should be 100 percent :: No model gets that.

? A spam filter: which one is more annoying if it's low?
- Recall: some spam comes through :: Annoying, but you delete it.
+ Precision: good mail ends up in the spam folder :: You may miss something important, and never know it.
- Neither, only the accuracy counts :: The accuracy hides which mistakes are made.

? Why do you scale features for `KNeighborsClassifier`?
- It makes the numbers easier to read :: It's about the distances.
+ Otherwise a column with large numbers decides everything :: A distance adds up all the columns.
- Every model requires it :: A decision tree doesn't care.
```
