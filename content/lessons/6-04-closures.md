---
id: 6.4
title: Closures
summary: A function that remembers the variables of the place where it was made.
before: functions as values (lesson 3.10) and scope (lesson 2.10)
related: 2.10, 3.10, 6.5, 6.6
source: GE023 | Composing Programs | John DeNero | 2.4 Mutable Data, Local State | https://composingprograms.com/3ed/pages/24-mutable-data.html
source: GE042 | The Hitchhiker's Guide to Python | Kenneth Reitz and others | Common Gotchas, Late Binding Closures | https://docs.python-guide.org/writing/gotchas/
source: GE093 | Python documentation | Python Software Foundation | language reference, section 4.2, Naming and binding, and the nonlocal statement | https://docs.python.org/3/reference/executionmodel.html#naming-and-binding
---

## What it is and when to use it

You can define a function inside another function, and return it. That inner function can still use the variables of the outer one, even after the outer one has finished. A function together with the variables it remembers is called a **closure**.

It's a light way to make "a function with some settings built in":

- `make_discount(10)` gives a function that takes 10 percent off
- a button gets a function that remembers which button it is
- a counter that nobody else can touch

It's like a very small object with one method. If you need two methods, or want to look inside, make a class. And closures are what decorators are made of, in [[6.5|the next lesson]].

## The syntax

```syntax
def make_counter():
    count = 0

    def step():
        nonlocal count
        count += 1
        return count

    return step

click = make_counter()
click()
---
count = 0 :: A variable of the outer function.
def step(): :: The inner function. It can read `count`.
nonlocal count :: Needed if the inner function gives `count` a new value. It says: I mean the one outside.
return step :: Without brackets: return the function itself.
click = make_counter() :: Every call makes a new `count`, with a function of its own.
```

To *read* a variable from outside, you don't need `nonlocal`. Nor to change what's in a list or dictionary, as with `items.append(1)`. Only an assignment, `count = ...` or `count += ...`, needs it.

## See it happen

```visual "The variable stays alive"
def make_adder(n):
    def add(x):
        return x + n
    return add

plus5 = make_adder(5)
a = plus5(1)
b = plus5(10)
---
- The outer function is defined.
- It's called with 5, so in there `n` is 5.
- Now the inner function is made.
- It isn't called, but returned.
- `make_adder` has finished. Its result, a function, is now called `plus5`.
- We call it with 1. Look: `n` is there too, and it's still 5.
- 1 + 5.
- So `a` is 6.
- The same function again, with 10.
- It uses the same `n`.
- And `b` is 15.
```

`plus5` still knows that `n` is 5, although `make_adder` finished long ago.

## Examples

### Functions with a setting built in

```python "Two discounts"
def make_discount(percent):
    def price_after(price):
        return round(price * (100 - percent) / 100, 2)
    return price_after

sale = make_discount(20)
friends = make_discount(50)

print(sale(80), friends(80))
print([sale(price) for price in [10, 25, 60]])
```
```output
64.0 40.0
[8.0, 20.0, 48.0]
```

Each function has its own `percent`. They don't get in each other's way.

### Something that remembers

```python "An average that goes on"
def make_average():
    numbers = []

    def add(number):
        numbers.append(number)
        return sum(numbers) / len(numbers)

    return add

temperature = make_average()
print(temperature(20))
print(temperature(24))
print(temperature(19))
```
```output
20.0
22.0
21.0
```

There's no `nonlocal` here. The list itself changes, but the name `numbers` keeps pointing to the same list.

### Hide the details

```python "Only the first time"
def once(function):
    """Give a function that runs the first time, and after that only gives the same answer."""
    result = []

    def wrapper():
        if not result:
            result.append(function())
        return result[0]

    return wrapper

def load_settings():
    print("(reading the settings)")
    return {"theme": "dark"}

settings = once(load_settings)
print(settings()["theme"])
print(settings()["theme"])
```
```output
(reading the settings)
dark
dark
```

`once` gets a function, and gives a better one back. Remember this shape. It's exactly what a decorator does.

### A realistic one: rules made from settings

```python "Check a form with small functions"
def longer_than(size):
    def check(text):
        return None if len(text) > size else f"must be longer than {size} characters"
    return check

def one_of(*choices):
    def check(text):
        return None if text in choices else f"must be one of {', '.join(choices)}"
    return check

def contains(sign):
    return lambda text: None if sign in text else f"must have a {sign} in it"

RULES = {
    "name": [longer_than(1)],
    "email": [longer_than(5), contains("@")],
    "size": [one_of("S", "M", "L")],
}

form = {"name": "Ana", "email": "ana", "size": "XL"}
for field, checks in RULES.items():
    for check in checks:
        problem = check(form[field])
        if problem:
            print(f"{field}: {problem}")
```
```output
email: must be longer than 5 characters
email: must have a @ in it
size: must be one of S, M, L
```

Each rule is a function that already knows its setting. The loop at the end doesn't know what the rules are. It only calls them.

> **Try this:** write `matches_field(other)`, for "repeat your password". Why is that harder with these rules?

## Common mistakes

### Forgetting `nonlocal`

```python wrong "Which count?"
def make_counter():
    count = 0

    def step():
        count += 1
        return count

    return step

make_counter()()
```
```output
Traceback (most recent call last):
  File "main.py", line 10, in <module>
    make_counter()()
    ~~~~~~~~~~~~~~^^
  File "main.py", line 5, in step
    count += 1
    ^^^^^
UnboundLocalError: cannot access local variable 'count' where it is not associated with a value
```

