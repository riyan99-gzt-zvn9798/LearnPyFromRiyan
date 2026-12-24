---
id: 7.14
title: Version control with Git
summary: Keep every version of your work, try things without fear, and work together.
before: the terminal (lesson 1.2) and laying out a project (lesson 4.11)
related: 4.11, 7.12, 10.15
source: GE120 | Research Software Engineering with Python | Damien Irving and others | chapters 6 and 7, Using Git at the Command Line and Going Further with Git | https://third-bit.com/py-rse/git-cmdline.html
source: GE013 | Beyond the Basic Stuff with Python | Al Sweigart | chapter 12, Organizing Your Code Projects with Git | https://inventwithpython.com/beyond/chapter12.html
---

## What it is and when to use it

`report_final.py`, `report_final2.py`, `report_REALLY_final.py`. Everyone has done it. **Git** does it properly. It keeps a snapshot of your whole project each time you ask it to, with a note of what you changed and why. You can look back, go back, and try something new without risking what works.

**GitHub** (and GitLab, and others) is a website where you put a copy of that history. It's a backup, and a place to work together. Git itself works fine without it.

Use it for every project that you keep for more than a day. It takes two minutes to set up. Git isn't part of Python: get it from [git-scm.com](https://git-scm.com).

## The syntax

Three places matter:

1. your **files**, as you see them in the folder
2. the **staging area**: what goes into the next snapshot
3. the **history**: all snapshots, called **commits**

| Command | What it does |
|---|---|
| `git init` | begin: this folder is now a project |
| `git status` | what has changed? |
| `git add report.py` | put it in the staging area (`git add .` for everything) |
| `git commit -m "Add a total"` | take the snapshot, with a note |
| `git log --oneline` | the history, one line each |
| `git diff` | what did I change since the last snapshot? |

### Going back

| Command | What it does |
|---|---|
| `git restore report.py` | throw away your changes in this file |
| `git restore --staged report.py` | take it out of the staging area |
| `git revert 1a2b3c4` | a new commit that undoes an old one |
| `git switch --detach 1a2b3c4` | look around in an old version (`git switch main` brings you back) |

### Branches

| Command | What it does |
|---|---|
| `git switch -c idea` | make a branch and go there |
| `git switch main` | go back |
| `git merge idea` | bring the work of `idea` into this branch |

### GitHub

| Command | What it does |
|---|---|
| `git clone ADDRESS` | get a copy of a project |
| `git push` | send your commits |
| `git pull` | get the commits of others |

## See it happen

Each dot is a commit. A branch is a name that points to one of them.

```picture "A branch, and a merge"
---
P = {"1": (20, 50), "2": (75, 50), "3": (130, 100), "4": (185, 100), "5": (130, 50), "6": (240, 50)}
def show(dots, links, names, now):
    pic = graph({d: P[d] for d in dots}, {l: None for l in links}, now=[now])
    for name, dot in names.items():
        x, y = P[dot]
        pic.text(x - len(name) * 4.5, y - 26 if y < 80 else y + 36, name, "good" if dot == now else "dim")
    pic.width, pic.height = 270, 142
    return pic
steps = [
    show(["1", "2"], [("1", "2")], {"main": "2"}, "2"),
    show(["1", "2", "3", "4"], [("1", "2"), ("2", "3"), ("3", "4")], {"main": "2", "idea": "4"}, "4"),
    show(["1", "2", "3", "4", "5"], [("1", "2"), ("2", "3"), ("3", "4"), ("2", "5")], {"main": "5", "idea": "4"}, "5"),
    show(["1", "2", "3", "4", "5", "6"], [("1", "2"), ("2", "3"), ("3", "4"), ("2", "5"), ("5", "6"), ("4", "6")], {"main": "6", "idea": "4"}, "6"),
]
---
- Two commits. `main` is the name of the branch you start on. It points to the last one.
- `git switch -c idea`, and two commits there. `main` stayed where it was, so nothing can go wrong with it.
- Back on `main`, you repair something else. Now the two branches have gone their own ways.
- `git merge idea` makes a commit with both. If the same line was changed on both sides, Git asks you to choose.
```

## Examples

### Your first commits

Tell Git who you are, once on each computer: `git config --global user.name "Your Name"` and `git config --global user.email "you@example.com"`. Below, it's done for one project only.

```given report.py "A small program"
prices = [2.5, 18, 12]
print(sum(prices))
```

```given .gitignore "What Git should leave alone"
.venv/
__pycache__/
.env
```

