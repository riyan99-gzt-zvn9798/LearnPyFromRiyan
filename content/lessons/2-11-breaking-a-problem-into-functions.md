---
id: 2.11
title: Breaking a problem into functions
summary: Go from a big, vague task to a few small functions that you can build and test one by one.
before: functions, return values and scope (lessons 2.7 to 2.10)
related: 2.7, 2.8, 7.9, 7.12
source: GE142 | Think Python, 3rd edition | Allen B. Downey | chapter 6, Return Values (the section on incremental development) | https://allendowney.github.io/ThinkPython/chap06.html
source: GE142 | Think Python, 3rd edition | Allen B. Downey | chapter 4, Functions and Interfaces | https://allendowney.github.io/ThinkPython/chap04.html
source: GE023 | Composing Programs, 3rd edition | John DeNero | section 1.4, Designing Functions | https://composingprograms.com/3ed/designing-functions
---

## What it is and when to use it

You know the parts of the language by now. The next question is a different one: where do you start, when the task is bigger than ten lines?

The answer is to cut the task into pieces until each piece is easy. Every piece becomes a function. You build one, test it, and only then go on to the next.

This way of working has a name, **decomposition**, and it's a large part of what programmers do all day. Use it as soon as you can't see the whole solution at once.

## The syntax

### A function with a manual

```syntax
def split_bill(total, people):
    """Return what each person pays, rounded to cents."""
    return round(total / people, 2)
---
"""Return what each person pays, rounded to cents.""" :: The **docstring**: a string on the first line of the body. It says what the function does, not how. `help(split_bill)` shows it.
```

### A function you can test

```syntax
print(split_bill(60, 4) == 15)
---
split_bill(60, 4) :: A call with values that you can work out in your head.
== 15 :: The answer you expect. If the line prints `False`, something is wrong.
```

### The plan

1. **Say what goes in and what comes out.** Write down one example, with numbers.
2. **List the steps** in plain words.
3. **Turn every step into a function.** If a step is still too big, cut it up again.
4. **Build one function at a time**, starting with one that doesn't need the others. Test it before you go on.
5. **Put them together** in a short main part.

### What makes a good function

- It does **one thing**. If you need the word "and" to describe it, it may be two functions.
- Its name says what that thing is.
- It gets what it needs through its **parameters** and gives its answer with **return**.
- It **calculates or shows**, but not both.

## Examples

We'll build one program from start to end. The task: *show a year's calendar page for any month, with the days in the right columns.* That sounds hard. Let's cut it up.

What goes in: a month, a year, and the weekday of the first day. What comes out: a printed page. The steps: find out how many days there are, make the text for one day, and print the days in rows of seven.

### Step 1: a piece that needs nothing else

```python "How many days?"
def is_leap(year):
    """Tell if a year has a 29th of February."""
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)

def days_in_month(month, year):
    """Return the number of days, for a month from 1 to 12."""
    if month == 2:
        return 29 if is_leap(year) else 28
    if month in (4, 6, 9, 11):
        return 30
    return 31

print(days_in_month(1, 2026) == 31)
print(days_in_month(4, 2026) == 30)
print(days_in_month(2, 2026) == 28)
print(days_in_month(2, 2028) == 29)
```
```output
True
True
True
True
```

Four calls, and four answers that you know from any calendar. All of them print `True`, so this piece is done. You don't have to think about it any more. (`month in (4, 6, 9, 11)` asks if the month is one of those four.)

### Step 2: the text for one day

```python "Every day takes four places"
def day_cell(day):
    """Return the text for one day, always 4 characters wide."""
    return f"{day:4}"

print(len(day_cell(7)) == 4)
print(len(day_cell(31)) == 4)
```
```output
True
True
```

One line is enough for a function if it gives a decision a name. If you'd like wider columns one day, this is the only place to change.

### Step 3: put it together

