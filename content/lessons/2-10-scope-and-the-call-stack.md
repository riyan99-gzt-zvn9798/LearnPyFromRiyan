---
id: 2.10
title: Scope and the call stack
summary: Where a name exists, who can see it, and how Python keeps track of functions that call functions.
before: writing functions and return values (lessons 2.7 and 2.8)
related: 2.7, 2.8, 2.12, 6.4, syntax/functions
source: GE011 | Automate the Boring Stuff with Python, 3rd edition | Al Sweigart | chapter 4, the sections on the call stack and scope | https://automatetheboringstuff.com/3e/chapter4.html
source: GE142 | Think Python, 3rd edition | Allen B. Downey | chapter 3, the sections on local variables, stack diagrams and tracebacks | https://allendowney.github.io/ThinkPython/chap03.html
source: GE138 | The Recursive Book of Recursion | Al Sweigart | chapter 1, What Is Recursion? (the sections on stacks and the call stack) | https://inventwithpython.com/recursion/chapter1.html
source: GE093 | Python documentation | Python Software Foundation | tutorial, section 4.8, Defining functions | https://docs.python.org/3/tutorial/controlflow.html#defining-functions
---

## What it is and when to use it

Every function call gets its own private workspace. The names you make in it exist only there, and they're gone when the function is done. The part of a program where a name can be used is called its **scope**.

That's good news. You can call a variable `total` in ten functions, and they never get in each other's way. You can also use a function without knowing which names its author chose.

When a function calls another function, Python puts a new workspace on top of the old one. This pile is the **call stack**. The top one is at work, and the ones below wait.

You need to understand this to know why a name "is not defined" although you can see it on your screen, and to read an error message that goes through several functions.

## The syntax

### Local and global

```syntax
rate = 0.2

def add_tax(price):
    tax = price * rate
    return price + tax
---
rate = 0.2 :: A **global** name: made outside every function. All functions can read it.
price :: A parameter is **local**: it exists only while the function runs.
tax :: So is every name that you give a value in the function.
```

### Where Python looks for a name

When you use a name, Python searches in this order, and stops at the first one it finds:

1. **L**ocal: names made in this function
2. **E**nclosing: names in a function around this one, if there is one ([[6.4|lesson 6.4]])
3. **G**lobal: names made at the top level of the file
4. **B**uilt-in: names Python always knows, such as `print` and `len`

The first letters make **LEGB**, which is how people remember it.

### Change a global name

```syntax
count = 0

def click():
    global count
    count += 1
---
global count :: In this function, `count` means the global one. Without this line, `count += 1` would try to change a local name that doesn't exist.
```

Use `global` as little as you can. If any function can change a value, it's hard to find out who did. It's nearly always better to pass a value in and return the new one.

## See it happen

```visual "One workspace per call"
def tax(p):
    t = p * 0.2
    return t

def total(p):
    t = p + tax(p)
    return t

a = total(50)
---
- Python remembers the function `tax`. Nothing runs yet.
- The same for `total`.
- The call starts a workspace for `total`, and its `p` is 50.
- `total` needs `tax`, so a second workspace goes on top. It has a `p` of its own.
- `tax` makes a local `t`.
- `tax` is about to hand back 10.
- The workspace of `tax` is gone, and its `t` with it. `total` goes on and makes its own `t`.
- `total` hands back 60.
- That workspace is gone too. Only the global names are left, and `a` is one of them.
```

## Examples

### Two names that look the same

```python "The global one doesn't change"
name = "Ana"

def rename():
    name = "Bo"
    print("In the function:", name)

rename()
print("Outside:", name)
```
```output
In the function: Bo
Outside: Ana
```

There are two variables called `name`. The line `name = "Bo"` makes a new, local one, because an assignment in a function always makes a local name.

### Reading is allowed

```python "A setting for everyone"
CURRENCY = "EUR"

def show(amount):
    print(f"{amount:.2f} {CURRENCY}")

show(12)
show(3.5)
```
```output
12.00 EUR
3.50 EUR
```

`show` has no `CURRENCY` of its own, so Python finds the global one. That's fine for settings that never change. Many people write those in capitals, as a sign to leave them alone.

### Who calls whom