```terminal web "Begin"
$ git init -b main
Initialized empty Git repository in ...
$ git config user.name "Ana"
$ git config user.email "ana@example.com"
$ git status --short
?? .gitignore
?? report.py
$ git add .
$ git commit -m "Add a report with the total"
[main (root-commit) ...] Add a report with the total
 2 files changed, 5 insertions(+)
 create mode 100644 .gitignore
 create mode 100644 report.py
```

`??` means that Git doesn't know the file yet. The file `.gitignore` lists what should never be in the history: the environment, caches, and above all passwords.

### Change, look, commit

```terminal web "The daily round"
$ python -c "open('report.py', 'a').write('print(max(prices))\n')"
$ git diff
diff --git a/report.py b/report.py
...
 prices = [2.5, 18, 12]
 print(sum(prices))
+print(max(prices))
$ git commit -am "Show the highest price"
[main ...] Show the highest price
 1 file changed, 1 insertion(+)
$ git log --oneline
... Show the highest price
... Add a report with the total
```

(The first line stands for editing the file in your editor.) In a `diff`, `+` is a new line and `-` is one that's gone. With `-am`, you add and commit all changed files in one go. The strange code in front of each line of the log is the name of the commit.

### Undo

```terminal web "That was a bad idea"
$ python -c "open('report.py', 'w').write('oops')"
$ git status --short
 M report.py
$ git restore report.py
$ python report.py
32.5
18
```

What you've committed is safe. What you haven't is gone after `git restore`, so be sure before you use it.

### A realistic one: a branch for a new idea

```terminal web "Try it out on the side"
$ git switch -c average
Switched to a new branch 'average'
$ python -c "open('report.py', 'a').write('print(sum(prices) / len(prices))\n')"
$ git commit -am "Show the average"
[average ...] Show the average
 1 file changed, 1 insertion(+)
$ git switch main
Switched to branch 'main'
$ python report.py
32.5
18
$ git merge average
Updating ...
Fast-forward
...
 1 file changed, 1 insertion(+)
$ python report.py
32.5
18
10.833333333333334
```

On `main`, the average wasn't there until the merge. While you're trying something, everyone else has a version that works.

On GitHub, you don't merge directly. You push your branch and open a **pull request**: "here's my change, please have a look". Others comment on it, tests run by themselves, and then it's merged.

> **Try this:** put one of your own programs under Git, and make three small commits.

## Good commits

- **Small.** One change at a time: "Repair the rounding of the tax", not "various things".
- **Working.** Run your tests first.
- **A clear note.** Finish the sentence "This commit will ...": *add a total*, *repair the date*. If the reason isn't obvious, add it below, after an empty line.

## Common mistakes

### A password in the history

Once it's committed, it's in there, also if you delete it in the next commit. If you've pushed it, treat it as known to the world: change the password at once. Prevent it with `.gitignore`, and look at `git status` before you add.

### Afraid of a conflict

If two people changed the same line, Git stops the merge, and puts both versions in the file:

```still "A conflict in report.py"
<<<<<<< HEAD
print(f"Total: {sum(prices)}")
=======
print("Total is", sum(prices))
>>>>>>> nicer-text
```

Nothing is broken. Make of these lines what it should be, remove the three marker lines, and then `git add` and `git commit`. With `git merge --abort`, you go back to before the merge.

### `git push --force`

It overwrites the history on the server, with everyone else's work in it. Don't use it on a branch that you share.

### Everything in one commit, on Friday

Then the history doesn't help you: which of the 40 changes broke it? Commit whenever something works, several times a day.

## Exercises

These exercises are about how Git thinks. The real practice is in the terminal.

::: exercise mini-diff "Your own diff"
Write `diff(old, new)`. Both are lists of lines without doubles. Return a list of texts: first the lines that are gone, as `"- line"`, in the old order, and then the new ones, as `"+ line"`, in the new order.

```starter
def diff(old, new):
    return []

print(diff(["a", "b", "c"], ["a", "c", "d"]))
```
hint: A line is gone if it's in `old` and not in `new`.
```solution
def diff(old, new):
    gone = [f"- {line}" for line in old if line not in new]
    added = [f"+ {line}" for line in new if line not in old]
    return gone + added

print(diff(["a", "b", "c"], ["a", "c", "d"]))
```
The real `diff` also shows where in the file the change is, and can deal with moved and double lines.