```python "The whole page"
def is_leap(year):
    """Tell if a year has a 29th of February."""
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)

def days_in_month(month, year):
    """Return the number of days, for a month from 1 to 12."""
    if month == 2:
        return 29 if is_leap(year) else 28
    if month in (4, 6, 9, 11):
        return 30
    return 31

def day_cell(day):
    """Return the text for one day, always 4 characters wide."""
    return f"{day:4}"

def month_page(month, year, first_weekday):
    """Return a calendar page. first_weekday is 0 for Monday, 6 for Sunday."""
    page = "  Mo  Tu  We  Th  Fr  Sa  Su\n"
    page += "    " * first_weekday
    for day in range(1, days_in_month(month, year) + 1):
        page += day_cell(day)
        if (first_weekday + day) % 7 == 0:
            page += "\n"
    return page

print(month_page(2, 2026, 6))
```
```output
  Mo  Tu  We  Th  Fr  Sa  Su
                           1
   2   3   4   5   6   7   8
   9  10  11  12  13  14  15
  16  17  18  19  20  21  22
  23  24  25  26  27  28
```

`month_page` reads almost like the list of steps. The details are in the other functions. It **returns** the page and doesn't print it, so you could just as well save it to a file.

### Grow a function a little at a time

You can work the same way inside one function. Start with something that runs, and add one line at a time.

```python "Print what's in between"
def travel_time(distance, speed, stops):
    """Return the travel time as text, with 15 minutes for each stop."""
    minutes = distance / speed * 60
    print("driving:", minutes)
    minutes += stops * 15
    print("with stops:", minutes)
    return f"{int(minutes // 60)} h {int(minutes % 60):02} min"

print(travel_time(150, 100, 1))
```
```output
driving: 90.0
with stops: 105.0
1 h 45 min
```

The two `print` lines in the middle are like the scaffolding around a new building. They show you that each step is right, and when the function is ready you take them away.

> **Try this:** remove the two extra lines, and add a test: 100 km at 100 km per hour without stops should be `1 h 00 min`.

## Common mistakes

### Writing everything first and testing at the end

If fifty new lines don't work, the mistake can be in any of them. If the last three lines are new, you know where to look. Run your program after every small change, also when you're sure that it's right.

### One function that does it all

```python wrong "You can't use half of this"
def bill():
    total = float(input("Total: "))
    people = int(input("People: "))
    share = total / people
    print(f"Each pays {share:.2f}")

bill()
```
```output
Total: 50
People: 4
Each pays 12.50
```
```input
50
4
```

It works, but you can't test it without typing, and you can't use the calculation in another program. Keep asking, calculating and showing apart:

```python fixed "The calculation stands on its own"
def share(total, people):
    """Return what each person pays."""
    return round(total / people, 2)

print(share(50, 4) == 12.5)

total = float(input("Total: "))
people = int(input("People: "))
print(f"Each pays {share(total, people):.2f}")
```
```output
True
Total: 50
People: 4
Each pays 12.50
```
```input
50
4
```

### A function that uses names from outside

```python wrong "It only works by luck"
def share():
    return total / people

total = 50
people = 4
print(share())
```
```output
12.5
```

You can't see in the call what `share` needs, and it breaks as soon as someone chooses other names. Everything a function needs should come in through its parameters:

```python fixed "You can see what goes in"
def share(total, people):
    return total / people

print(share(50, 4))
```
```output
12.5
```

### A docstring that tells you nothing

`"""This is a function that calculates."""` could be under any function. Say what comes back, and what's special about the arguments: `"""Return the price with tax. rate is a percentage, such as 21."""`

## Exercises

These four exercises build one program: a check for a word game.

::: exercise count-vowels "Piece 1: count the vowels"
Write `vowels(word)`. It returns how many of the letters are a, e, i, o or u, in capitals or small letters. Give it a docstring.

