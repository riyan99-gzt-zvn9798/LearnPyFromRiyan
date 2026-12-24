---
id: 2.8
title: Return values
summary: Let a function give you an answer that the rest of your program can use.
before: writing functions (lesson 2.7)
related: 2.7, 2.9, 2.11, syntax/functions
source: GE142 | Think Python, 3rd edition | Allen B. Downey | chapter 6, Return Values | https://allendowney.github.io/ThinkPython/chap06.html
source: GE011 | Automate the Boring Stuff with Python, 3rd edition | Al Sweigart | chapter 4, Functions | https://automatetheboringstuff.com/3e/chapter4.html
source: GE093 | Python documentation | Python Software Foundation | tutorial, section 4.8, Defining functions | https://docs.python.org/3/tutorial/controlflow.html#defining-functions
---

## What it is and when to use it

`len("tea")` doesn't print anything. It gives you a number, and you decide what to do with it: print it, compare it, or calculate with it. That number is the **return value**.

Your own functions can do the same with the word `return`. Most functions should. A function that prints its answer can only show it. A function that returns its answer can be used in a sum, in an `if`, or in another function.

Compare it with asking a friend to measure a room. If they shout the number out of the window, everyone hears it, but it's gone. If they hand you a note, you can use it later.

## The syntax

```syntax
def area(width, height):
    result = width * height
    return result

size = area(3, 4)
---
return result :: Ends the function, and hands this value back.
area(3, 4) :: The call. Python replaces it with what comes back, here 12.
size = :: Gives the answer a name, so that you can use it later.
```

Three things to know:

- After `return` you can write a whole calculation: `return width * height`.
- **`return` ends the function at once.** Lines after it don't run.
- A function without `return` gives back `None`, Python's word for "nothing".

## Examples

### Use the answer in a sum

```python "Two rooms and a garden"
def area(width, height):
    return width * height

house = area(5, 4) + area(3, 3)
garden = area(10, 12.5)

print("House:", house)
print("The garden is", garden / house, "times as big.")
```
```output
House: 29
The garden is 4.310344827586207 times as big.
```

Each call becomes a number, so you can write it anywhere that a number could be.

### Return early

```python "The first reason wins"
def ticket_price(age):
    if age < 6:
        return 0
    if age < 18:
        return 6
    return 11

print(ticket_price(4), ticket_price(12), ticket_price(40))
```
```output
0 6 11
```

As soon as Python meets a `return`, it leaves the function. So the second question is only asked about people of 6 and older, and you don't need `elif` or `else`.

### Yes or no

```python "A function that answers a question"
def is_palindrome(word):
    word = word.lower()
    return word == word[::-1]

for word in "Level banana Kayak".split():
    if is_palindrome(word):
        print(word, "reads the same backwards")
```
```output
Level reads the same backwards
Kayak reads the same backwards
```

`word == word[::-1]` is already `True` or `False`, so you can return it as it is. Names that begin with `is_` or `has_` tell the reader to expect a yes or a no.

### Search, and stop when you've found it

```python "Where's the first capital?"
def first_capital(text):
    for position in range(len(text)):
        if text[position].isupper():
            return position
    return None

print(first_capital("my name is Ana"))
print(first_capital("no capitals here"))
```
```output
11
None
```

`return` ends the loop as well as the function. The last line only runs if the loop didn't find anything. Look closely at where it stands: in line with `for`, not with `if`.

### A realistic one: functions that build on each other

```python "What does the trip cost?"
def fuel_needed(distance, per_100_km):
    return distance / 100 * per_100_km

def trip_cost(distance, per_100_km, price, people):
    litres = fuel_needed(distance, per_100_km)
    return litres * price / people

alone = trip_cost(640, 6.5, 1.8, 1)
together = trip_cost(640, 6.5, 1.8, 4)

print(f"Alone: {alone:.2f}")
print(f"With four: {together:.2f} each")
print(f"You save {alone - together:.2f}.")
```
```output
Alone: 74.88
With four: 18.72 each
You save 56.16.
```

None of the functions prints anything. They calculate, and the last three lines decide how to show it. That way you could use the same functions for a web page.

> **Try this:** write a third function `cheaper(a, b)` that returns the lower of two prices, without using `min`.

## Common mistakes

### Printing instead of returning

