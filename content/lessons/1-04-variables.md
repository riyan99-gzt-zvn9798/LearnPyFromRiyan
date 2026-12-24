---
id: 1.4
title: Variables
summary: Give a value a name, so you can use it again and change it in one place.
before: how to print and how to read an error message
related: 1.2, 1.5, 3.6, how-to/swap-two-variables
source: GE142 | Think Python, 3rd edition | Allen B. Downey | chapter 2, Variables and statements | https://allendowney.github.io/ThinkPython/chap02.html
source: GE054 | Introduction to Python Programming | OpenStax | section 1.3, Variables | https://openstax.org/books/introduction-python-programming/pages/1-3-variables
source: GE130 | The Coder's Apprentice | Pieter Spronck | chapter 4, Variables | http://www.spronck.net/pythonbook/
source: GE011 | Automate the Boring Stuff with Python, 3rd edition | Al Sweigart | chapter 1, Python Basics | https://automatetheboringstuff.com/3e/chapter1.html
source: GE093 | Python documentation | Python Software Foundation | An informal introduction to Python | https://docs.python.org/3/tutorial/introduction.html
---

## What it is and when to use it

A **variable** is a name for a value. Once a value has a name, you can use the name anywhere you'd use the value.

Use one when you:

- need the same value in more than one place, and want to change it only once
- want the code to say what a number means: `price * people` tells you more than `15 * 4`
- need to remember a result and use it later
- keep track of something that changes, such as a score

You make a variable with `=`. In Python this doesn't mean "is equal to", as it does in maths. It's an instruction: **work out what's on the right, then give it the name on the left**. This is called **assignment**.

## See it happen

Each line in the drawing leads from a name to its value.

```visual "A name leads to a value"
price = 5
total = price
price = 8
---
- Python makes the number 5, and the name `price` leads to it.
- Python looks up `price`, finds 5, and gives it a second name, `total`.
- `price` moves to a new value, 8. Nothing else changes, so `total` still leads to 5.
```

The last step surprises many people. `total = price` doesn't tie the two names together. It looks up the value **at that moment** and gives it a name. What happens to `price` afterwards makes no difference to `total`.

## The syntax

### Make a variable, or change it

```syntax
price = 12.5
---
price :: The name. You choose it.
= :: Gives the value on the right to the name on the left. A space on each side makes it easier to read.
12.5 :: The value. It can be a number, some text, or a calculation such as `10 + 2.5`.
```

If the name is new, Python creates it. If it already exists, it moves to the new value.

### Several at once

```syntax
adults, children = 2, 3
---
adults, children :: The names, with commas between them.
2, 3 :: The values, in the same order. There must be as many values as names.
```

### Names you can use

A name can have letters, digits and underscores (`_`). It can't start with a digit, and it can't have spaces.

| Name | Allowed? | Why |
|---|---|---|
| `seats_left` | yes | Underscores between words are the usual style. |
| `row2` | yes | A digit is fine, as long as it isn't first. |
| `2nd_row` | no | It starts with a digit. |
| `seats left` | no | It has a space. |
| `seats-left` | no | Python reads `-` as minus. |
| `class` | no | Python uses this word itself. |

`Price` and `price` are two different names, because capitals count. Stick to small letters. Names in capitals, such as `MAX_SEATS`, are a sign to other people that the value isn't meant to change.

Choose names that say what the value is. `days_late` is better than `d`, and much better than `number2`.

## Examples

### Use a value in more than one place

```python "Change the price once, and every line follows"
price = 15

print("One ticket:", price)
print("Two tickets:", price * 2)
print("A group of ten:", price * 10)
```
```output
One ticket: 15
Two tickets: 30
A group of ten: 150
```

Change 15 to 18 and run it again. There's only one place to edit, so you can't forget one.

### Change a value as you go

```python "Keep the score"
score = 0
print("Start:", score)

score = score + 10
print("After the first round:", score)

score = score + 25
print("After the second round:", score)
```
```output
Start: 0
After the first round: 10
After the second round: 35
```

`score = score + 10` would be nonsense in maths. As an instruction it's simple: take the score, add 10, and call the result `score` from now on.

### Two names in one line

```python "Name two values, then swap them"
home, away = "Lions", "Bears"
print("First match:", home, "against", away)

home, away = away, home
print("Return match:", home, "against", away)
```
```output
First match: Lions against Bears
Return match: Bears against Lions
```

Python works out everything on the right before it moves any names, so nothing gets lost in the swap.

### A realistic one: paint for a room

