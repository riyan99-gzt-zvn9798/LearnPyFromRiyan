---
id: 11.7
title: Science maths with SciPy and SymPy
summary: Let the computer solve equations: exactly with symbols, or very precisely with numbers.
before: NumPy (lessons 9.1 and 9.2) and charts (lesson 9.10)
related: 8.13, 9.1, 9.10, 9.12, 11.8
source: GE122 | Scipy Lecture Notes | the Scientific Python Lectures community | sympy: Symbolic Mathematics in Python, and SciPy: high-level scientific computing | https://lectures.scientific-python.org/packages/sympy.html
---

## What it is and when to use it

There are two ways to do maths with a computer.

- **SymPy** works with letters, as you did at school. It gives an exact answer: `x = √2`, or a formula. Good for understanding, checking your homework, and working out a formula before you program it.
- **SciPy** works with numbers. It gives an answer that's very precise, but not exact: `1.4142135623730951`. Good for real measurements, and for the many problems that don't have a neat formula.

This guide assumes that you know the maths from your school or studies. It shows how to do it in Python.

## Set it up

```still "In your virtual environment"
python -m pip install scipy sympy matplotlib
```

The examples run here. The first one takes a moment, because the packages have to be loaded.

| Question | SymPy | SciPy |
|---|---|---|
| where is it zero? | `solve` | `root_scalar` |
| where is it lowest? | `diff` and `solve` | `minimize_scalar` |
| the area below a line | `integrate` | `quad` |
| how does it change over time? | `dsolve` | `solve_ivp` |
| which line fits best? | | `curve_fit` |

In SciPy, these functions are in two parts: `scipy.optimize` for finding a place, and `scipy.integrate` for adding up along the way.

## Examples

### With letters

```python "Solve, differentiate, integrate"
from sympy import Eq, Rational, cos, diff, expand, factor, integrate, pi, simplify, solve, sqrt, symbols

x, w = symbols("x w", positive=True)

print(expand((x + 2) * (x - 5)), "=", factor(x**2 - 3*x - 10))
print("solutions:", solve(Eq(x**2, 2), x))
print("slope:", diff(x**3 * cos(x), x))
print("area:", integrate(x**2, (x, 0, 3)))
print(Rational(1, 3) + Rational(1, 6), sqrt(72), simplify((x**2 - 1) / (x + 1)))
print(pi.evalf(30))
```
```output
x**2 - 3*x - 10 = (x - 5)*(x + 2)
solutions: [sqrt(2)]
slope: -x**3*sin(x) + 3*x**2*cos(x)
area: 9
1/2 6*sqrt(2) x - 1
3.14159265358979323846264338328
```

First you say which letters you're going to use, with `symbols`. With `positive=True`, SymPy knows that the letter is above zero, so it leaves out the solution `-sqrt(2)`. `evalf` makes a number of it, with as many digits as you like.

### Which box holds the most?

You have a sheet of cardboard of 30 by 20 cm. You cut a square out of each corner, and fold up the sides. How large should the squares be?

```python "From a formula to a number"
from sympy import diff, lambdify, solve, symbols

x = symbols("x", positive=True)
volume = x * (30 - 2*x) * (20 - 2*x)

flat = solve(diff(volume, x), x)
best = [s for s in flat if s < 10][0]
print(best)
print(f"cut {best.evalf(4)} cm, and it holds {volume.subs(x, best).evalf(6)} cubic cm")

quick = lambdify(x, volume)
print([quick(cut) for cut in range(1, 8)])
```
```output
25/3 - 5*sqrt(7)/3
cut 3.924 cm, and it holds 1056.31 cubic cm
[504, 832, 1008, 1056, 1000, 864, 672]
```

At the highest point, the slope is zero. `subs` fills in a value for a letter. And `lambdify` makes an ordinary, fast Python function out of a formula, which also works with NumPy arrays.

### With numbers

