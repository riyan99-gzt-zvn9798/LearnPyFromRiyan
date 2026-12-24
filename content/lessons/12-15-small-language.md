---
id: 12.15
title: A small programming language
summary: Invent your own language, and write the program that runs it. After this, Python has no secrets any more.
before: classes (module 5), generators (lesson 6.2), regular expressions (lesson 7.1), recursion and trees (lessons 8.8 and 8.9)
related: 3.12, 6.4, 6.11, 7.1, 8.8, 8.9
source: GE125 | Software Design by Example | Greg Wilson | An Interpreter, Parsing Text, and Functions and Closures | https://third-bit.com/sdxpy/interp/index.html
---

## What you'll make

A language of your own. We call it Pebble, and this is a program in it:

```still "A program in Pebble"
let total = 0
let n = 1
while n <= 10 {
  if n % 2 == 0 { total = total + n }
  n = n + 1
}
print total

fun double(x) { return x * 2 }
print double(total)
```

It has variables, sums, loops, choices and functions. Your program reads such a text and runs it. That happens in three stages, and nearly every language works in this way, Python too:

1. **Cut**: from letters to pieces: `let`, `total`, `=`, `0`.
2. **Parse**: from pieces to a *tree* that says what belongs together.
3. **Run**: walk through the tree, and do what it says.

## Step by step

### Step 1: cut the text into pieces

A piece is called a **token**. Here, each token is a tuple with its kind and its value.

::: exercise lang-tokens "From letters to pieces"
Write `cut(text)`, which returns a list of tokens:

- a whole or decimal number: `("number", 3)` or `("number", 2.5)`
- a word that means something: `("word", "while")`, for `let`, `print`, `while`, `if`, `else`, `fun` and `return`
- any other name: `("name", "total")`
- a sign: `("sign", "<=")`. The signs are `<= >= == != < > = + - * / % ( ) { } ,`

Spaces, new lines, and everything from a `#` to the end of the line don't count. For another sign, raise a `SyntaxError` with `line 2: what is '?'`.

```starter
import re

WORDS = {"let", "print", "while", "if", "else", "fun", "return"}

def cut(text):
    return text.split()

print(cut("let n = 3 # three\nprint n<=2.5"))
```
hint: One pattern with names: `(?P<number>\d+(\.\d+)?)|(?P<name>[A-Za-z_]\w*)|(?P<sign><=|>=|==|!=|[-+*/%<>=(){},])|(?P<skip>\s+|#.*)|(?P<wrong>.)`. The long signs come before the short ones.
hint: `for found in re.finditer(...)`, and `found.lastgroup` says which part it was.
hint: The line is `text.count("\n", 0, found.start()) + 1`.
```solution
import re

WORDS = {"let", "print", "while", "if", "else", "fun", "return"}
TOKEN = re.compile(r"(?P<number>\d+(?:\.\d+)?)|(?P<name>[A-Za-z_]\w*)|(?P<sign><=|>=|==|!=|[-+*/%<>=(){},])|(?P<skip>\s+|#.*)|(?P<wrong>.)")

def cut(text):
    tokens = []
    for found in TOKEN.finditer(text):
        kind, value = found.lastgroup, found[0]
        if kind == "wrong":
            raise SyntaxError(f"line {text.count('\n', 0, found.start()) + 1}: what is {value!r}")
        if kind == "number":
            value = float(value) if "." in value else int(value)
        elif kind == "name" and value in WORDS:
            kind = "word"
        if kind != "skip":
            tokens.append((kind, value))
    return tokens

print(cut("let n = 3 # three\nprint n<=2.5"))
```

