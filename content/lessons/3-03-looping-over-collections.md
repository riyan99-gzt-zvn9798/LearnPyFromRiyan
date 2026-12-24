---
id: 3.3
title: Looping over collections
summary: Go through a list with its positions, through two lists at once, and get totals without writing a loop.
before: for loops and lists (lessons 2.3 and 3.1)
related: 2.3, 2.4, 3.1, 3.5, 3.9, syntax/control-flow
source: GE093 | Python documentation | Python Software Foundation | tutorial, section 5.6, Looping techniques | https://docs.python.org/3/tutorial/datastructures.html#looping-techniques
source: GE013 | Beyond the Basic Stuff with Python | Al Sweigart | chapter 6, Writing Pythonic Code | https://inventwithpython.com/beyond/chapter6.html
source: GE142 | Think Python, 3rd edition | Allen B. Downey | chapter 11, Tuples (the section on zip) | https://allendowney.github.io/ThinkPython/chap11.html
source: GE013 | Beyond the Basic Stuff with Python | Al Sweigart | chapter 8, Common Python Gotchas | https://inventwithpython.com/beyond/chapter8.html
---

## What it is and when to use it

You know how to go through a list with `for item in items:`. Real tasks often need a little more. Which line number is this? What belongs to this name in the other list? What's the highest one?

Python has a small tool for each of these questions. With them, you rarely need to count positions yourself, and that's where many mistakes come from.

## The syntax

### With the position

```syntax
for number, name in enumerate(names, start=1):
    print(number, name)
---
enumerate(names, start=1) :: Gives two things in every round: a number and an item.
number, name :: Two names, one for each.
start=1 :: Where to begin counting. Without it, it's 0.
```

### Two lists side by side

```syntax
for name, score in zip(names, scores):
    print(name, score)
---
zip(names, scores) :: The first of both, then the second of both, and so on, like a zip on a coat. It stops when the shorter list is finished.
name, score :: One name for each list.
```

### No loop needed

```values "Answers about a whole list"
scores = [70, 90, 80]
---
sum(scores) :: 240 :: everything added up
min(scores) :: 70 :: the lowest
max(scores) :: 90 :: the highest
len(scores) :: 3 :: how many
sorted(scores) :: [70, 80, 90] :: in order
list(reversed(scores)) :: [80, 90, 70] :: from back to front
list(enumerate(scores)) :: [(0, 70), (1, 90), (2, 80)] :: what `enumerate` hands out
list(zip("ab", scores)) :: [('a', 70), ('b', 90)] :: what `zip` hands out
max([]) :: ValueError :: an empty list has no highest item
max([], default=0) :: 0 :: unless you say what to answer
```

## See it happen

```visual "What goes wrong when you remove while looping"
a = [1, 2, 2, 3]
for n in a:
    if n == 2:
        a.remove(n)
---
- A list with two 2s. We want to remove both.
- The first round: `n` is the item at position 0.
- 1 isn't 2, so nothing happens.
- The second round: `n` is the item at position 1.
- It's a 2.
- It's removed, and the rest moves up. The other 2 is at position 1 now.
- The third round takes position 2, and that's the 3. The second 2 was skipped.
- 3 isn't 2.
- There's no position 3, so the loop ends. One 2 is still in the list.
```

The loop only remembers a position. When an item disappears, the rest moves up, and one of them is skipped. The fix is under "Common mistakes".

## Examples

### Number the lines

```python "A menu with numbers"
dishes = ["soup", "noodles", "pancakes"]

for number, dish in enumerate(dishes, start=1):
    print(f"{number}. {dish}")
```
```output
1. soup
2. noodles
3. pancakes
```

### Two lists that belong together

```python "Who scored what?"
players = ["Ana", "Bo", "Cleo"]
points = [12, 30, 21]

for player, score in zip(players, points):
    print(f"{player:<6}{'*' * (score // 3)} {score}")
```
```output
Ana   **** 12
Bo    ********** 30
Cleo  ******* 21
```