```starter
def vowels(word):
    return 0

print(vowels("Audio") == 4)
print(vowels("sky") == 0)
```
hint: Go through `word.lower()` and count the letters that are `in "aeiou"`.
hint: The docstring is the first line of the body, between three quotes on each side.
```solution
def vowels(word):
    """Return the number of vowels (a, e, i, o, u) in a word."""
    count = 0
    for letter in word.lower():
        if letter in "aeiou":
            count += 1
    return count

print(vowels("Audio") == 4)
print(vowels("sky") == 0)
```

```tests
# Audio has 4 and sky has 0
assert (vowels("Audio"), vowels("sky")) == (4, 0), f"I got {vowels('Audio')} and {vowels('sky')}."
# It works for capitals and an empty word
assert (vowels("QUEUE"), vowels("")) == (4, 0), f"I got {vowels('QUEUE')} and {vowels('')}."
# There is a docstring
assert vowels.__doc__ and len(vowels.__doc__.split()) >= 3, "Say in a docstring what the function returns."
```
```wrong
def vowels(word):
    count = 0
    for letter in word:
        if letter in "aeiou":
            count += 1
    return count
```
:::

::: exercise points "Piece 2: points for a word"
In the game, a word is worth 1 point for each letter, 1 extra for each vowel, and 5 extra if it has more than 7 letters. Write `points(word)`, and use `vowels` in it.

```starter
def vowels(word):
    """Return the number of vowels (a, e, i, o, u) in a word."""
    count = 0
    for letter in word.lower():
        if letter in "aeiou":
            count += 1
    return count

def points(word):
    """Return what a word is worth in the game."""
    return 0

print(points("tea"))
```
hint: Start with `total = len(word) + vowels(word)`.
hint: Then add 5 if the word is long, and return the total.
```solution
def vowels(word):
    """Return the number of vowels (a, e, i, o, u) in a word."""
    count = 0
    for letter in word.lower():
        if letter in "aeiou":
            count += 1
    return count

def points(word):
    """Return what a word is worth in the game."""
    total = len(word) + vowels(word)
    if len(word) > 7:
        total += 5
    return total

print(points("tea"))
```

```tests
# tea is worth 5
assert points("tea") == 5, f"I got {points('tea')}: 3 letters and 2 vowels make 5."
# A long word gets 5 extra
assert points("mountain") == 17, f"For `mountain` I got {points('mountain')}: 8 letters, 4 vowels and 5 extra."
# Exactly 7 letters isn't long
assert points("kitchen") == 9, f"For `kitchen` I got {points('kitchen')}."
# It uses the function vowels
assert _source.count("vowels(") >= 2, "Call `vowels` instead of counting again."
```
```wrong
def vowels(word):
    count = 0
    for letter in word.lower():
        if letter in "aeiou":
            count += 1
    return count
def points(word):
    total = len(word) + vowels(word)
    if len(word) >= 7:
        total += 5
    return total
```
:::

::: exercise winner "Piece 3: who wins?"
Write `best_word(text)`. It returns the word in `text` that's worth the most points. If two are worth the same, the first one wins. Use `points`.

```starter
def points(word):
    """Return what a word is worth in the game."""
    total = len(word)
    for letter in word.lower():
        if letter in "aeiou":
            total += 1
    return total + 5 if len(word) > 7 else total

def best_word(text):
    """Return the word that's worth the most."""
    return text

print(best_word("tea coffee water"))
```
hint: Remember the best word so far, starting with an empty string.
hint: Go through `text.split()`. If a word has more points than the best so far, it's the new best.
```solution
def points(word):
    """Return what a word is worth in the game."""
    total = len(word)
    for letter in word.lower():
        if letter in "aeiou":
            total += 1
    return total + 5 if len(word) > 7 else total

def best_word(text):
    """Return the word that's worth the most."""
    best = ""
    for word in text.split():
        if points(word) > points(best):
            best = word
    return best

print(best_word("tea coffee water"))
```
With `>`, a word that's worth the same doesn't replace the earlier one. With `>=`, the last one would win.