```python "Workspaces go on the pile and come off"
def kitchen():
    print("    kitchen: starts")
    print("    kitchen: done")

def waiter():
    print("  waiter: starts")
    kitchen()
    print("  waiter: done")

print("guest: orders")
waiter()
print("guest: eats")
```
```output
guest: orders
  waiter: starts
    kitchen: starts
    kitchen: done
  waiter: done
guest: eats
```

`waiter` isn't finished while `kitchen` is at work. It waits, and then goes on exactly where it was.

### Read a longer traceback

```python wrong "The error is at the bottom"
def average(total, count):
    return total / count

def report(name, total, count):
    print(name, average(total, count))

report("Ana", 24, 3)
report("Bo", 0, 0)
```
```output
Ana 8.0
Traceback (most recent call last):
  File "main.py", line 8, in <module>
    report("Bo", 0, 0)
    ~~~~~~^^^^^^^^^^^^
  File "main.py", line 5, in report
    print(name, average(total, count))
                ~~~~~~~^^^^^^^^^^^^^^
  File "main.py", line 2, in average
    return total / count
           ~~~~~~^~~~~~~
ZeroDivisionError: division by zero
```

A traceback is a picture of the call stack at the moment it went wrong. Read it from the bottom: the last line says what happened, and the lines above say where. `average` failed, it was called by `report`, and that was called by line 8. The real mistake is often further up. Here, `average` is fine, but it was given a count of 0.

### A realistic one: from global to clean

```python "Give and take instead of global"
def deposit(balance, amount):
    return balance + amount

def withdraw(balance, amount):
    if amount > balance:
        print("Not enough money for", amount)
        return balance
    return balance - amount

balance = 100
balance = deposit(balance, 50)
balance = withdraw(balance, 500)
balance = withdraw(balance, 30)
print("Balance:", balance)
```
```output
Not enough money for 500
Balance: 120
```

The functions don't touch the global `balance`. They get a value and return a new one, and you can see in the main part of the program every time it changes. You could use the same functions for a second account.

> **Try this:** make a second account called `savings`, and move 40 from one to the other.

## Common mistakes

### Using a local name outside

```python wrong "It's gone"
def area(width, height):
    result = width * height

area(3, 4)
print(result)
```
```output
Traceback (most recent call last):
  File "main.py", line 5, in <module>
    print(result)
          ^^^^^^
NameError: name 'result' is not defined
```

`result` disappeared when the function ended. Let the function return the value:

```python fixed "Hand it over"
def area(width, height):
    return width * height

result = area(3, 4)
print(result)
```
```output
12
```

### Changing a global name without saying so

```python wrong "Which count?"
count = 0

def click():
    count += 1

click()
```
```output
Traceback (most recent call last):
  File "main.py", line 6, in <module>
    click()
    ~~~~~^^
  File "main.py", line 4, in click
    count += 1
    ^^^^^
UnboundLocalError: cannot access local variable 'count' where it is not associated with a value
```

There's an assignment to `count` in the function, so Python treats it as local in the **whole** function. But `count += 1` first has to read it, and there's nothing there yet. `global count` would repair it. Better is a function that doesn't need it:

```python fixed "Give it in, get it back"
def click(count):
    return count + 1

count = 0
count = click(count)
count = click(count)
print(count)
```
```output
2
```

### Printing first, assigning later

```python wrong "The assignment further down spoils it"
city = "Lagos"

def show():
    print(city)
    city = "Lima"

show()
```
```output
Traceback (most recent call last):
  File "main.py", line 7, in <module>
    show()
    ~~~~^^
  File "main.py", line 4, in show
    print(city)
          ^^^^
UnboundLocalError: cannot access local variable 'city' where it is not associated with a value
```

It's the same rule. The last line of the function makes `city` local, also on the line above it. Use another name for the new value:

```python fixed "Two names for two things"
city = "Lagos"

def show():
    print(city)
    next_city = "Lima"
    print(next_city)

show()
```
```output
Lagos
Lima
```

### Taking the name of a built-in function

```python wrong "len is a number now"
len = 5
print(len("tea"))
```
```output
Traceback (most recent call last):
  File "main.py", line 2, in <module>
    print(len("tea"))
          ~~~^^^^^^^
TypeError: 'int' object is not callable
```

Global comes before built-in, so Python finds your `len` first. Choose another name:

```python fixed "Leave len alone"
length = 5
print(len("tea"))
```
```output
3
```

## Exercises

::: exercise repair-local "Bring it outside"
This program stops with an error, because `price` exists only in the function. Repair it, so that it prints `Price: 24.0`. Don't use `global`.