```python "Without a formula for the answer"
import numpy as np
from scipy import integrate, optimize

def f(x):
    return np.cos(x) - x

answer = optimize.root_scalar(f, bracket=[0, 1])
print("cos(x) is x at", answer.root, "- found?", answer.converged)

area, error = integrate.quad(lambda x: np.exp(-x**2), -np.inf, np.inf)
print("area:", area, "- square root of pi:", np.sqrt(np.pi))

lowest = optimize.minimize_scalar(lambda x: (x - 2)**2 + np.sin(5 * x), bounds=(0, 4))
print("lowest near", round(lowest.x, 4), "with", round(lowest.fun, 4))
```
```output
cos(x) is x at 0.7390851332151559 - found? True
area: 1.7724538509055159 - square root of pi: 1.7724538509055159
lowest near 2.1844 with -0.9633
```

There's no formula for the number where `cos(x)` is `x`. `root_scalar` keeps halving the piece between 0 and 1 in clever ways, until it's precise enough. The function must be above zero at one end of the `bracket`, and below zero at the other.

Note `minimize_scalar`: it finds *a* low point, and perhaps there's a lower one further on. So draw the function first, and look.

### A realistic one: how does the sunflower grow?

You measured a sunflower each week. Plants often grow slowly at first, then fast, and then slowly again, up to a certain height. There's a formula for that, with three unknown numbers. Which ones fit your measurements best?

```python "A curve through your measurements"
import matplotlib.pyplot as plt
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import curve_fit

week = np.arange(0, 12)
height = np.array([8, 13, 22, 36, 58, 85, 118, 147, 172, 186, 196, 201])

def growth(t, top, speed, middle):
    """S-shaped: `top` is the final height, `middle` the week in which it's halfway."""
    return top / (1 + np.exp(-speed * (t - middle)))

numbers, spread = curve_fit(growth, week, height, p0=[200, 1, 5])
for name, value, error in zip(["top", "speed", "middle"], numbers, np.sqrt(np.diag(spread))):
    print(f"{name:6} {value:7.2f} ± {error:.2f}")
print("largest miss:", round(np.abs(growth(week, *numbers) - height).max(), 1), "cm")

# The same thing as a rule for each moment: the growth depends on the height
top, speed, middle = numbers
rule = solve_ivp(lambda t, h: speed * h * (1 - h / top), [0, 20], [growth(0, *numbers)], t_eval=[10, 20], rtol=1e-8)
print("by the rule:", rule.y[0].round(1), "by the formula:", growth(np.array([10, 20]), *numbers).round(1))

t = np.linspace(0, 20, 200)
plt.figure(figsize=(6, 3.5))
plt.plot(week, height, "o", label="measured")
plt.plot(t, growth(t, *numbers), label="the curve that fits best")
plt.xlabel("week")
plt.ylabel("height in cm")
plt.legend()
plt.tight_layout()
plt.show()
```
```output
top     209.36 ± 0.98
speed     0.61 ± 0.01
middle    5.58 ± 0.03
largest miss: 1.8 cm
by the rule: [196.  209.3] by the formula: [196.  209.3]
```

- `p0` is your guess to begin with. A reasonable guess often makes the difference between a good answer and nonsense.
- `spread` tells how certain the numbers are. If `±` is large, you don't have enough measurements.
- `solve_ivp` goes step by step through time, following a rule: "this is how fast it changes now". You need that when there's no formula, and that's nearly always so in real life.

> **Try this:** leave out the last six measurements. What happens to `top`, and to its uncertainty?

## Common mistakes

### `1/3` in SymPy

`1/3` is worked out by Python first, and gives `0.3333333333333333`. Write `Rational(1, 3)`, or `x / 3`.

### Believing every answer

`curve_fit` and `minimize` always try something, and can end up in the wrong place. Look at a chart, and fill in the answer in your function to check it.

### Mixing `math`, `numpy` and `sympy`

`math.cos` only takes a number, `np.cos` a whole array, and `sympy.cos` a letter. If you get a strange `TypeError`, look at where your `cos` comes from.

## Exercises

::: exercise sym-parabola "Three facts about a parabola"
Write `about(a, b, c)` for the parabola `a*x**2 + b*x + c`. Use SymPy, and return a tuple with: the sorted list of places where it's zero (only real numbers), and the x of its top or lowest point. All answers are exact.