```tests
# One gone, one new
assert diff(["a", "b", "c"], ["a", "c", "d"]) == ["- b", "+ d"], f"I got {diff(['a', 'b', 'c'], ['a', 'c', 'd'])}."
# Nothing changed
assert diff(["a"], ["a"]) == []
# Everything changed
assert diff(["y", "x"], ["q", "p"]) == ["- y", "- x", "+ q", "+ p"], f"I got {diff(['y', 'x'], ['q', 'p'])}. Keep the order of the lines."
```
```wrong
def diff(old, new):
    return [f"- {line}" for line in sorted(set(old) - set(new))] + [f"+ {line}" for line in sorted(set(new) - set(old))]
```
:::

::: exercise history "Walk back through the history"
In `commits`, each commit has a message and a parent (the one before it). Write `log(commits, start)`. It returns the messages from `start` back to the first one, newest first, as `git log` does.

```starter
def log(commits, start):
    return [commits[start]["message"]]

commits = {
    "a1": {"message": "Begin", "parent": None},
    "b2": {"message": "Add total", "parent": "a1"},
    "c3": {"message": "Repair total", "parent": "b2"},
    "d4": {"message": "Try an idea", "parent": "a1"},
}
print(log(commits, "c3"))
```
hint: `while name is not None:`, and at the end of each round, go to the parent.
```solution
def log(commits, start):
    messages = []
    name = start
    while name is not None:
        messages.append(commits[name]["message"])
        name = commits[name]["parent"]
    return messages

commits = {
    "a1": {"message": "Begin", "parent": None},
    "b2": {"message": "Add total", "parent": "a1"},
    "c3": {"message": "Repair total", "parent": "b2"},
    "d4": {"message": "Try an idea", "parent": "a1"},
}
print(log(commits, "c3"))
```
A branch is nothing more than a name for a starting point.

```tests
# From the newest one
assert log(commits, "c3") == ["Repair total", "Add total", "Begin"], f"I got {log(commits, 'c3')}."
# Another branch
assert log(commits, "d4") == ["Try an idea", "Begin"], f"From d4 I got {log(commits, 'd4')}."
# The first commit
assert log(commits, "a1") == ["Begin"]
```
```wrong
def log(commits, start):
    messages = []
    for name in reversed(commits):
        messages.append(commits[name]["message"])
    return messages[:3]
```
:::

::: exercise ignore-files "What does .gitignore skip?"
Write `ignored(path, patterns)`. A pattern that ends in `/` is the name of a folder: everything in a folder with that name is skipped. Any other pattern is about the name of the file itself, and may have `*` in it, such as `*.log`.

```starter
def ignored(path, patterns):
    return path in patterns

print(ignored("src/__pycache__/a.pyc", ["__pycache__/", "*.log"]))
```
hint: `*folders, name = path.split("/")`
hint: `fnmatch.fnmatch(name, pattern)` from the standard library compares with a `*`.
```solution
from fnmatch import fnmatch

def ignored(path, patterns):
    *folders, name = path.split("/")
    for pattern in patterns:
        if pattern.endswith("/"):
            if pattern[:-1] in folders:
                return True
        elif fnmatch(name, pattern):
            return True
    return False

print(ignored("src/__pycache__/a.pyc", ["__pycache__/", "*.log"]))
```

```tests
_p = [".venv/", "__pycache__/", "*.log", ".env"]
# Folders
assert ignored(".venv/lib/x.py", _p) and ignored("src/__pycache__/a.pyc", _p), "Everything in .venv/ and __pycache__/ should be skipped."
# Files
assert ignored("app.log", _p) and ignored("logs/old.log", _p) and ignored(".env", _p), "app.log, logs/old.log and .env should be skipped."
# The rest isn't
assert not ignored("src/app.py", _p) and not ignored("my.log.txt", _p) and not ignored("src/.venv.py", _p) and not ignored("old.env", _p), "src/app.py, my.log.txt, src/.venv.py and old.env shouldn't be skipped."
```
```wrong
def ignored(path, patterns):
    return any(pattern.strip("*/") in path for pattern in patterns)
```
:::

## Quiz

```quiz
? What's the difference between `git add` and `git commit`?
- They do the same :: They're two steps.
+ `add` chooses what goes into the snapshot, `commit` takes it :: So you can leave a half-finished file out.
- `add` sends it to GitHub :: That's `push`.

? You've made a mess of `report.py`, and haven't committed it. How do you get the last good version?
+ `git restore report.py` :: It puts back the version of the last commit.
- `git delete report.py` :: That command doesn't exist.
- You can't :: That's exactly what Git is for.

? Why do you work on a branch?
- It's faster :: It makes no difference.
+ So that `main` keeps working while you try something :: You merge it when it's good.
- Git requires it :: You can do everything on `main`, but it's less safe.
```