```python wrong "You can't add something that was only printed"
def add_tax(price):
    print(price * 1.2)

total = add_tax(10) + add_tax(20)
```
```output
12.0
24.0
Traceback (most recent call last):
  File "main.py", line 4, in <module>
    total = add_tax(10) + add_tax(20)
            ~~~~~~~~~~~~^~~~~~~~~~~~~
TypeError: unsupported operand type(s) for +: 'NoneType' and 'NoneType'
```

You see the numbers, but the function doesn't hand them over. It returns `None`, and you can't add those.

```python fixed "Return it"
def add_tax(price):
    return price * 1.2

total = add_tax(10) + add_tax(20)
print(total)
```
```output
36.0
```

### Not using what comes back

```python wrong "Still 10"
def add_tax(price):
    return price * 1.2

price = 10
add_tax(price)
print(price)
```
```output
10
```

The function worked out 12, but nobody caught it. A function doesn't change your variable. It gives you a new value, and you have to give that a name:

```python fixed "Catch the answer"
def add_tax(price):
    return price * 1.2

price = 10
price = add_tax(price)
print(price)
```
```output
12.0
```

### return in the wrong place

```python wrong "It only looks at the first letter"
def has_digit(text):
    for letter in text:
        if letter.isdecimal():
            return True
        else:
            return False

print(has_digit("Room 12"))
```
```output
False
```

Both ways out are in the loop, so the function always ends in the first round. `R` isn't a digit, so it says no. You can only say no when you've seen **all** the letters:

```python fixed "Say no after the loop"
def has_digit(text):
    for letter in text:
        if letter.isdecimal():
            return True
    return False

print(has_digit("Room 12"))
```
```output
True
```

### A way through without return

```python wrong "What about zero?"
def sign(number):
    if number > 0:
        return "plus"
    if number < 0:
        return "minus"

print(sign(0))
```
```output
None
```

For 0, neither condition is true. Python gets to the end without a `return`, and that means `None`. Make sure there's an answer for every case:

```python fixed "Every case has an answer"
def sign(number):
    if number > 0:
        return "plus"
    if number < 0:
        return "minus"
    return "zero"

print(sign(0))
```
```output
zero
```

## Exercises

::: exercise celsius "From Fahrenheit to Celsius"
Write a function `to_celsius(f)` that **returns** the temperature in Celsius. Take off 32, multiply by 5 and divide by 9.

```starter
def to_celsius(f):
    print(f)

print(to_celsius(212))
```
hint: Replace the `print` in the function by a `return`.
hint: The subtraction has to come first, so it needs brackets.
```solution
def to_celsius(f):
    return (f - 32) * 5 / 9

print(to_celsius(212))
```

```tests
# 212 F is 100 C
assert to_celsius(212) is not None, "Your function returns nothing. Did you use `return`?"
assert abs(to_celsius(212) - 100) < 0.001, f"I got {to_celsius(212)}."
# 32 F is 0 C, and -40 is the same in both
assert abs(to_celsius(32)) < 0.001 and abs(to_celsius(-40) + 40) < 0.001, f"I got {to_celsius(32)} and {to_celsius(-40)}."
```
```wrong
def to_celsius(f):
    return f - 32 * 5 / 9
```
:::

::: exercise largest "The largest of three"
Write a function `largest(a, b, c)` that returns the largest of three numbers. Don't use `max`.

```starter
def largest(a, b, c):
    return a

print(largest(4, 9, 7))
```
hint: `a` is the largest if it's at least as big as `b` **and** at least as big as `c`.
hint: Use `>=`, so that it also works when two numbers are the same.
```solution
def largest(a, b, c):
    if a >= b and a >= c:
        return a
    if b >= c:
        return b
    return c

print(largest(4, 9, 7))
```
At the second question you already know that `a` isn't the largest, so only `b` and `c` are left.