```python "How much paint do you need?"
# The size of the room, in metres
length = 5
width = 4
height = 2.5

# One litre covers 10 square metres
COVERS = 10
coats = 2

wall_area = 2 * (length + width) * height
litres = wall_area * coats / COVERS

print("Wall area:", wall_area, "square metres")
print("Paint:", litres, "litres for", coats, "coats")
```
```output
Wall area: 45.0 square metres
Paint: 9.0 litres for 2 coats
```

The names do two jobs. They let you try another room by changing a few numbers at the top, and they make each calculation easy to read. Compare the last one with `45.0 * 2 / 10`.

> **Try this:** your room is 6 metres long and you only need one coat. How much paint is that?

## Common mistakes

### Expecting a result to update itself

```python wrong "The total is for one ticket, not three"
tickets = 1
total = tickets * 15

tickets = 3
print(tickets, "tickets cost", total)
```
```output
3 tickets cost 15
```

Python works out `total` once, when it gets to that line. Changing `tickets` later doesn't bring it back. Do the calculation after the change:

```python fixed "Work it out when the values are final"
tickets = 3
total = tickets * 15
print(tickets, "tickets cost", total)
```
```output
3 tickets cost 45
```

### Spelling a name in two ways

```python wrong "The cause is on line 1"
adress = "18 Harbour Lane"
print("Deliver to:")
print(address)
```
```output
Deliver to:
Traceback (most recent call last):
  File "main.py", line 3, in <module>
    print(address)
          ^^^^^^^
NameError: name 'address' is not defined. Did you mean: 'adress'?
```

Python stops on line 3, but there's nothing wrong with that line. The name was misspelt on line 1. With a `NameError`, compare every place where the name appears.

```python fixed "The same spelling everywhere"
address = "18 Harbour Lane"
print("Deliver to:")
print(address)
```
```output
Deliver to:
18 Harbour Lane
```

### Putting the name in quotes

```python wrong "Text is not a name"
price = 15
print("price")
```
```output
price
```

Between quotes it's just five letters. Without quotes, Python looks up the value.

```python fixed "Print the value"
price = 15
print(price)
```
```output
15
```

### Writing it the wrong way round

```python wrong "The name goes on the left"
15 = price
```
```output
  File "main.py", line 1
    15 = price
    ^^
SyntaxError: cannot assign to literal here. Maybe you meant '==' instead of '='?
```

"Literal" is Python's word for a value written out in the code, such as 15. A value can't be given a new meaning, only a name can.

```python fixed "Name on the left, value on the right"
price = 15
print(price)
```
```output
15
```

### Using the name of a function

```python wrong "print isn't a function any more"
print = "ready"
print("Printing the tickets")
```
```output
Traceback (most recent call last):
  File "main.py", line 2, in <module>
    print("Printing the tickets")
    ~~~~~^^^^^^^^^^^^^^^^^^^^^^^^
TypeError: 'str' object is not callable
```

Python lets you do this. `print` now leads to a piece of text, so you can't use it to print until the program ends. If an ordinary instruction suddenly stops working, look for a variable with the same name.

```python fixed "Choose another name"
printer = "ready"
print("Printing the tickets")
```
```output
Printing the tickets
```

## Exercises

::: exercise one-place "Change it in one place"
The price, 18, is written twice. Make a variable called `price` and use it in both lines, so that a new price only has to be changed once.

```starter
print("Three shirts:", 3 * 18)
print("With delivery:", 3 * 18 + 5)
```
hint: Add a line at the top that gives 18 the name `price`.
hint: Then write `price` in place of 18 in both sums, without quotes.
```solution
price = 18
print("Three shirts:", 3 * price)
print("With delivery:", 3 * price + 5)
```
You could go one step further with `shirts = 3 * price`, and use `shirts` in both lines.

```tests
# The output is the same as before
assert _output.strip().splitlines() == ["Three shirts: 54", "With delivery: 59"], f"It printed `{' / '.join(_output.strip().splitlines())}`."
# `price` is 18
assert price == 18, f"`price` is {price}."
# A new price changes both lines
assert _with("price = 18", "price = 20")["_output"].strip().splitlines() == ["Three shirts: 60", "With delivery: 65"], "I changed `price` to 20, but not every line followed."
```
```wrong
price = 18
print("Three shirts:", 3 * price)
print("With delivery:", 3 * 18 + 5)
```
:::

::: exercise bad-names "Repair the names"
Python can't read this program, because two of the names aren't allowed. Give the first prize the name `first_prize` and the second prize the name `second_prize`. The program should print `Total: 150`.