```tests
# Every kind
assert cut("let n = 3") == [("word", "let"), ("name", "n"), ("sign", "="), ("number", 3)], f"I got {cut('let n = 3')}."
# Without spaces, and long signs
assert cut("n<=2.5") == [("name", "n"), ("sign", "<="), ("number", 2.5)], f"For 'n<=2.5' I got {cut('n<=2.5')}."
assert [_v for _k, _v in cut("a==b!=c>=d=e")] == ["a", "==", "b", "!=", "c", ">=", "d", "=", "e"]
# Names that look like words
assert cut("letter iffy _x2") == [("name", "letter"), ("name", "iffy"), ("name", "_x2")], f"'letter' is a name, and not the word 'let'. I got {cut('letter iffy _x2')}."
# Whole numbers stay whole
assert [type(_v) for _k, _v in cut("3 3.0")] == [int, float]
# Comments and new lines
assert cut("1 # two 3 ?\n4") == [("number", 1), ("number", 4)] and cut("  \n\t") == []
# Something strange
try:
    cut("let a = 1\nlet b = ?")
except SyntaxError as _problem:
    assert str(_problem) == "line 2: what is '?'", f"The message is {str(_problem)!r}."
else:
    raise AssertionError("A question mark isn't in the language. That should give a SyntaxError.")
```
```wrong
import re

WORDS = {"let", "print", "while", "if", "else", "fun", "return"}

def cut(text):
    tokens = []
    for piece in re.findall(r"\d+\.?\d*|\w+|[-+*/%<>=(){},]|<=|>=|==|!=", text):
        if piece[0].isdigit():
            tokens.append(("number", float(piece)))
        elif piece in WORDS:
            tokens.append(("word", piece))
        elif piece[0].isalpha():
            tokens.append(("name", piece))
        else:
            tokens.append(("sign", piece))
    return tokens
```
:::

### Step 2: what belongs together?

`1 + 2 * 3` is 7, and not 9, because `*` binds more strongly than `+`. The parser turns the row of tokens into a tree that shows it: `("+", 1, ("*", 2, 3))`. Whoever runs it later doesn't have to think about rules any more.

There's a beautiful trick for this. Each sign has a **strength**. You read a value, and then go on as long as the next sign is strong enough. For what's on its right, you call yourself, and ask for something stronger.

```picture "1 + 2 * 3 becomes a tree"
---
tokens = ["1", "+", "2", "*", "3"]
def leaf(x): return (x, None, None)
steps = [
    row(tokens, now=[0]) + tree(leaf("1"), now=["1"]),
    row(tokens, dim=[0], now=[1]) + tree(("+", leaf("1"), None), now=["+"]),
    row(tokens, dim=[0, 1], now=[2]) + tree(("+", leaf("1"), leaf("2")), now=["2"]),
    row(tokens, dim=[0, 1, 2], now=[3]) + tree(("+", leaf("1"), ("*", leaf("2"), None)), now=["*"]),
    row(tokens, dim=[0, 1, 2, 3], now=[4]) + tree(("+", leaf("1"), ("*", leaf("2"), leaf("3"))), now=["3"]),
    row(tokens, dim=[0, 1, 2, 3, 4]) + tree(("+", leaf("1"), ("*", leaf("2"), leaf("3"))), good=["*", "+"]),
]
---
- We ask for a sum with a strength of at least 1. First comes a value: 1.
- The next sign is `+`, with strength 3. That's strong enough, so it takes the 1 as its left side.
- For the right side, we ask for something with a strength of at least 4. It begins with the value 2.
- But then comes `*`, with strength 4. That's strong enough to take the 2 away from the `+`.
- The 3 is the right side of the `*`. After it, there's nothing left.
- Done. Whoever works out this tree from the bottom up, first does 2 * 3, and then adds 1. The rule about what goes first is in the shape of the tree.
```

::: exercise lang-parse "From a row to a tree"
Write `parse(tokens)` for sums. It returns a nested tuple. A number stays a number, and a name becomes `("name", "x")`. The strengths are: `==` and `!=` 1, `< > <= >=` 2, `+ -` 3, `* / %` 4. With equal strength, you work from left to right. Brackets go first, and a minus in front of a value becomes `("-", 0, value)`.