Because of the assignment, Python makes a new `count` inside `step`, and that one has no value yet. Write `nonlocal count` first.

### Functions made in a loop

```python wrong "They all say 3"
buttons = []
for number in [1, 2, 3]:
    buttons.append(lambda: number)

print([press() for press in buttons])
```
```output
[3, 3, 3]
```

A closure remembers the *variable*, not the value it had. There's one `number`, and when you press, the loop has long finished and it's 3. Give each function its own:

```python fixed "Keep the value of this moment"
buttons = []
for number in [1, 2, 3]:
    buttons.append(lambda number=number: number)

print([press() for press in buttons])
```
```output
[1, 2, 3]
```

A default value is worked out when the function is made. A small function that makes them, such as `make_button(number)`, works too, and is easier to read.

### Returning the answer instead of the function

```python wrong "It's called too early"
def make_greeting(name):
    def greet():
        return f"Hello, {name}"
    return greet()

hello = make_greeting("Ana")
print(hello)
print(hello())
```
```output
Hello, Ana
Traceback (most recent call last):
  File "main.py", line 8, in <module>
    print(hello())
          ~~~~~^^
TypeError: 'str' object is not callable
```

`return greet()` calls it right away, and returns the text. Write `return greet`.

## Exercises

::: exercise make-multiplier "Times what you like"
Write `make_multiplier(factor)`. It returns a function that multiplies a number by `factor`.

```starter
def make_multiplier(factor):
    return factor

triple = make_multiplier(3)
print(triple)
```
hint: Define a function `multiply(number)` inside it, and return that function.
```solution
def make_multiplier(factor):
    def multiply(number):
        return number * factor
    return multiply

triple = make_multiplier(3)
print(triple(5))
```

```tests
# Three times
assert callable(make_multiplier(3)), "make_multiplier should return a function."
assert make_multiplier(3)(5) == 15, f"make_multiplier(3)(5) gives {make_multiplier(3)(5)}."
# Two of them at the same time
_double, _tenfold = make_multiplier(2), make_multiplier(10)
assert _double(4) == 8 and _tenfold(4) == 40, "Each function should keep its own factor."
```
```wrong
current = 1

def make_multiplier(factor):
    global current
    current = factor
    def multiply(number):
        return number * current
    return multiply
```
:::

::: exercise make-stock "A stock that counts down"
Write `make_stock(amount)`. It returns a function `take(n=1)`. Each call takes `n` out of the stock and returns how many are left. If there aren't enough, it returns `None` and takes nothing.

```starter
def make_stock(amount):
    def take(n=1):
        return amount - n
    return take

take = make_stock(5)
print(take(2), take(2), take(2))
```
hint: `take` has to change `amount`, so it needs `nonlocal amount`.
```solution
def make_stock(amount):
    def take(n=1):
        nonlocal amount
        if n > amount:
            return None
        amount -= n
        return amount
    return take

take = make_stock(5)
print(take(2), take(2), take(2))
```

```tests
# It counts down
_take = make_stock(5)
_got = [_take(2), _take(2), _take(2), _take()]
assert _got == [3, 1, None, 0], f"For 2, 2, 2 and 1 out of 5, I got {_got}."
# Another stock isn't touched
assert make_stock(5)() == 4
```
```wrong
def make_stock(amount):
    def take(n=1):
        nonlocal amount
        amount -= n
        return amount if amount >= 0 else None
    return take
```
:::

::: exercise loop-trap "Repair the menu"
Each function in `actions` should print the name of its own dish. Now they all give the last one. Repair `make_actions`.

```starter
def make_actions(dishes):
    actions = {}
    for dish in dishes:
        actions[dish] = lambda: f"One {dish}, please"
    return actions

actions = make_actions(["soup", "pasta"])
print(actions["soup"]())
```
hint: All the lambdas look at the same variable `dish`.
hint: Give the lambda a default value, or write a small function `make_action(dish)`.
```solution
def make_actions(dishes):
    actions = {}
    for dish in dishes:
        actions[dish] = lambda dish=dish: f"One {dish}, please"
    return actions

actions = make_actions(["soup", "pasta"])
print(actions["soup"]())
```

```tests
# Every action has its own dish
_a = make_actions(["soup", "pasta", "cake"])
assert _a["soup"]() == "One soup, please", f"The soup says {_a['soup']()!r}."
assert _a["cake"]() == "One cake, please" and _a["pasta"]() == "One pasta, please"
```
```wrong
def make_actions(dishes):
    actions = {}
    for dish in dishes:
        name = dish
        actions[dish] = lambda: f"One {name}, please"
    return actions
```
:::

## Quiz

```quiz
? What does this print?
| def outer():
|     x = 1
|     def inner():
|         return x
|     x = 2
|     return inner
|
| print(outer()())
- `1` :: `inner` looks at `x` when it's called, not when it's made.
+ `2` :: A closure remembers the variable, and that one is 2 by then.
- `NameError` :: `x` is still there, because `inner` needs it.

? When do you need `nonlocal`?
- To read a variable of the outer function :: Reading works without it.
+ To give a variable of the outer function a new value :: Otherwise Python makes a new local one.
- To add something to a list from outside :: The name doesn't get a new value then.

? When is a class better than a closure?
- Always :: For one function with a setting, a closure is shorter.
+ If you need more than one method, or want to look at the data :: What's in a closure is hard to reach from outside.
- If the function has arguments :: Both can have them.
```