```tests
# coffee wins
assert best_word("tea coffee water") == "coffee", f"I got `{best_word('tea coffee water')}`."
# The best can come first or last
assert (best_word("mountain sky"), best_word("sky mountain")) == ("mountain", "mountain"), "Try it with the best word at the beginning and at the end."
# With equal points, the first wins
assert best_word("tea sea pea") == "tea", f"For `tea sea pea` I got `{best_word('tea sea pea')}`."
# One word is fine too
assert best_word("sky") == "sky", f"For `sky` I got `{best_word('sky')}`."
```
```wrong
def points(word):
    total = len(word)
    for letter in word.lower():
        if letter in "aeiou":
            total += 1
    return total + 5 if len(word) > 7 else total
def best_word(text):
    best = ""
    for word in text.split():
        if points(word) >= points(best):
            best = word
    return best
```
:::

::: exercise tidy-program "Take it apart"
This program works, but everything is mixed up. Write a function `is_strong(password)` that returns `True` if the password has at least 8 characters **and** at least one digit. The rest of the program should use it, and print the same as before.

```starter
password = input("Password: ")
digits = 0
for letter in password:
    if letter.isdecimal():
        digits += 1
if len(password) >= 8 and digits > 0:
    print("Strong")
else:
    print("Weak")
```
```input
sunflower7
```
hint: The function gets the password as an argument. It doesn't ask for it, and it doesn't print.
hint: In the main part: `if is_strong(input("Password: ")):`
```solution
def is_strong(password):
    """Tell if a password has 8 or more characters and a digit."""
    digits = 0
    for letter in password:
        if letter.isdecimal():
            digits += 1
    return len(password) >= 8 and digits > 0

password = input("Password: ")
if is_strong(password):
    print("Strong")
else:
    print("Weak")
```
Now you can test the rule without typing a password every time.

```tests
# The program still works
assert "Strong" in _output and "Weak" in _rerun("abc") and "Weak" in _rerun("sunflowers"), "It should print Strong or Weak, as before."
# is_strong gives True or False
assert (is_strong("sunflower7"), is_strong("abc1"), is_strong("sunflowers")) == (True, False, False), f"I got {is_strong('sunflower7')}, {is_strong('abc1')} and {is_strong('sunflowers')}."
# The function doesn't print
import io as _io, contextlib as _c
_b = _io.StringIO()
with _c.redirect_stdout(_b):
    is_strong("x")
assert _b.getvalue() == "", "Leave the printing to the main part of the program."
```
```wrong
def is_strong(password):
    digits = 0
    for letter in password:
        if letter.isdecimal():
            digits += 1
    if len(password) >= 8 and digits > 0:
        print("Strong")
    else:
        print("Weak")
is_strong(input("Password: "))
```
:::

## Quiz

```quiz
? Which function is the easiest to test?
- One that asks a question and prints the answer :: You'd have to type something and look at the screen every time.
+ One that gets arguments and returns a value :: One line is enough: `print(share(50, 4) == 12.5)`.
- One that changes a global variable :: You'd have to set the variable first and look at it afterwards.

? What belongs in a docstring?
+ What the function returns, and what the arguments mean :: That's what someone needs who wants to call it.
- How the loop in the function works :: That belongs in a comment, if it isn't clear from the code.
- The date and your name :: Those don't help anyone to use the function.

? You've cut a task into five functions. What's a good way to go on?
- Write all five, and then run the program :: If it fails, you don't know which of the five to look at.
+ Write and test one that doesn't need the others, and then the next :: Every new piece stands on something that works.
- Start with the one that prints the result :: It can't do anything yet without the others.

? What does this print?
| def half(n):
|     """Return half of n."""
|     return n / 2
| print(half(7) == 3.5)
- `3.5` :: The line prints the result of the comparison.
+ `True` :: `half(7)` is 3.5, so the two are equal.
- `Return half of n.` :: A docstring isn't printed when the function runs.
```