```starter
STRENGTH = {"==": 1, "!=": 1, "<": 2, ">": 2, "<=": 2, ">=": 2, "+": 3, "-": 3, "*": 4, "/": 4, "%": 4}

def parse(tokens):
    tokens = list(tokens)

    def value():
        kind, found = tokens.pop(0)
        return found

    def sum_of(least):
        """A value, and everything behind it with a strength of at least `least`."""
        return value()

    return sum_of(1)

n = lambda x: ("number", x)
print(parse([n(1), ("sign", "+"), n(2), ("sign", "*"), n(3)]))
```
hint: In `sum_of`: `left = value()`, and then `while tokens and STRENGTH.get(tokens[0][1], 0) >= least:`
hint: Take the sign off, and read the right side with `sum_of(STRENGTH[sign] + 1)`. Because of that `+ 1`, `7 - 2 - 1` goes from left to right.
hint: In `value`: for `(`, call `sum_of(1)`, and take the `)` off. For `-`: `("-", 0, value())`.
```solution
STRENGTH = {"==": 1, "!=": 1, "<": 2, ">": 2, "<=": 2, ">=": 2, "+": 3, "-": 3, "*": 4, "/": 4, "%": 4}

def parse(tokens):
    tokens = list(tokens)

    def value():
        if not tokens:
            raise SyntaxError("something is missing at the end")
        kind, found = tokens.pop(0)
        if kind == "number":
            return found
        if kind == "name":
            return ("name", found)
        if found == "-":
            return ("-", 0, value())
        if found == "(":
            inside = sum_of(1)
            if not tokens or tokens.pop(0)[1] != ")":
                raise SyntaxError("a bracket isn't closed")
            return inside
        raise SyntaxError(f"I didn't expect {found!r}")

    def sum_of(least):
        """A value, and everything behind it with a strength of at least `least`."""
        left = value()
        while tokens and STRENGTH.get(tokens[0][1], 0) >= least:
            sign = tokens.pop(0)[1]
            left = (sign, left, sum_of(STRENGTH[sign] + 1))
        return left

    tree = sum_of(1)
    if tokens:
        raise SyntaxError(f"I didn't expect {tokens[0][1]!r}")
    return tree

n = lambda x: ("number", x)
print(parse([n(1), ("sign", "+"), n(2), ("sign", "*"), n(3)]))
```

```tests
import re as _re
def _p(text):
    return parse([("number", int(_t)) if _t.isdigit() else ("name", _t) if _t.isalpha() else ("sign", _t) for _t in _re.findall(r"\d+|[a-z]+|[<>=!]=|[-+*/%<>()]", text)])
# One value
assert _p("7") == 7 and _p("x") == ("name", "x"), f"For 7 and x I got {_p('7')} and {_p('x')}."
# Strength
assert _p("1 + 2 * 3") == ("+", 1, ("*", 2, 3)), f"For 1 + 2 * 3 I got {_p('1 + 2 * 3')}."
assert _p("1 * 2 + 3") == ("+", ("*", 1, 2), 3), f"For 1 * 2 + 3 I got {_p('1 * 2 + 3')}."
# From left to right
assert _p("7 - 2 - 1") == ("-", ("-", 7, 2), 1), f"7 - 2 - 1 is (7 - 2) - 1. I got {_p('7 - 2 - 1')}."
# Brackets, and a minus in front
assert _p("(1 + 2) * 3") == ("*", ("+", 1, 2), 3) and _p("2 * -x") == ("*", 2, ("-", 0, ("name", "x"))), f"For 2 * -x I got {_p('2 * -x')}."
assert _p("-2 + 5") == ("+", ("-", 0, 2), 5), f"For -2 + 5 I got {_p('-2 + 5')}. The minus only belongs to the 2."
# Comparing comes last
assert _p("a + 1 <= b * 2 == c") == ("==", ("<=", ("+", ("name", "a"), 1), ("*", ("name", "b"), 2)), ("name", "c"))
# Mistakes
for _x in ["1 +", "(1 + 2", "1 2", ")", "", "* 3"]:
    try:
        _t = _p(_x)
    except SyntaxError:
        continue
    raise AssertionError(f"{_x!r} isn't a good sum, but I got {_t}.")
```
```wrong
STRENGTH = {"==": 1, "!=": 1, "<": 2, ">": 2, "<=": 2, ">=": 2, "+": 3, "-": 3, "*": 4, "/": 4, "%": 4}

def parse(tokens):
    tokens = list(tokens)

    def value():
        kind, found = tokens.pop(0)
        if found == "-":
            return ("-", 0, value())
        if found == "(":
            inside = sum_of(1)
            tokens.pop(0)
            return inside
        return found if kind == "number" else ("name", found)

    def sum_of(least):
        left = value()
        while tokens and STRENGTH.get(tokens[0][1], 0) >= least:
            sign = tokens.pop(0)[1]
            left = (sign, left, sum_of(STRENGTH[sign]))
        return left

    return sum_of(1)
```
:::

