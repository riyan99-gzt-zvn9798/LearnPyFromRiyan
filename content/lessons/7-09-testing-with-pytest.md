---
id: 7.9
title: Testing with pytest
summary: Let the computer check, again and again, that your program still works.
before: functions, modules (lesson 4.8) and raising errors (lesson 4.2)
related: 4.11, 7.8, 7.10, 12.1
source: GE120 | Research Software Engineering with Python | Damien Irving and others | chapter 11, Testing Software | https://third-bit.com/py-rse/testing.html
source: GE042 | The Hitchhiker's Guide to Python | Kenneth Reitz and others | Testing Your Code | https://docs.python-guide.org/writing/tests/
source: GE088 | Programming with Python | Thomas Weise | the parts on testing with pytest | https://thomasweise.github.io/programmingWithPython/programmingWithPython.pdf
---

## What it is and when to use it

You write a function and try it with a few values. It works. A month later you change something, and you try... the same values again? Probably not. That's how mistakes slip in.

A **test** is a small function that does the trying for you: it calls your code, and checks the answer. You keep it. From then on, one command tells you in a second if everything still works. That gives you the courage to improve your code.

The most popular tool for it is **pytest**. Install it with `python -m pip install pytest`.

You don't have to test everything. Begin with the functions that calculate or decide something, and with every mistake you've ever repaired.

## The syntax

```syntax
from bill import split

def test_everyone_pays_the_same():
    assert split(100, 4) == 25
---
from bill import split :: The test file imports your code.
def test_everyone_pays_the_same(): :: The name must begin with `test_`. Let it say what should be true.
assert split(100, 4) == 25 :: If this isn't true, the test fails, and pytest shows you the values.
```

Put it in a file whose name also begins with `test_`, such as `test_bill.py`. Then run, in the terminal:

| Command | What it does |
|---|---|
| `python -m pytest` | runs all the tests it can find |
| `python -m pytest -q` | the same, with less text |
| `python -m pytest test_bill.py` | only this file |
| `python -m pytest -k tip` | only tests with `tip` in their name |
| `python -m pytest -x` | stops at the first failure |

### Errors and floats

```syntax
with pytest.raises(ValueError, match="people"):
    split(100, 0)

assert split(10, 3) == pytest.approx(3.33, abs=0.01)
---
with pytest.raises(ValueError :: The test passes only if this error is raised in the block.
match="people" :: And only if its message has this in it.
pytest.approx(3.33, abs=0.01) :: For floats: close enough is good enough.
```

## Examples

The code boxes on this page run pytest right here. `pytest.main([...])` does the same as the command in the terminal.

```given bill.py "What we're testing"
def split(total, people, tip=0):
    """What everyone pays."""
    if people < 1:
        raise ValueError("people must be 1 or more")
    return total * (1 + tip) / people


def initials(name):
    """The first letters: "ana mora" gives "AM"."""
    return "".join(word[0].upper() for word in name.split(" "))
```

### Your first tests

```given test_bill.py "The tests"
import pytest

from bill import split


def test_everyone_pays_the_same():
    assert split(100, 4) == 25


def test_a_tip_is_added():
    assert split(100, 4, tip=0.1) == pytest.approx(27.5)


def test_nobody_is_an_error():
    with pytest.raises(ValueError, match="1 or more"):
        split(100, 0)
```

```python "Run them"
import pytest

pytest.main(["-q", "--no-header", "test_bill.py"])
```
```output
...                                                                      [100%]
3 passed in 0.01s
```

Each dot is a test that passed.

### A test that fails

```given test_initials.py "Three more, for initials"
from bill import initials


def test_two_words():
    assert initials("ana mora") == "AM"


def test_one_word():
    assert initials("cher") == "C"


def test_two_spaces():
    assert initials("ana  mora") == "AM"
```

```python "What does pytest say?"
import pytest

pytest.main(["-q", "--no-header", "--tb=short", "test_initials.py"])
```
```output
..F                                                                      [100%]
================================== FAILURES ===================================
_______________________________ test_two_spaces _______________________________
test_initials.py:13: in test_two_spaces
    assert initials("ana  mora") == "AM"
           ^^^^^^^^^^^^^^^^^^^^^
bill.py:10: in initials
    return "".join(word[0].upper() for word in name.split(" "))
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
bill.py:10: in <genexpr>
    return "".join(word[0].upper() for word in name.split(" "))
                   ^^^^^^^
E   IndexError: string index out of range
=========================== short test summary info ===========================
FAILED test_initials.py::test_two_spaces - IndexError: string index out of range
1 failed, 2 passed in 0.05s
```

`--tb=short` keeps the report short. Read it from the bottom up: which test failed, and why. An `F` instead of a dot marks the place. Here the function stops with an `IndexError`, because `"ana  mora".split(" ")` has an empty word in the middle. The test found a real mistake: `split()` without the `" "` would solve it.

### What do you test?

Think of three kinds of cases:

- the **normal** case: 100 for 4 people
- the **edges**: one person, zero, an empty list, a very long name, the last day of the month
- the **wrong** input: is there a clear error?

The mistakes nearly always live at the edges.

### A realistic one: first the test, then the code

```python "Test-first"
import pytest
from pathlib import Path

Path("test_password.py").write_text('''
from password import problems

def test_a_good_one():
    assert problems("blue horse 42") == []

def test_too_short():
    assert "at least 8 characters" in problems("a1")

def test_no_digit():
    assert problems("blue horse") == ["a digit"]

def test_empty_has_both_problems():
    assert len(problems("")) == 2
''', encoding="utf-8")

Path("password.py").write_text('''
RULES = {
    "at least 8 characters": lambda text: len(text) >= 8,
    "a digit": lambda text: any(letter.isdigit() for letter in text),
}

def problems(text):
    return [name for name, rule in RULES.items() if not rule(text)]
''', encoding="utf-8")

pytest.main(["-q", "--no-header", "test_password.py"])
```
```output
....                                                                     [100%]
4 passed in 0.01s
```

Writing the tests first makes you think about how you want to *use* the function, before you're busy with how it works. You see them fail, then you write just enough code to make them pass, and then you tidy up. This is called **test-driven development**.

> **Try this:** add a rule "not only digits", starting with a test.

### unittest

Python also has a module of its own for tests, `unittest`. You'll meet it in older projects and in Django. Tests are methods of a class there:

```python "The same with unittest"
import unittest

from bill import split

class SplitTest(unittest.TestCase):
    def test_everyone_pays_the_same(self):
        self.assertEqual(split(100, 4), 25)

    def test_nobody_is_an_error(self):
        with self.assertRaises(ValueError):
            split(100, 0)

result = unittest.TextTestRunner(verbosity=0, stream=open("log.txt", "w")).run(
    unittest.defaultTestLoader.loadTestsFromTestCase(SplitTest))
print(result.testsRun, "tests, all fine:", result.wasSuccessful())
```
```output
2 tests, all fine: True
```

pytest can run these too, so you don't have to rewrite them.

## Common mistakes

### A test that can't fail

```python wrong "It proves nothing"
def add(a, b):
    return a - b

def test_add():
    result = add(2, 0)
    assert result == add(2, 0)
    assert add(0, 0) == 0

test_add()
print("passed!")
```
```output
passed!
```

Comparing the function with itself always works, and with zeros you can't see the difference between plus and minus. Write the answer that you worked out *yourself*, with values that tell the difference. A good habit: break your code on purpose, and see if the test notices.

### Floats with `==`

```python wrong "Off by nearly nothing"
def test_total():
    assert 0.1 + 0.2 == 0.3

test_total()
```
```output
Traceback (most recent call last):
  File "main.py", line 4, in <module>
    test_total()
    ~~~~~~~~~~^^
  File "main.py", line 2, in test_total
    assert 0.1 + 0.2 == 0.3
           ^^^^^^^^^^^^^^^^
AssertionError
```

Use `pytest.approx(0.3)`.

### pytest finds nothing

"no tests ran" usually means that a name doesn't begin with `test_`: the file, or the function.

### Tests that need each other

If the second test only works after the first one, you can't run it alone, and one failure causes ten others. Let every test make what it needs. The next lesson shows how, without copying.

## Exercises

In these exercises, you write the tests. Yours are good if they pass with the right code, and fail with a broken version. That's exactly what's checked.

::: exercise test-shout "Test a function"
`shout(text)` should give the text in capitals with an `!`, and an empty text for an empty text. Write two tests: `test_normal` and `test_empty`.

```starter
def shout(text):
    return text.upper() + "!" if text else ""

def test_normal():
    assert True

def test_empty():
    assert True
```
hint: `assert shout("hey") == "HEY!"`
hint: And what should `shout("")` give?
```solution
def shout(text):
    return text.upper() + "!" if text else ""

def test_normal():
    assert shout("hey") == "HEY!"

def test_empty():
    assert shout("") == ""
```

```tests
def _fails(test, broken):
    global shout
    good, shout = shout, broken
    try:
        test()
    except AssertionError:
        return True
    except Exception:
        return True
    finally:
        shout = good
    return False
# They pass with the right code
test_normal()
test_empty()
# test_normal notices a broken version
assert _fails(test_normal, lambda t: t + "!"), "test_normal doesn't notice when the capitals are forgotten."
assert _fails(test_normal, lambda t: t.upper()), "test_normal doesn't notice when the ! is forgotten."
# test_empty notices one too
assert _fails(test_empty, lambda t: t.upper() + "!"), "test_empty doesn't notice when an empty text gives '!'."
```
```wrong
def shout(text):
    return text.upper() + "!" if text else ""

def test_normal():
    assert shout("HEY") == "HEY!"

def test_empty():
    assert shout("") == ""
```
:::