```starter
first prize = 100
2nd_prize = 50
print("Total:", first prize + 2nd_prize)
```
hint: A name can't have a space in it. Programmers use an underscore.
hint: A name can't start with a digit either. Change it everywhere it appears.
```solution
first_prize = 100
second_prize = 50
print("Total:", first_prize + second_prize)
```
Each name has to change in two places: where it's made and where it's used.

```tests
# `first_prize` is 100
assert first_prize == 100, f"`first_prize` is {first_prize}."
# `second_prize` is 50
assert second_prize == 50, f"`second_prize` is {second_prize}."
# It prints `Total: 150`
assert _output.strip() == "Total: 150", f"It printed `{_output.strip()}`."
```
:::

::: exercise balance "Keep track of your money"
You start with 50. You pay 12 for lunch, and then a friend gives you back 30. Change `balance` twice, in two separate lines, so that it's right at the end. Let Python do the sums.

```starter
balance = 50
# You pay 12

# You get 30

print("Balance:", balance)
```
hint: Look at how the score changes in the second example.
hint: The first missing line is `balance = balance - 12`.
```solution
balance = 50
# You pay 12
balance = balance - 12
# You get 30
balance = balance + 30
print("Balance:", balance)
```
The name `balance` leads to 50, then to 38, then to 68.

```tests
# `balance` ends at 68
assert balance == 68, f"`balance` is {balance}."
# It's printed at the end
assert _output.strip().endswith("Balance: 68"), f"It printed `{_output.strip()}`."
# It also works with another amount at the start
_other = _with("balance = 50", "balance = 100")["balance"]
assert _other == 118, f"Starting with 100, it ends at {_other} and not at 118."
```
```wrong
balance = 50
balance = 38
balance = 68
print("Balance:", balance)
```
:::

::: exercise swap "Swap the shifts"
Ana works mornings and Ben works evenings. This week they swap. The program tries to do that, but now both names say Ben. Fix it.

```starter
morning = "Ana"
evening = "Ben"

morning = evening
evening = morning

print("Morning:", morning)
print("Evening:", evening)
```
hint: After `morning = evening`, does any name still lead to `"Ana"`?
hint: Python can move two names in one line. See the third example.
```solution
morning = "Ana"
evening = "Ben"

morning, evening = evening, morning

print("Morning:", morning)
print("Evening:", evening)
```
In one line, Python looks up both values before it moves a name. The other way is to keep a value safe under a third name: `spare = morning`, then `morning = evening`, then `evening = spare`.

```tests
# Ben has the morning
assert morning == "Ben", f"`morning` is `{morning}`."
# Ana has the evening
assert evening == "Ana", f"`evening` is `{evening}`."
# It's a real swap, so it works with other names
_other = _with('"Ana"', '"Cy"')
assert (_other["morning"], _other["evening"]) == ("Ben", "Cy"), "I changed Ana to Cy at the top, and Cy didn't get the evening."
```
```wrong
morning = "Ana"
evening = "Ben"

morning = "Ben"
evening = "Ana"
```
:::

## Quiz

```quiz
? What does this print?
| a = 3
| b = a
| a = 10
| print(b)
+ `3` :: `b = a` gave the value 3 a second name. Moving `a` later doesn't affect `b`.
- `10` :: The two names aren't tied together. `b` still leads to 3.
- `a` :: `b` leads to the value, not to the letter.

? What does this print?
| count = 5
| count = count + 1
| print(count)
- `5` :: The second line gives `count` a new value.
+ `6` :: Python works out `5 + 1` and moves the name `count` to the answer.
- `count + 1` :: Without quotes, Python works out the sum.

? What does this print?
| city = "Oslo"
| print("city")
- `Oslo` :: That would be `print(city)`, without quotes.
+ `city` :: Between quotes it's text, so Python doesn't look anything up.
- `"city"` :: The quotes mark the text. They aren't printed.

? Which of these names can you use?
- `3rd_floor` :: A name can't start with a digit.
- `floor-3` :: Python reads the `-` as minus.
+ `floor_3` :: Letters, digits and underscores are fine, as long as a digit isn't first.

? What does this print?
| x, y = 1, 2
| x, y = y, x
| print(x, y)
- `1 2` :: The second line swaps them.
+ `2 1` :: Python looks up both values on the right first, and then moves the names.
- `2 2` :: That's what you'd get from two separate lines, `x = y` and then `y = x`.
```