### Step 3: walk through the tree

::: exercise lang-run "Work it out"
Write `work_out(tree, names)`. `names` is a dictionary with the variables. A number is itself. `("name", "x")` is looked up; if it isn't there, a `NameError` says `I don't know x`. For a sum, work out both sides first, and then do the operation. A comparison gives 1 or 0. Dividing by zero gives a `ZeroDivisionError` by itself.

```starter
import operator

DO = {"+": operator.add}

def work_out(tree, names):
    return tree

print(work_out(("+", 1, ("*", 2, ("name", "x"))), {"x": 5}))
```
hint: `match tree:` with `case ("name", name):` and `case (sign, left, right):` reads very nicely ([[3.12|lesson 3.12]]).
hint: The function calls itself for the left and the right side.
hint: `int(True)` is 1. The module `operator` has `sub`, `mul`, `truediv`, `mod`, `eq`, `ne`, `lt`, `gt`, `le` and `ge`.
```solution
import operator

DO = {"+": operator.add, "-": operator.sub, "*": operator.mul, "/": operator.truediv, "%": operator.mod,
      "==": operator.eq, "!=": operator.ne, "<": operator.lt, ">": operator.gt, "<=": operator.le, ">=": operator.ge}

def work_out(tree, names):
    match tree:
        case ("name", name):
            if name not in names:
                raise NameError(f"I don't know {name}")
            return names[name]
        case (sign, left, right):
            result = DO[sign](work_out(left, names), work_out(right, names))
            return int(result) if isinstance(result, bool) else result
        case number:
            return number

print(work_out(("+", 1, ("*", 2, ("name", "x"))), {"x": 5}))
```

```tests
# Numbers and names
assert work_out(7, {}) == 7 and work_out(("name", "x"), {"x": 5}) == 5
# Sums in sums
assert work_out(("+", 1, ("*", 2, ("name", "x"))), {"x": 5}) == 11, f"1 + 2 * x, with x = 5, is 11. I got {work_out(('+', 1, ('*', 2, ('name', 'x'))), {'x': 5})}."
assert work_out(("-", ("-", 7, 2), 1), {}) == 4 and work_out(("%", 7, 4), {}) == 3 and work_out(("/", 1, 4), {}) == 0.25
# Comparing
_r = work_out(("<=", 3, 3), {})
assert _r == 1 and not isinstance(_r, bool), f"A comparison gives the number 1 or 0, and not {_r!r}."
assert [work_out((_s, 2, 3), {}) for _s in ("==", "!=", "<", ">", "<=", ">=")] == [0, 1, 1, 0, 1, 0]
# An unknown name
try:
    work_out(("+", 1, ("name", "tea")), {"x": 1})
except NameError as _problem:
    assert str(_problem) == "I don't know tea", f"The message is {str(_problem)!r}."
else:
    raise AssertionError("An unknown name should give a NameError.")
# Dividing by zero
try:
    work_out(("/", 1, 0), {})
except ZeroDivisionError:
    pass
else:
    raise AssertionError("1 / 0 should give a ZeroDivisionError.")
```
```wrong
import operator

DO = {"+": operator.add, "-": operator.sub, "*": operator.mul, "/": operator.floordiv, "%": operator.mod,
      "==": operator.eq, "!=": operator.ne, "<": operator.lt, ">": operator.gt, "<=": operator.le, ">=": operator.ge}