::: exercise test-edges "Look for the edges"
`ticket_price(age)`: under 4 is free, 4 to 17 costs 5, 18 and older costs 10. Write one test, `test_prices`, that checks all the edges: the last age before each border, and the first one after it.

```starter
def ticket_price(age):
    if age < 4:
        return 0
    return 5 if age < 18 else 10

def test_prices():
    assert ticket_price(30) == 10
```
hint: The borders are between 3 and 4, and between 17 and 18.
```solution
def ticket_price(age):
    if age < 4:
        return 0
    return 5 if age < 18 else 10

def test_prices():
    assert ticket_price(3) == 0
    assert ticket_price(4) == 5
    assert ticket_price(17) == 5
    assert ticket_price(18) == 10
```

```tests
def _notices(broken):
    global ticket_price
    good, ticket_price = ticket_price, broken
    try:
        test_prices()
    except AssertionError:
        return True
    finally:
        ticket_price = good
    return False
# It passes with the right code
test_prices()
# It notices a mistake at the first border
assert _notices(lambda a: 0 if a <= 4 else 5 if a < 18 else 10), "Your test doesn't notice when a 4-year-old gets in free."
assert _notices(lambda a: 0 if a < 3 else 5 if a < 18 else 10), "Your test doesn't notice when a 3-year-old has to pay."
# And at the second
assert _notices(lambda a: 0 if a < 4 else 5 if a <= 18 else 10), "Your test doesn't notice when an 18-year-old pays 5."
assert _notices(lambda a: 0 if a < 4 else 5 if a < 17 else 10), "Your test doesn't notice when a 17-year-old pays 10."
```
```wrong
def ticket_price(age):
    if age < 4:
        return 0
    return 5 if age < 18 else 10

def test_prices():
    assert ticket_price(0) == 0
    assert ticket_price(10) == 5
    assert ticket_price(18) == 10
```
:::

::: exercise make-it-pass "Make the tests pass"
Here it's the other way around: the tests are there, and the function isn't. Write `slug(title)`, which makes a title fit for a web address. Read the tests to find out what it should do.

```starter
def slug(title):
    return title

def test_small_letters_and_dashes():
    assert slug("Hello World") == "hello-world"

def test_other_signs_disappear():
    assert slug("What's new?") == "whats-new"

def test_no_double_dashes():
    assert slug("  tea  &  cake ") == "tea-cake"

for test in [test_small_letters_and_dashes, test_other_signs_disappear, test_no_double_dashes]:
    try:
        test()
        print("passed", test.__name__)
    except AssertionError:
        print("FAILED", test.__name__)
```
hint: Keep only letters, digits and spaces: `"".join(c for c in title.lower() if c.isalnum() or c == " ")`.
hint: `split()` throws away all extra spaces, and `"-".join(...)` puts dashes in between.
```solution
def slug(title):
    kept = "".join(c for c in title.lower() if c.isalnum() or c == " ")
    return "-".join(kept.split())

def test_small_letters_and_dashes():
    assert slug("Hello World") == "hello-world"

def test_other_signs_disappear():
    assert slug("What's new?") == "whats-new"

def test_no_double_dashes():
    assert slug("  tea  &  cake ") == "tea-cake"

for test in [test_small_letters_and_dashes, test_other_signs_disappear, test_no_double_dashes]:
    try:
        test()
        print("passed", test.__name__)
    except AssertionError:
        print("FAILED", test.__name__)
```

```tests
# Small letters and dashes
assert slug("Hello World") == "hello-world", f"slug('Hello World') gives {slug('Hello World')!r}."
# Other signs disappear
assert slug("What's new?") == "whats-new", f"slug(\"What's new?\") gives {slug(chr(87) + 'hat' + chr(39) + 's new?')!r}."
# No double dashes
assert slug("  tea  &  cake ") == "tea-cake", f"slug('  tea  &  cake ') gives {slug('  tea  &  cake ')!r}."
# It also works for a title that isn't in the tests
assert slug("Top 10: Cats!") == "top-10-cats", "Did you write the answers of the tests into the function?"
```
```wrong
def slug(title):
    return {"Hello World": "hello-world", "What's new?": "whats-new"}.get(title, "tea-cake")
```
:::

## Quiz

```quiz
? Which function does pytest run by itself?
- `def check_total():` :: The name has to begin with `test_`.
+ `def test_total():` :: In a file that also begins with `test_`.
- `def total_test():` :: `test_` must be at the beginning.

? Which test tells you the most?
- `assert add(0, 0) == 0` :: This also passes if `add` multiplies or subtracts.
+ `assert add(2, 5) == 7` :: Only adding gives this answer.
- `assert add(2, 5) == add(2, 5)` :: This always passes.

? You repair a mistake. When do you write a test for it?
- Never, it's repaired :: Until someone breaks it again.
+ Preferably before you repair it :: Then you see it fail, and pass afterwards, so you know that the test is right.
- At the end of the year :: By then you've forgotten it.
```