### The best, and where it was

```python "Keep the winner"
players = ["Ana", "Bo", "Cleo"]
points = [12, 30, 21]

best = max(points)
winner = players[points.index(best)]
print(f"{winner} wins with {best}")
print(f"Together they have {sum(points)} points")
```
```output
Bo wins with 30
Together they have 63 points
```

### A realistic one: compare two versions

```python "What changed in the text?"
old = ["Open 9 to 5", "Closed on Monday", "Free coffee"]
new = ["Open 9 to 6", "Closed on Monday", "Free coffee"]

changes = 0
for line, (before, after) in enumerate(zip(old, new), start=1):
    if before != after:
        changes += 1
        print(f"Line {line}")
        print("  -", before)
        print("  +", after)
print(changes, "line changed" if changes == 1 else "lines changed")
```
```output
Line 1
  - Open 9 to 5
  + Open 9 to 6
1 line changed
```

`zip` makes pairs and `enumerate` numbers the pairs. The parentheses in `line, (before, after)` say that the second thing is itself a pair.

> **Try this:** give `new` a fourth line. The program doesn't see it. Compare the two lengths first, and say so if they're different.

## Common mistakes

### Counting positions for no reason

```python wrong "It works, but it's hard to read"
towns = ["Oslo", "Lima"]
for i in range(len(towns)):
    print(towns[i])
```
```output
Oslo
Lima
```

If you don't use the position, don't ask for it. If you do, use `enumerate`:

```python fixed "Just the items"
towns = ["Oslo", "Lima"]
for town in towns:
    print(town)
```
```output
Oslo
Lima
```

### Changing a list while you go through it

```python wrong "One of the zeros survives"
numbers = [5, 0, 0, 8]
for number in numbers:
    if number == 0:
        numbers.remove(number)
print(numbers)
```
```output
[5, 0, 8]
```

When the first 0 is removed, the second one moves to its place, and the loop has already passed that place. Build a new list instead:

```python fixed "Leave the original alone"
numbers = [5, 0, 0, 8]
kept = []
for number in numbers:
    if number != 0:
        kept.append(number)
print(kept)
```
```output
[5, 8]
```

### Trying to change the items through the loop variable

```python wrong "Nothing happened"
prices = [10, 20]
for price in prices:
    price = price * 2
print(prices)
```
```output
[10, 20]
```

`price = ...` moves the name `price` to another number. The list doesn't notice. Write into the list, or make a new one:

```python fixed "Write it into the list"
prices = [10, 20]
for position, price in enumerate(prices):
    prices[position] = price * 2
print(prices)
```
```output
[20, 40]
```

### Lists of different lengths in `zip`

```python wrong "Cleo has disappeared"
names = ["Ana", "Bo", "Cleo"]
seats = [4, 7]
for name, seat in zip(names, seats):
    print(name, seat)
```
```output
Ana 4
Bo 7
```

`zip` stops quietly at the end of the shorter list. If the lengths should be equal, say so, and Python will tell you when they aren't:

```python fixed "Better an error than a missing person"
names = ["Ana", "Bo", "Cleo"]
seats = [4, 7, 9]
for name, seat in zip(names, seats, strict=True):
    print(name, seat)
```
```output
Ana 4
Bo 7
Cleo 9
```

## Exercises

::: exercise numbered "A numbered to-do list"
Print the tasks like this: `1) wash`, `2) cook`, `3) read`. Use `enumerate`.

```starter
tasks = ["wash", "cook", "read"]

for task in tasks:
    print(task)
```
hint: `enumerate(tasks, start=1)` gives a number and a task.
hint: Print them with `f"{number}) {task}"`.
```solution
tasks = ["wash", "cook", "read"]

for number, task in enumerate(tasks, start=1):
    print(f"{number}) {task}")
```