def work_out(tree, names):
    match tree:
        case ("name", name):
            return names[name]
        case (sign, left, right):
            return DO[sign](work_out(left, names), work_out(right, names))
        case number:
            return number
```
:::

## The whole program

The rest is more of the same. A statement such as `while n < 3 { ... }` also becomes a tuple, with a list of statements in it, and running it is one more `case`. A function remembers its own statements and the names around it. That's a closure, as in [[6.4|lesson 6.4]].

```python "pebble.py"
import operator
import re

WORDS = {"let", "print", "while", "if", "else", "fun", "return"}
TOKEN = re.compile(r"(?P<number>\d+(?:\.\d+)?)|(?P<name>[A-Za-z_]\w*)|(?P<sign><=|>=|==|!=|[-+*/%<>=(){},])|(?P<skip>\s+|#.*)|(?P<wrong>.)")
STRENGTH = {"==": 1, "!=": 1, "<": 2, ">": 2, "<=": 2, ">=": 2, "+": 3, "-": 3, "*": 4, "/": 4, "%": 4}
DO = {"+": operator.add, "-": operator.sub, "*": operator.mul, "/": operator.truediv, "%": operator.mod,
      "==": operator.eq, "!=": operator.ne, "<": operator.lt, ">": operator.gt, "<=": operator.le, ">=": operator.ge}


# ----- 1. cut -----------------------------------------------------------------

def cut(text):
    """Yields (kind, value, line)."""
    for found in TOKEN.finditer(text):
        kind, value, line = found.lastgroup, found[0], text.count("\n", 0, found.start()) + 1
        if kind == "wrong":
            raise SyntaxError(f"line {line}: what is {value!r}")
        if kind == "number":
            value = float(value) if "." in value else int(value)
        elif kind == "name" and value in WORDS:
            kind = "word"
        if kind != "skip":
            yield kind, value, line
    yield "end", "the end", text.count("\n") + 1


# ----- 2. parse ---------------------------------------------------------------

class Parser:
    def __init__(self, text):
        self.tokens, self.at = list(cut(text)), 0

    @property
    def next(self):
        return self.tokens[self.at][1]

    def take(self, wanted=None):
        """The next token. With `wanted`, it has to be that value or that kind."""
        kind, value, line = self.tokens[self.at]
        if wanted is not None and wanted not in (value, kind):
            raise SyntaxError(f"line {line}: I expected {wanted!r}, and not {value!r}")
        self.at += 1
        return value

    def program(self, end="the end"):
        statements = []
        while self.next != end:
            statements.append(self.statement())
        self.take(end)
        return statements

    def block(self):
        self.take("{")
        return self.program("}")

    def statement(self):
        match self.next:
            case "let":
                self.take()
                name = self.take("name")
                self.take("=")
                return "let", name, self.sum_of()
            case "print" | "return" as word:
                self.take()
                return word, self.sum_of()
            case "while":
                self.take()
                return "while", self.sum_of(), self.block()
            case "if":
                self.take()
                condition, then = self.sum_of(), self.block()
                other = []
                if self.next == "else":
                    self.take()
                    other = [self.statement()] if self.next == "if" else self.block()
                return "if", condition, then, other
            case "fun":
                self.take()
                name = self.take("name")
                return "fun", name, self.between_brackets(lambda: self.take("name")), self.block()
        if self.tokens[self.at][0] == "name" and self.tokens[self.at + 1][1] == "=":
            name = self.take()
            self.take("=")
            return "set", name, self.sum_of()
        return "do", self.sum_of()

    def between_brackets(self, part):
        self.take("(")
        parts = []
        while self.next != ")":
            parts.append(part())
            if self.next != ")":
                self.take(",")
        self.take(")")
        return parts

    def value(self):
        kind, value, line = self.tokens[self.at]
        if kind == "number":
            return self.take()
        if kind == "name":
            self.take()
            return ("call", value, self.between_brackets(self.sum_of)) if self.next == "(" else ("name", value)
        if value == "-":
            self.take()
            return "-", 0, self.value()
        if value == "(":
            self.take()
            inside = self.sum_of()
            self.take(")")
            return inside
        raise SyntaxError(f"line {line}: I didn't expect {value!r}")

    def sum_of(self, least=1):
        left = self.value()
        while STRENGTH.get(self.next, 0) >= least:
            sign = self.take()
            left = sign, left, self.sum_of(STRENGTH[sign] + 1)
        return left