```starter
from sympy import diff, solve, symbols

def about(a, b, c):
    x = symbols("x", real=True)
    return [], 0

print(about(1, -2, -1))
```
hint: `solve(formula, x)` gives a list, and with `real=True` for the letter, only the real ones.
hint: At the top, `diff(formula, x)` is zero.
```solution
from sympy import diff, solve, symbols

def about(a, b, c):
    x = symbols("x", real=True)
    formula = a * x**2 + b * x + c
    return sorted(solve(formula, x)), solve(diff(formula, x), x)[0]

print(about(1, -2, -1))
```

```tests
from sympy import Rational as _R, sqrt as _s, simplify as _z
# Two places
_zeros, _top = about(1, -2, -1)
assert [_z(_a - _b) for _a, _b in zip(_zeros, [1 - _s(2), 1 + _s(2)])] == [0, 0] and len(_zeros) == 2, f"For x² - 2x - 1 I got {_zeros}. It should be exact: 1 - sqrt(2) and 1 + sqrt(2)."
assert _top == 1, f"The lowest point is at 1, not {_top}."
# One place, and none
assert about(1, -6, 9) == ([3], 3), f"For x² - 6x + 9 I got {about(1, -6, 9)}."
assert about(1, 0, 4) == ([], 0), f"x² + 4 is never zero, but I got {about(1, 0, 4)}."
# A fraction stays a fraction
assert about(3, 1, 0) == ([_R(-1, 3), 0], _R(-1, 6)), f"For 3x² + x I got {about(3, 1, 0)}."
```
```wrong
from sympy import diff, solve, symbols

def about(a, b, c):
    x = symbols("x")
    formula = a * x**2 + b * x + c
    return sorted(solve(formula, x), key=str), -b / (2 * a)
```
:::

::: exercise when-equal "When does the new one pay off?"
An old fridge uses 320 kWh a year. A new one uses 110, but costs 540 euros now. Electricity costs `price` per kWh this year, and gets 4% more expensive each year. After how many years is the new one cheaper? Write `pays_off(price)`, which returns the time in years as a float. Work it out with `root_scalar`. After `t` years, the electricity for one kWh a year has cost `price * ((1.04 ** t - 1) / log(1.04))`.

```starter
from math import log
from scipy.optimize import root_scalar

def pays_off(price):
    return 0.0

print(pays_off(0.30))
```
hint: Write a function `difference(t)`: what you've saved after `t` years, minus 540.
hint: It's below zero at `t = 0`, and above zero after a long time, such as 200 years.
```solution
from math import log
from scipy.optimize import root_scalar

def pays_off(price):
    def difference(t):
        cost = price * ((1.04 ** t - 1) / log(1.04))
        return (320 - 110) * cost - 540
    return root_scalar(difference, bracket=[0, 200]).root

print(pays_off(0.30))
```

```tests
def _saved(price, t):
    return 210 * price * ((1.04 ** t - 1) / log(1.04)) - 540
# At this price
_t = pays_off(0.30)
assert isinstance(_t, float) and abs(_t - 7.39) < 0.02, f"With 0.30 per kWh I got {_t}. It should be about 7.4 years."
# The answer is right for several prices
for _p in (0.1, 0.2, 0.45, 1.0):
    assert abs(_saved(_p, pays_off(_p))) < 0.01, f"With {_p} per kWh, after {pays_off(_p):.2f} years you've saved {_saved(_p, pays_off(_p)) + 540:.0f} euros, and not 540."
# More expensive electricity: sooner
assert pays_off(0.5) < pays_off(0.3)
```
```wrong
def pays_off(price):
    return 540 / ((320 - 110) * price)
```
:::

## Where to go next

- The [SciPy tutorial](https://docs.scipy.org/doc/scipy/tutorial/) and the [SymPy tutorial](https://docs.sympy.org/latest/tutorials/intro-tutorial/) are both good.
- In a Jupyter notebook, SymPy shows real formulas instead of text.
- For large systems of equations, look at `numpy.linalg.solve`.
- *Python Programming and Numerical Methods*, in the book list of this site, explains how these methods work inside.
