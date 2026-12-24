---
id: 12.16
title: Static site generator
summary: Write your pages as plain text, and let a program make a whole website of them. That's how this site was made.
before: files and paths (module 4), regular expressions (lesson 7.1) and a little HTML (lesson 10.1)
related: 4.3, 4.4, 7.1, 7.12, 10.1, 10.3, 10.15
source: GE125 | Software Design by Example | Greg Wilson | A Template Expander | https://third-bit.com/sdxpy/template/index.html
source: GE081 | Practice Python Projects | Sundeep Agarwal | Markdown input | https://learnbyexample.github.io/practice_python_projects/find_typos/markdown.html
---

## What you'll make

```still "From this"
title: Making tea
date: 2027-01-05

Good tea needs **time**. You need:

- fresh water
- a [warm pot](the-pot)
```

```still "To this"
<h1>Making tea</h1>
<p>Good tea needs <strong>time</strong>. You need:</p>
<ul>
<li>fresh water</li>
<li>a <a href="the-pot.html">warm pot</a></li>
</ul>
```

For a site that doesn't change with each visitor, you need no server program and no database. You write text files, a program makes HTML files of them, and any cheap host can hand those out. It's fast, safe, and it never breaks at night.

The site that you're reading now was made in this way: text files in a small language of our own, and a Python program that turns them into pages, and checks every link and every example.

The language with `**` and `-` is a small part of **Markdown**. You find it everywhere: on GitHub, in chat programs, in notes.

## Step by step

### Step 1: inside a line

::: exercise ssg-inline "Bold, code and links"
Write `inline(text)`, which makes HTML of a line:

- `&`, `<` and `>` are made safe, everywhere
- `` `x < 1` `` becomes `<code>x &lt; 1</code>`. Within code, nothing else is changed.
- `**bold**` becomes `<strong>bold</strong>`, and `*slanting*` becomes `<em>slanting</em>`
- `[text](address)` becomes `<a href="address">text</a>`