```tests
# Three numbered lines
assert _output.strip().splitlines() == ["1) wash", "2) cook", "3) read"], f"I got:\n{_output}"
# It works for another list
assert _with('["wash", "cook", "read"]', '["a", "b"]')["_output"].split("\n")[:2] == ["1) a", "2) b"], "With another list, the output should change too."
# You used enumerate
assert "enumerate" in _source, "Use `enumerate` for the numbers."
```
```wrong
tasks = ["wash", "cook", "read"]
for number, task in enumerate(tasks):
    print(f"{number}) {task}")
```
:::

::: exercise receipt "The total of the receipt"
Write `total(prices, amounts)`. Both are lists of the same length: the price of each product, and how many were bought. Return what it all costs together.

```starter
def total(prices, amounts):
    return sum(prices)

print(total([2.5, 1.0, 4.0], [2, 6, 1]))
```
hint: Go through both lists at once with `zip`.
hint: Start with 0 and add `price * amount` in every round.
```solution
def total(prices, amounts):
    result = 0
    for price, amount in zip(prices, amounts):
        result += price * amount
    return result

print(total([2.5, 1.0, 4.0], [2, 6, 1]))
```

```tests
# 5 + 6 + 4 makes 15
assert total([2.5, 1.0, 4.0], [2, 6, 1]) == 15, f"I got {total([2.5, 1.0, 4.0], [2, 6, 1])}."
# Nothing bought costs nothing
assert total([], []) == 0, f"For two empty lists I got {total([], [])}."
# 3 x 10 makes 30
assert total([10], [3]) == 30, f"I got {total([10], [3])}."
```
```wrong
def total(prices, amounts):
    result = 0
    for price, amount in zip(prices, amounts):
        result += price * amount
        return result
```
:::

::: exercise rises "Going up"
Write `rises(numbers)`. It returns how many times a number is higher than the one just before it. For `[1, 4, 3, 5]` that's 2: from 1 to 4, and from 3 to 5.

```starter
def rises(numbers):
    return 0

print(rises([1, 4, 3, 5]))
```
hint: You need pairs of neighbours: each number with the next one.
hint: `zip(numbers, numbers[1:])` gives exactly those pairs.
```solution
def rises(numbers):
    count = 0
    for before, after in zip(numbers, numbers[1:]):
        if after > before:
            count += 1
    return count

print(rises([1, 4, 3, 5]))
```
The second list starts one place later, so every item is next to its neighbour.

```tests
# 1, 4, 3, 5 goes up twice
assert rises([1, 4, 3, 5]) == 2, f"I got {rises([1, 4, 3, 5])}."
# Equal numbers don't count
assert rises([2, 2, 3]) == 1, f"For [2, 2, 3] I got {rises([2, 2, 3])}."
# Short lists are fine
assert rises([5]) == 0 and rises([]) == 0, "With fewer than two numbers, nothing goes up."
```
```wrong
def rises(numbers):
    count = 0
    for before, after in zip(numbers, numbers[1:]):
        if after >= before:
            count += 1
    return count
```
:::

## Quiz

```quiz
? What does this print?
| for i, x in enumerate(["a", "b"]):
|     print(i, x, end=" ")
- `1 a 2 b` :: Without `start=1`, it counts from 0.
+ `0 a 1 b` :: First the position, then the item.
- `a 0 b 1` :: The number comes first.

? What does this print?
| print(len(list(zip([1, 2, 3], "ab"))))
- `3` :: The third number has no partner.
+ `2` :: `zip` stops when the shorter one is finished.
- `5` :: It makes pairs. It doesn't put them in a row.

? You want to remove all empty strings from a list. What's safe?
- Go through the list and `remove` each empty one :: Items move up while you loop, so some are skipped.
+ Make a new list with the strings you want to keep :: The list you go through doesn't change.
- Go through the list and set the item to `None` :: Then the places are still there.

? What does this print?
| a = [1, 2, 3]
| for n in a:
|     n = 0
| print(a)
+ `[1, 2, 3]` :: `n = 0` only moves the name `n`.
- `[0, 0, 0]` :: For that you'd need `a[position] = 0`.
- `[0]` :: Nothing is ever put into the list.
```