```tests
# The largest can be in any place
assert (largest(4, 9, 7), largest(9, 4, 7), largest(4, 7, 9)) == (9, 9, 9), f"I got {largest(4, 9, 7)}, {largest(9, 4, 7)} and {largest(4, 7, 9)}."
# Two can be the same
assert (largest(5, 5, 1), largest(1, 5, 5), largest(5, 1, 5), largest(3, 3, 3)) == (5, 5, 5, 3), "It goes wrong when some of the numbers are equal."
# It works below zero
assert largest(-3, -1, -2) == -1, f"For -3, -1, -2 I got {largest(-3, -1, -2)}."
# It doesn't use max
assert "max(" not in _source, "Try it without `max`."
```
```wrong
def largest(a, b, c):
    if a > b and a > c:
        return a
    if b > a and b > c:
        return b
    if c > a and c > b:
        return c
```
:::

::: exercise initials "Initials"
Write a function `initials(name)` that returns the first letter of every word as a capital, with a dot after each: `initials("ana maria silva")` returns `"A.M.S."`.

```starter
def initials(name):
    return name

print(initials("ana maria silva"))
```
hint: Go through the words with `for word in name.split():`.
hint: Start with an empty string and add to it: `word[0].upper() + "."`.
hint: The `return` comes after the loop.
```solution
def initials(name):
    result = ""
    for word in name.split():
        result += word[0].upper() + "."
    return result

print(initials("ana maria silva"))
```

```tests
# ana maria silva gives A.M.S.
assert initials("ana maria silva") == "A.M.S.", f"I got `{initials('ana maria silva')}`."
# It works for one word and for four
assert (initials("Cher"), initials("a b c d")) == ("C.", "A.B.C.D."), f"I got `{initials('Cher')}` and `{initials('a b c d')}`."
```
```wrong
def initials(name):
    result = ""
    for word in name.split():
        result += word[0].upper() + "."
        return result
```
:::

::: exercise prime "Prime or not?"
Write a function `is_prime(n)` that returns `True` if `n` is a prime number, and `False` if it isn't. A prime number is larger than 1, and you can only divide it by 1 and by itself.

```starter
def is_prime(n):
    return True

for n in range(1, 20):
    if is_prime(n):
        print(n, end=" ")
```
hint: First deal with numbers below 2: they're never prime.
hint: Then try every divisor from 2 up to `n`. If one fits, return `False` at once.
hint: Only when the loop is over do you know that nothing fitted.
```solution
def is_prime(n):
    if n < 2:
        return False
    for divisor in range(2, n):
        if n % divisor == 0:
            return False
    return True

for n in range(1, 20):
    if is_prime(n):
        print(n, end=" ")
```
Compare this with the search in [[2.4|lesson 2.4]]. With `return`, you need neither `break` nor `else`.

```tests
# The primes below 20 are right
_p = [_n for _n in range(2, 20) if is_prime(_n)]
assert _p == [2, 3, 5, 7, 11, 13, 17, 19], f"Your primes from 2 to 19 are {_p}."
# 0, 1 and -5 aren't prime
assert (is_prime(0), is_prime(1), is_prime(-5)) == (False, False, False), "Numbers below 2 aren't prime."
# 91 isn't prime, and 97 is
assert is_prime(91) is False and is_prime(97) is True, "91 is 7 x 13, and 97 is prime."
```
```wrong
def is_prime(n):
    if n < 2:
        return False
    for divisor in range(2, n):
        if n % divisor == 0:
            return False
        return True
    return True
```
:::

## Quiz

```quiz
? What does this print?
| def double(n):
|     return n * 2
|     print("done")
| print(double(4))
- `done` and then `8` :: `return` ends the function, so the line after it never runs.
+ `8` :: The function hands back 8 and stops.
- `8` and then `done` :: Nothing in a function runs after its `return`.

? What does this print?
| def show(n):
|     print(n)
| x = show(5)
| print(x)
- `5` and then `5` :: `show` prints 5, but it doesn't return it.
+ `5` and then `None` :: The call prints 5. There's no `return`, so `x` is `None`.
- `5` :: The last line prints something too.

? What does this print?
| def f(a):
|     if a > 10:
|         return "big"
|     return "small"
| print(f(50))
+ `big` :: The first `return` ends the function, so the second one isn't reached.
- `big` and then `small` :: A function returns once and is then finished.
- `small` :: That's the answer for 10 or less.

? When is it better for a function to print than to return?
+ When showing something is its whole job, such as `print_receipt` :: Keep the calculating in other functions, which return their answer.
- Always, because then you can see the answer :: Then you can only see it and never use it.
- When the answer is a number :: Numbers are exactly what you want to go on with.
```