```starter
import re
from html import escape

def inline(text):
    return escape(text)

print(inline("Use **fresh** water, and `x < 1`. See [the pot](pot.html)."))
```
hint: Cut the text at the code first: `re.split(r"`([^`]+)`", text)`. The parts at an odd place (1, 3, 5...) are code.
hint: For the other parts: `re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", part)`, and then the single `*`.
hint: `re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', part)`
```solution
import re
from html import escape

def inline(text):
    parts = re.split(r"`([^`]+)`", text)
    for number, part in enumerate(parts):
        part = escape(part, quote=False)
        if number % 2:
            part = f"<code>{part}</code>"
        else:
            part = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", part)
            part = re.sub(r"\*(.+?)\*", r"<em>\1</em>", part)
            part = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', part)
        parts[number] = part
    return "".join(parts)

print(inline("Use **fresh** water, and `x < 1`. See [the pot](pot.html)."))
```

```tests
def _same(text, wanted):
    assert inline(text) == wanted, f"For {text!r} I got {inline(text)!r}."
# Plain text is made safe
_same("tea & <cake>", "tea &amp; &lt;cake&gt;")
# Bold and slanting
_same("a **b** c", "a <strong>b</strong> c"); _same("a *b* c", "a <em>b</em> c"); _same("**a** and **b**", "<strong>a</strong> and <strong>b</strong>")
# Code, in which nothing changes
_same("`x < 1`", "<code>x &lt; 1</code>"); _same("`2 ** 3` and `a*b*c`", "<code>2 ** 3</code> and <code>a*b*c</code>")
# Links
_same("see [the pot](pot.html).", 'see <a href="pot.html">the pot</a>.'); _same("[a **b**](c)", '<a href="c">a <strong>b</strong></a>')
# Two links in one line
_same("[a](b) [c](d)", '<a href="b">a</a> <a href="d">c</a>')
```
```wrong
import re
from html import escape

def inline(text):
    text = escape(text, quote=False)
    text = re.sub(r"`(.+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*(.+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*(.+)\*", r"<em>\1</em>", text)
    return re.sub(r"\[(.+)\]\((.+)\)", r'<a href="\2">\1</a>', text)
```
:::

### Step 2: headings, lists and paragraphs

::: exercise ssg-blocks "From lines to blocks"
Write `to_html(text)`. The blocks are separated by empty lines.

- A block that begins with `# `, `## ` or `### ` is a heading: `<h1>`, `<h2>` or `<h3>`.
- A block in which every line begins with `- ` is a list: `<ul>`, with a `<li>` for each line, and `</ul>`, each on a line of its own.
- Anything else is a paragraph: `<p>...</p>`. The lines are joined with a space.

The blocks are joined with a new line. You don't need `inline` here: use `escape` for the text.

```starter
from html import escape

def to_html(text):
    return f"<p>{escape(text)}</p>"

print(to_html("# Tea\n\nGood tea\nneeds time.\n\n- water\n- a pot"))
```
hint: `re.split(r"\n\s*\n", text.strip())` cuts the text into blocks.
hint: `marks, _, rest = block.partition(" ")`. It's a heading if `marks` is in `("#", "##", "###")`.
```solution
import re
from html import escape

def to_html(text):
    result = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = [line.strip() for line in block.splitlines()]
        marks, _, rest = block.partition(" ")
        if marks in ("#", "##", "###"):
            result.append(f"<h{len(marks)}>{escape(rest)}</h{len(marks)}>")
        elif lines and all(line.startswith("- ") for line in lines):
            result += ["<ul>", *(f"<li>{escape(line[2:])}</li>" for line in lines), "</ul>"]
        elif lines:
            result.append(f"<p>{escape(' '.join(lines))}</p>")
    return "\n".join(result)

print(to_html("# Tea\n\nGood tea\nneeds time.\n\n- water\n- a pot"))
```

```tests
def _same(text, wanted):
    assert to_html(text) == wanted, f"For {text!r} I got:\n{to_html(text)}"
# Paragraphs
_same("Good tea", "<p>Good tea</p>"); _same("Good tea\nneeds time.\n\nAnd a pot.", "<p>Good tea needs time.</p>\n<p>And a pot.</p>")
# Headings
_same("# Tea", "<h1>Tea</h1>"); _same("### A small one", "<h3>A small one</h3>"); _same("#hashtag", "<p>#hashtag</p>")
# Lists
_same("- water\n- a pot", "<ul>\n<li>water</li>\n<li>a pot</li>\n</ul>")
_same("tea - with\n- milk", "<p>tea - with - milk</p>")
# Several empty lines, and safe
_same("\n\na < b\n\n\n  \nc\n", "<p>a &lt; b</p>\n<p>c</p>")
_same("", "")
```
```wrong
from html import escape

def to_html(text):
    result = []
    for line in text.split("\n"):
        if line.startswith("#"):
            level = line.count("#")
            result.append(f"<h{level}>{escape(line.strip('# '))}</h{level}>")
        elif line.startswith("- "):
            result += ["<ul>", f"<li>{escape(line[2:])}</li>", "</ul>"]
        elif line:
            result.append(f"<p>{escape(line)}</p>")
    return "\n".join(result)
```
:::

### Step 3: the head of the page

At the top of each file, there are a few lines with facts about the page: the title, the date. They're for the program, and not for the reader.

::: exercise ssg-head "Take the head off"
Write `split_page(name, text)`. It returns `(facts, body)`: a dictionary with the facts, and the text below the first empty line, without empty lines around it. `title` and `date` must be there. If one is missing, raise a `ValueError` with `tea.txt: no date`. If a line of the head has no colon, with `tea.txt: strange line: hello`.

```starter
def split_page(name, text):
    return {}, text

print(split_page("tea.txt", "title: Making tea\ndate: 2027-01-05\n\nGood tea needs time."))
```
hint: `head, _, body = text.partition("\n\n")`
hint: `key, colon, value = line.partition(":")`. The value may have a colon in it, too.
```solution
def split_page(name, text):
    head, _, body = text.strip().partition("\n\n")
    facts = {}
    for line in head.splitlines():
        key, colon, value = line.partition(":")
        if not colon:
            raise ValueError(f"{name}: strange line: {line}")
        facts[key.strip()] = value.strip()
    for needed in ("title", "date"):
        if not facts.get(needed):
            raise ValueError(f"{name}: no {needed}")
    return facts, body.strip()

print(split_page("tea.txt", "title: Making tea\ndate: 2027-01-05\n\nGood tea needs time."))
```

```tests
_f, _b = split_page("tea.txt", "title: Tea: the basics\ndate: 2027-01-05\n\nOne.\n\nTwo.\n")
# The facts
assert _f == {"title": "Tea: the basics", "date": "2027-01-05"}, f"The facts are {_f}. A title may have a colon in it."
# The body
assert _b == "One.\n\nTwo.", f"The body is {_b!r}. Only the first empty line separates the head from the rest."
# More facts are fine
assert split_page("x", "title: a\ndate: b\ntags: c, d\n\nz")[0]["tags"] == "c, d"
# Mistakes
def _error(text):
    try:
        return f"no error, but {split_page('tea.txt', text)}"
    except ValueError as _problem:
        return str(_problem)
assert _error("title: Tea\n\nHi") == "tea.txt: no date" and _error("date: 2027-01-05\ntitle:\n\nHi") == "tea.txt: no title", f"I got: {_error('title: Tea' + chr(10) * 2 + 'Hi')}"
assert _error("title: Tea\nhello\n\nHi") == "tea.txt: strange line: hello", f"I got: {_error('title: Tea' + chr(10) + 'hello' + chr(10) * 2 + 'Hi')}"
```
```wrong
def split_page(name, text):
    head, body = text.split("\n\n")
    facts = dict(line.split(": ") for line in head.splitlines())
    if "title" not in facts:
        raise ValueError(f"{name}: no title")
    return facts, body
```
:::

## The whole program

Here are three pages to begin with. On your own computer, you put them in a folder `pages`.

```given pages/making-tea.txt "The first page"
title: Making tea
date: 2027-01-05

Good tea needs **time**. You need:

- fresh water
- a [warm pot](the-pot)

## How long?

Green tea: 2 minutes. Black tea: `3 < time < 5` minutes.
```

```given pages/the-pot.txt "The second page"
title: The pot
date: 2027-01-12

First fill it with *hot* water, and pour that away. Then [make your tea](making-tea).
```

```given pages/cakes.txt "The third page"
title: Tea & cake
date: 2027-02-01

There's a [recipe](grandmas-recipe) from my grandmother.
```

```python "make_site.py"
import re
import shutil
from html import escape
from pathlib import Path

FRAME = """<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>{title}</title><link rel="stylesheet" href="style.css"></head>
<body>
<nav><a href="index.html">The tea blog</a></nav>
<h1>{title}</h1>
{content}
</body>
</html>
"""
STYLE = "body { font: 1.1rem/1.6 system-ui; max-width: 38rem; margin: 2rem auto; padding: 0 1rem }\n"


def inline(text, page_address):
    parts = re.split(r"`([^`]+)`", text)
    for number, part in enumerate(parts):
        part = escape(part, quote=False)
        if number % 2:
            part = f"<code>{part}</code>"
        else:
            part = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", part)
            part = re.sub(r"\*(.+?)\*", r"<em>\1</em>", part)
            part = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lambda m: f'<a href="{escape(page_address(m[2]))}">{m[1]}</a>', part)
        parts[number] = part
    return "".join(parts)


def to_html(text, page_address):
    result = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = [line.strip() for line in block.splitlines()]
        marks, _, rest = block.partition(" ")
        if marks in ("#", "##", "###"):
            result.append(f"<h{len(marks)}>{inline(rest, page_address)}</h{len(marks)}>")
        elif lines and all(line.startswith("- ") for line in lines):
            result += ["<ul>", *(f"<li>{inline(line[2:], page_address)}</li>" for line in lines), "</ul>"]
        elif lines:
            result.append(f"<p>{inline(' '.join(lines), page_address)}</p>")
    return "\n".join(result)


def split_page(name, text):
    head, _, body = text.strip().partition("\n\n")
    facts = {}
    for line in head.splitlines():
        key, colon, value = line.partition(":")
        if not colon:
            raise ValueError(f"{name}: strange line: {line}")
        facts[key.strip()] = value.strip()
    for needed in ("title", "date"):
        if not facts.get(needed):
            raise ValueError(f"{name}: no {needed}")
    return facts, body.strip()


def make_site(source, target):
    """Makes all the pages new. Returns a list of links that lead nowhere."""
    pages = {path.stem: split_page(path.name, path.read_text(encoding="utf-8")) for path in sorted(source.glob("*.txt"))}
    broken = []
    if target.exists():
        shutil.rmtree(target)
    target.mkdir()
    (target / "style.css").write_text(STYLE, encoding="utf-8")

    for name, (facts, body) in pages.items():
        def page_address(link):
            """[text](the-pot) leads to a page of this site. With a / or a : it's another address."""
            if re.search(r"[/:]", link):
                return link
            if link not in pages:
                broken.append(f"{name}: {link}")
            return f"{link}.html"

        content = f'<p><time>{facts["date"]}</time></p>\n{to_html(body, page_address)}'
        (target / f"{name}.html").write_text(FRAME.format(title=escape(facts["title"]), content=content), encoding="utf-8")

    newest_first = sorted(pages.items(), key=lambda item: item[1][0]["date"], reverse=True)
    links = "\n".join(f'<li><a href="{name}.html">{escape(facts["title"])}</a>, {facts["date"]}</li>' for name, (facts, body) in newest_first)
    (target / "index.html").write_text(FRAME.format(title="The tea blog", content=f"<ul>\n{links}\n</ul>"), encoding="utf-8")
    return broken


broken = make_site(Path("pages"), Path("site"))
print("made:", *sorted(path.name for path in Path("site").iterdir()))
print("links that lead nowhere:", *broken)
print()
print(Path("site/index.html").read_text(encoding="utf-8"))
print(*Path("site/making-tea.html").read_text(encoding="utf-8").splitlines()[5:-2], sep="\n")
```
```output
made: cakes.html index.html making-tea.html style.css the-pot.html
links that lead nowhere: cakes: grandmas-recipe

<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>The tea blog</title><link rel="stylesheet" href="style.css"></head>
<body>
<nav><a href="index.html">The tea blog</a></nav>
<h1>The tea blog</h1>
<ul>
<li><a href="cakes.html">Tea &amp; cake</a>, 2027-02-01</li>
<li><a href="the-pot.html">The pot</a>, 2027-01-12</li>
<li><a href="making-tea.html">Making tea</a>, 2027-01-05</li>
</ul>
</body>
</html>

<h1>Making tea</h1>
<p><time>2027-01-05</time></p>
<p>Good tea needs <strong>time</strong>. You need:</p>
<ul>
<li>fresh water</li>
<li>a <a href="the-pot.html">warm pot</a></li>
</ul>
<h2>How long?</h2>
<p>Green tea: 2 minutes. Black tea: <code>3 &lt; time &lt; 5</code> minutes.</p>
```

- Each time, the whole folder `site` is made again. That sounds wasteful, but it's fast, and a page that you've deleted really disappears. So never put anything in `site` by hand.
- The program also finds the link to a recipe that doesn't exist. A machine that checks everything each time is worth more than one that makes nice pages.
- To look at it: `python -m http.server --directory site`, and then open `http://localhost:8000`. To put it online, see [[10.15|lesson 10.15]].

## Go further

- Add tags, with a page for each tag, and pictures.
- Pieces of code between three backticks, in colour. The package `pygments` does the colours.
- An RSS feed: a file `feed.xml` with the ten newest pages.
- Take the package `markdown` instead of your own `to_html`. What do you win, and what do you lose?
- Only make pages again if the text has changed. Is it worth it?