# ----- 3. run -----------------------------------------------------------------

class Return(Exception):
    """Carries a result out of a function, however deep we are in loops."""


class Names:
    """The variables of a block, and behind them those of the block around it."""

    def __init__(self, around=None):
        self.own, self.around = {}, around

    def owner(self, name):
        if name in self.own:
            return self.own
        if self.around is None:
            raise NameError(f"I don't know {name}")
        return self.around.owner(name)


def work_out(tree, names):
    match tree:
        case ("name", name):
            return names.owner(name)[name]
        case ("call", name, parts):
            wants, body, around = names.owner(name)[name]
            if len(parts) != len(wants):
                raise TypeError(f"{name} wants {len(wants)} values, and not {len(parts)}")
            inside = Names(around)
            inside.own.update(zip(wants, [work_out(part, names) for part in parts]))
            try:
                run(body, inside)
            except Return as result:
                return result.args[0]
            return 0
        case (sign, left, right):
            result = DO[sign](work_out(left, names), work_out(right, names))
            return int(result) if isinstance(result, bool) else result
        case number:
            return number


def run(statements, names):
    for statement in statements:
        match statement:
            case ("let", name, tree):
                names.own[name] = work_out(tree, names)
            case ("set", name, tree):
                names.owner(name)[name] = work_out(tree, names)
            case ("print", tree):
                print(work_out(tree, names))
            case ("while", condition, body):
                while work_out(condition, names):
                    run(body, Names(names))
            case ("if", condition, then, other):
                run(then if work_out(condition, names) else other, Names(names))
            case ("fun", name, wants, body):
                names.own[name] = wants, body, names
            case ("return", tree):
                raise Return(work_out(tree, names))
            case ("do", tree):
                work_out(tree, names)


def pebble(text):
    try:
        run(Parser(text).program(), Names())
    except (SyntaxError, NameError, TypeError, ZeroDivisionError) as problem:
        print("Pebble stopped:", problem)


pebble("""
let total = 0
let n = 1
while n <= 10 {
  if n % 2 == 0 { total = total + n }
  n = n + 1
}
print total

# a function that calls itself
fun fib(n) {
  if n < 2 { return n }
  return fib(n - 1) + fib(n - 2)
}
print fib(15)

# the largest number that divides both
fun shared(a, b) {
  while b != 0 { let rest = a % b   a = b   b = rest }
  return a
}
print shared(84, 36)
print total + tea
""")
pebble("print (1 + 2) * -3\nlet x = (4")
```
```output
30
610
12
Pebble stopped: I don't know tea
Pebble stopped: line 2: I expected ')', and not 'the end'
```

- `return` in the middle of a loop has to stop the whole function. An exception does just that: it jumps out of everything, up to where someone catches it.
- `Names` has a link to the names around it. If a name isn't here, you ask one further. That's exactly what Python does with its scopes ([[2.10|lesson 2.10]]).
- In the second program, the first line isn't run either. The whole text is parsed first. That's why Python, too, gives a `SyntaxError` before it does anything.

## Go further

- Add texts: `"hello"`. You need one more part in the pattern, and one more line in `value`. Then `+` works by itself. Why?
- Add `and`, `or` and `not`. Careful: in `a and b`, `b` may only be worked out if `a` is true.
- Lists, and `for x in list`. Now you'll find out why language designers argue so much.
- Look at how Python does this: `import ast; print(ast.dump(ast.parse("1 + 2 * 3"), indent=2))`, and `dis.dis` in [[6.11|lesson 6.11]].
- Pebble is slow, because it walks through the tree again and again. Real languages first translate it into simple instructions. *Software Design by Example* has a chapter on that.