```starter
def half_off(old):
    price = old / 2

half_off(48)
print("Price:", price)
```
hint: Let the function return the price.
hint: Give the answer a name: `price = half_off(48)`.
```solution
def half_off(old):
    return old / 2

price = half_off(48)
print("Price:", price)
```

```tests
# It prints the price
assert _output.strip() == "Price: 24.0", f"I got `{_output.strip()}`."
# The function returns its answer
assert half_off(10) == 5, f"half_off(10) returns {half_off(10)}."
# There is no global
assert "global" not in _source, "Try it without `global`."
```
```wrong
price = 0
def half_off(old):
    global price
    price = old / 2
half_off(48)
print("Price:", price)
```
:::

::: exercise no-global "Get rid of global"
`add` changes a global score. Write it again as `add(score, points)`, which returns the new score, and adapt the rest. The program must still print 45.

```starter
score = 0

def add(points):
    global score
    score += points

add(10)
add(35)
print(score)
```
hint: The function gets the old score as its first argument.
hint: Every call becomes `score = add(score, 10)`.
```solution
def add(score, points):
    return score + points

score = 0
score = add(score, 10)
score = add(score, 35)
print(score)
```
The parameter `score` and the global `score` are two different names. That's allowed, because they live in different scopes.

```tests
# It prints 45
assert _output.strip() == "45", f"I got `{_output.strip()}`."
# add(100, 5) returns 105
assert add(100, 5) == 105, f"add(100, 5) returns {add(100, 5)}."
# There is no global
assert "global" not in _source, "There's still a `global` in your code."
```
```wrong
score = 0
def add(score, points):
    score += points
add(score, 10)
add(score, 35)
print(45)
```
:::

::: exercise find-it "Follow the traceback"
The program stops with an error. Follow the traceback to the place where the wrong value comes from, and repair **that** line. Leave the functions as they are. It should print `Ana walks 5.0 km per hour`.

```starter
def speed(distance, hours):
    return distance / hours

def report(name, distance, hours):
    print(name, "walks", speed(distance, hours), "km per hour")

time = input("Hours: ")
report("Ana", 10, time)
```
```input
2
```
hint: The last line of the message says that you can't divide a number by a string.
hint: `input` gives a string. Turn it into a number where it comes in.
```solution
def speed(distance, hours):
    return distance / hours

def report(name, distance, hours):
    print(name, "walks", speed(distance, hours), "km per hour")

time = float(input("Hours: "))
report("Ana", 10, time)
```
You could write `float(hours)` in `speed` too, and the error would be gone. But then every function would have to protect itself. Repair a wrong value where it's born.

```tests
# It prints the speed
assert "Ana walks 5.0 km per hour" in _output, f"I got:\n{_output}"
# It works with 2.5 hours
assert "4.0 km" in _rerun("2.5"), f"With 2.5 hours I got:\n{_rerun('2.5')}"
# The functions are unchanged
assert "return distance / hours\n" in _source and "speed(distance, hours)" in _source, "Leave the two functions as they were."
```
```wrong
def speed(distance, hours):
    return distance / float(hours)

def report(name, distance, hours):
    print(name, "walks", speed(distance, hours), "km per hour")

time = input("Hours: ")
report("Ana", 10, time)
```
:::

## Quiz

```quiz
? What does this print?
| x = 1
| def f():
|     x = 2
| f()
| print(x)
+ `1` :: The function made its own local `x`. The global one didn't change.
- `2` :: For that, the function would need `global x`.
- `None` :: That's what `f()` returns, but the program prints `x`.

? What does this print?
| x = 1
| def f():
|     return x + 1
| print(f(), x)
- `2 2` :: The function only reads `x`.
+ `2 1` :: Reading a global name is allowed, and it doesn't change it.
- An error, because `x` isn't in the function :: Python looks further and finds the global one.

? A function `a` calls `b`, and `b` calls `c`. Which one is on top of the call stack while `c` runs?
- `a` :: It was called first, so it's at the bottom.
- `b` :: It's waiting for `c`.
+ `c` :: The newest call is always on top, and the first to come off.

? Where do you start reading a traceback?
- At the top :: That's where the program started, not where it went wrong.
+ At the bottom :: The last line says what went wrong, and the lines just above it say where.
- At the longest line :: The length has no meaning.
```
