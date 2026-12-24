"""Builds the website: content/ and site/ go in, docs/ comes out.

Run from the project root:  python tools/site/build.py
GitHub Pages can serve the docs/ folder as it is.
"""
import itertools
import json
import pathlib
import sys

from pages import ROOT, Code, Renderer, esc, for_script, load_all, paper, png_size

SITE, OUT = ROOT / "site", ROOT / "docs"
NAME = "LearnFromRiyan"
MODULES = {
    1: "Basics", 2: "Control flow and functions", 3: "Data structures and comprehensions",
    4: "Files, errors, modules and packages", 5: "Object-oriented Python", 6: "Advanced Python",
    7: "Standard library, testing and clean code", 8: "Algorithms and data structures",
    9: "Data, charts, machine learning and language", 10: "Web development",
    11: "Specialist guides", 12: "Projects",
}
ABOUT = {           # one sentence on each module's card
    1: "Print, store values, do sums and work with text.",
    2: "Make decisions, repeat steps, and write functions of your own.",
    3: "Keep many values together in lists, dictionaries and sets.",
    4: "Read and save files, deal with errors, and split a program into parts.",
    5: "Make your own types of object with classes.",
    6: "Iterators, generators, decorators and type hints: how Python works underneath.",
    7: "Use what comes with Python, and test your code so that you can trust it.",
    8: "Search, sort and count steps, and see why some programs are quick.",
    9: "Turn tables of numbers into answers, charts and predictions.",
    10: "Build websites and APIs with Flask, FastAPI and Django.",
    11: "Games, desktop windows, images, sound, maps, biology and more.",
    12: "Complete programs, from a guessing game to a library with a website.",
}
SAMPLES = {         # what each card shows: a program (page, box) or a picture (page, file, what it shows)
    1: ("1.4", 1), 2: ("2.4", 4), 3: ("3.6", 1), 4: ("4.1", 2), 5: ("5.4", 1), 6: ("6.3", 2), 7: ("7.3", 1), 8: ("8.10", 1),
    9: ("9.10", "charts/9-10-charts-with-matplotlib-2-1.png", "Bar chart made in this lesson: tea sold 420 times in June, pie 260, cake 180 and juice 90."),
    10: ("10.12", "images/django-admin.png", "The admin site that Django makes by itself."),
    11: ("11.12", "images/gpu-mandelbrot.png", "The Mandelbrot set: a black heart shape with a glowing, branching edge."),
    12: ("12.13", "charts/12-13-sales-report-1-1.png", "Two charts from a sales report: sales per week for four products, and the average for each day, highest on Saturday."),
}
LOOKS = {"emerald": "Emerald", "gold": "Black and gold", "frost": "Frosted glass"}
HOME_CODE = '''steps = ["read a little", "run the code", "change it"]

for number, step in enumerate(steps, start=1):
    print(f"{number}. {step}")
'''.rstrip()
HOME_OUTPUT = "1. read a little\n2. run the code\n3. change it\n"
ICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='5' fill='%230b6238'/%3E"
        "%3Cpath d='M9 8h14M9 16h14M9 24h9' stroke='%23fff' stroke-width='4'/%3E%3C/svg%3E")


def module_of(page):
    return int(page.key.split(".")[0])


def side(pages, root, current=None):
    """The menu. Only finished pages exist in content/, so only they appear.

    Every group is a <details> element, so it folds without any script.
    """
    out = []

    def group(name, title, items, holds_current):
        out.append(f'<details class="group" data-group="{name}"{" open" if holds_current else ""}>'
                   f'<summary>{title}<span class="tally"></span></summary><ul>{"".join(items)}</ul></details>')

    def link(p, text):
        here = p is current
        inside = "<ul>" + "".join(f'<li><a href="#{a}">{esc(t)}</a></li>' for a, t in p.headings) + "</ul>" if here and p.headings else ""
        lesson = f' data-lesson="{p.key}"' if p.kind == "lesson" else ""
        return f'<li><a href="{root}{p.url}"{lesson}{" aria-current=page" if here else ""}>{text}</a>{inside}</li>'

    for number, some in itertools.groupby([p for p in pages if p.kind == "lesson"], module_of):
        some = list(some)
        first = current is None and not out         # on the home page the first module is open
        group(f"module-{number}", f"{number}. {MODULES[number]}", [link(p, f'{p.key} {esc(p.meta["title"])}') for p in some], current in some or first)
    recipes = sorted((p for p in pages if p.kind == "how-to"), key=lambda p: short(p).lower())
    if recipes:
        group("how-to", "How do I…", [link(p, esc(short(p))) for p in recipes], current in recipes)
    tables = [p for p in pages if p.kind == "syntax"]
    if tables:
        group("syntax", "Syntax reference", [link(p, esc(p.meta["title"])) for p in tables], current in tables)
    here = " aria-current=page" if current == "progress" else ""
    out.append(f'<a class="single" href="{root}progress.html"{here}>Your progress</a>')
    return "".join(out)


def short(page):
    """"How do I copy a list?" becomes "copy a list?" under a "How do I…" heading."""
    return page.meta["title"].removeprefix("How do I ")


def summary(page):
    """The one-sentence summary as HTML. It may hold `code`."""
    return Renderer(None, {}).inline(page.meta["summary"])


# Runs before anything is drawn, so that the right look is there from the start.
# Emerald is the dark look and frosted glass the light one, for people who chose "dark" or "light" before there were three.
# The splash plays once per visit. A visit ends after 30 minutes without opening or leaving a page.
START = """(function (page) {
  function saved(key) { try { return localStorage.getItem(key); } catch (e) { return null; } }
  function prefers(what) { return matchMedia("(prefers-" + what + ")").matches; }
  var themes = { emerald: "dark", gold: "dark", frost: "light" }, look = saved("pylearner-theme");
  look = { dark: "emerald", light: "frost" }[look] || look;
  if (!themes.hasOwnProperty(look)) look = prefers("color-scheme: dark") ? "emerald" : "frost";
  page.look = look; page.theme = themes[look];
  if (saved("pylearner-menu") === "closed") page.menu = "closed";
  try {
    var seen = +localStorage.getItem("pylearner-seen");
    localStorage.setItem("pylearner-seen", Date.now());
    if (Date.now() - seen > 1800000 && !prefers("reduced-motion: reduce")) page.splash = "on";
  } catch (e) { /* without a memory it would play on every page */ }
})(document.documentElement.dataset);"""
HALF = f'<div class="half"><b><span>{NAME}</span>%s</b></div>'
STRIPS = [f'<i style="--n:{n};top:{n * 16.6:.1f}%"></i>' for n in range(6)]
SPLASH = f'<div class="splash" aria-hidden="true">{HALF % "".join(STRIPS[:3])}{HALF % "".join(STRIPS[3:])}</div>'
HEADLINES = "https://cdn.jsdelivr.net/npm/@fontsource/marcellus@5.3.1/files/marcellus-latin-400-normal.woff2"


def frame(title, about, body, pages, root="", current=None, attributes="", kind="", scripts=(), behind=""):
    tags = "".join(f'<script src="{root}{name}" defer></script>' for name in ("app.js", *scripts, "motion.js"))
    looks = "".join(f'<button type="button" data-look="{look}" aria-pressed="false"><i class="swatch" aria-hidden="true"></i>{name}</button>' for look, name in LOOKS.items())
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(about.replace("`", ""))}">
<link rel="icon" href="{ICON}">
<link rel="preload" href="{HEADLINES}" as="font" type="font/woff2" crossorigin>
<style>@view-transition {{ navigation: auto; }}</style>
<script>{START}</script>
<link rel="stylesheet" href="{root}style.css">
{tags}
</head>
<body data-root="{root}" data-kind="{kind}"{attributes}>
<a class="skip" href="#main">Skip to the page</a>
{SPLASH}
<div class="glow" aria-hidden="true"><i></i><i></i><i></i></div>{behind}
<header class="top">
<button type="button" id="menu" aria-expanded="false" aria-controls="side"><span class="bars" aria-hidden="true"></span><span class="word">Menu</span></button>
<a class="brand" href="{root}index.html">{NAME}</a>
<button type="button" class="open-search">Search</button>
<div class="themes"><button type="button" id="theme" aria-expanded="false" aria-controls="theme-list">Theme</button>
<div id="theme-list" role="group" aria-label="Theme" hidden>{looks}</div></div>
</header>
<div class="shell">
<nav id="side" aria-label="Course">{side(pages, root, current)}</nav>
<main id="main" class="{kind}">
{body}
</main>
</div>
<p id="editor-help" hidden>Press Control and Enter to run. To leave the code box, press Escape and then Tab.</p>
<dialog id="search" aria-label="Search">
<form><label for="search-field">Search the site<input id="search-field" type="search" autocomplete="off"></label><button type="button" class="plain" id="search-close">Close</button></form>
<p id="search-note" role="status"></p><ul id="search-results"></ul>
</dialog>
</body>
</html>
"""


def lesson_page(page, pages):
    root, known = "../", {p.key: p for p in pages}
    lessons = [p for p in pages if p.kind == "lesson"]
    out = [f"<h1>{esc(page.meta['title'])}</h1>", f'<p class="lead">{summary(page)}</p>']
    if page.kind == "lesson":
        word = {11: "Guide", 12: "Project"}.get(module_of(page), "Lesson")
        out.append(f'<p class="facts">{word} {page.key}, in {esc(MODULES[module_of(page)])}.')
        if page.meta.get("before"):
            out.append(f" You should already know {esc(page.meta['before'])}.")
        out.append("</p>")
    out.append(page.body)
    related = [known[k.strip()] for k in page.meta.get("related", "").split(",") if k.strip() in known]
    page.pending |= {k.strip() for k in page.meta.get("related", "").split(",") if k.strip() and k.strip() not in known}
    if related:
        out.append('<h2 id="related">Related pages</h2><ul class="entry">')
        out += [f'<li><a href="{root}{p.url}">{esc(p.meta["title"])}</a><span>{summary(p)}</span></li>' for p in related]
        out.append("</ul>")
    if page.sources:
        out.append('<h2 id="sources">Sources</h2><p>The explanations, examples and exercises here were written for this site. These are the books and pages they draw on, and all are free to read online.</p><ul>')
        out += [f'<li><a href="{esc(url)}">{esc(title)}</a> by {esc(who)}: {esc(part)}</li>' for _, title, who, part, url in page.sources]
        out.append("</ul>")
    if page.kind == "lesson":
        out.append(f'<div class="ending"><p id="finished" role="status"></p><button type="button" id="finish">Mark this {word.lower()} as finished</button>')
        at = lessons.index(page)
        links = [f'<a href="{root}{lessons[at - 1].url}">Previous: {esc(lessons[at - 1].meta["title"])}</a>'] if at else []
        links += [f'<a href="{root}{lessons[at + 1].url}">Next: {esc(lessons[at + 1].meta["title"])}</a>'] if at + 1 < len(lessons) else []
        out.append((f'<nav class="pager" aria-label="Lessons">{"".join(links)}</nav>' if links else "") + "</div>")
    attributes = f' data-key="{page.key}" data-url="{page.url}"'
    if page.kind == "lesson":
        attributes += f' data-exercises="{len(page.exercises)}" data-questions="{len(page.questions)}" data-word="{word.lower()}"'
    scripts = (["python.js", "code.js"] if page.codes or page.exercises or page.files or page.terminals else []) + (["visual.js"] if page.visuals else [])
    return frame(f"{page.meta['title']} | {NAME}", page.meta["summary"], "\n".join(out), pages, root, page, attributes, page.kind, scripts)


def entries(pages, root=""):
    return '<ul class="entry">' + "".join(
        f'<li><a href="{root}{p.url}"{f" data-lesson={p.key}" if p.kind == "lesson" else ""}>{esc(p.meta["title"])}</a><span>{summary(p)}</span></li>'
        for p in pages) + "</ul>"


def shelf(title, pages):
    """One foldable part of the home page."""
    return f'<details class="shelf glass"><summary><h3>{esc(title)}</h3><span>{len(pages)} pages</span></summary>{entries(pages)}</details>'


def sample(number, known):
    """A real program from the module with its real output, or a picture that one made."""
    key, what, *seen = SAMPLES[number]
    page = known[key]
    top = f'<figure class="sample"><figcaption>From <a href="{page.url}">{key} {esc(page.meta["title"])}</a></figcaption>'
    if seen:
        wide, high = png_size(ROOT / "content" / what)
        return f'{top}<img src="{what}" width="{wide}" height="{high}" alt="{esc(seen[0])}" loading="lazy"></figure>'
    code = page.codes[what - 1]
    return f'{top}<pre class="show"><code>{esc(code.code)}</code></pre>{paper(code.output)}</figure>'


def card(number, pages, known):
    word = {11: "guides", 12: "projects"}.get(number, "lessons")
    first = pages[0]
    return (f'<section class="card glass" style="--n:{number - 1}" aria-labelledby="module-{number}"><div><p class="number" aria-hidden="true">{number}</p>'
            f'<h3 id="module-{number}">{esc(MODULES[number])}</h3><p class="about">{esc(ABOUT[number])}</p>'
            f'<p class="many">{len(pages)} {word}<span class="far"></span></p>'
            f'<a class="button second" href="{first.url}">Start with {first.key}</a></div>{sample(number, known)}'
            f'<details><summary>All {len(pages)} {word}</summary>{entries(pages)}</details></section>')


def printout(pages):
    """What the ribbon on the home page is printed with: the output of programs from the lessons."""
    out = []
    for page in pages:
        for code in page.codes:
            lines = code.output.rstrip().split("\n")
            if not code.mark and 2 <= len(lines) <= 5 and all(line.isascii() and 0 < len(line) <= 34 for line in lines) and "Error" not in code.output:
                out.append([page.key, *lines])
                break
    return out[::max(1, len(out) // 26)][:26]


def home_page(pages):
    lessons = [p for p in pages if p.kind == "lesson"]
    recipes = sorted((p for p in pages if p.kind == "how-to"), key=lambda p: short(p).lower())
    tables = [p for p in pages if p.kind == "syntax"]
    known = {p.key: p for p in pages}
    modules = [(number, list(some)) for number, some in itertools.groupby(lessons, module_of)]
    out = ['<section class="hero"><h1>Learn Python by running it</h1>',
           '<p class="lead">Every example on this site is a real program. Change it, press Run, and see what Python prints.</p>',
           f'<div class="begin"><a class="button" href="{lessons[0].url}">Start with lesson {lessons[0].key}</a><p id="continue" hidden>Carry on with <a></a></p></div></section>',
           f'<section class="live glass">{Renderer(None, {}).code_box(Code("Try it now", HOME_CODE, HOME_OUTPUT), 1)}</section>',
           f'<p class="count-up">{len(lessons)} lessons, {len(recipes)} how-to answers and {sum(len(p.exercises) for p in pages)} exercises. The code runs in your browser, so you can start without installing anything.</p>',
           f'<h2 id="modules">{len(modules)} modules, from your first line to a finished project</h2>',
           f'<div class="stack">{"".join(card(number, some, known) for number, some in modules)}</div>',
           '<h2 id="more">Look something up</h2><div class="more">']
    if recipes:
        out.append(shelf("How-to answers", recipes))
    if tables:
        out.append(shelf("Syntax reference", tables))
    out.append("</div>")
    behind = f'\n<canvas class="ribbon" aria-hidden="true"></canvas>\n<script type="application/json" id="printout">{for_script(printout(lessons))}</script>'
    return frame(f"{NAME}: learn Python by running it", "Learn Python from zero to advanced with lessons you can run in your browser.",
                 "\n".join(out), pages, kind="home", scripts=("python.js", "code.js", "ribbon.js"), behind=behind)


def progress_page(pages):
    rows = "".join(
        f'<tr data-progress="{p.key}" data-exercises="{len(p.exercises)}" data-questions="{len(p.questions)}">'
        f'<td><a href="{p.url}">{esc(p.meta["title"])}</a></td><td></td><td></td><td></td></tr>'
        for p in pages if p.kind == "lesson")
    body = f"""<h1>Your progress</h1>
<p class="lead">Progress and exercise code are saved in this browser, on this device. To use them somewhere else, save a file here and load it there.</p>
<div class="table" tabindex="0" role="region" aria-label="Progress by lesson"><table><thead><tr><th scope="col">Lesson</th><th scope="col">Exercises</th><th scope="col">Quiz</th><th scope="col">Finished</th></tr></thead><tbody>{rows}</tbody></table></div>
<div class="page-tools"><button type="button" id="export">Save progress to a file</button><input type="file" id="import" accept=".json,application/json"><label class="button" for="import">Load progress from a file</label><button type="button" class="plain" id="erase">Erase progress</button></div>
<p id="progress-said" role="status"></p>"""
    return frame(f"Your progress | {NAME}", "See which lessons you have finished, and move your progress to another device.", body, pages, current="progress", kind="progress")


def build():
    pages = load_all()
    files = {"index.html": home_page(pages), "progress.html": progress_page(pages), ".nojekyll": ""}
    for page in pages:
        files[page.url] = lesson_page(page, pages)
    index = [{"t": p.meta["title"], "h": heading, "u": p.url + (f"#{anchor}" if anchor else ""), "x": " ".join(" ".join(text).split())}
             for p in pages for anchor, heading, text in p.sections]
    files["search-index.js"] = "window.SEARCH_INDEX = " + json.dumps(index, ensure_ascii=False, separators=(",", ":")) + ";\n"
    read = lambda name: (SITE / name).read_text(encoding="utf-8")
    files["python.js"] = (f"window.PYTHON_WORKER = {json.dumps(read('worker.js'))};\n"
                          f"window.PYTHON_HARNESS = {json.dumps(read('harness.py'))};\n")
    for name in ("style.css", "app.js", "code.js", "visual.js", "motion.js", "ribbon.js"):
        files[name] = read(name)
    for chart in (ROOT / "content/charts").glob("*.png"):
        files[f"charts/{chart.name}"] = chart.read_bytes()
    for folder, ending in (("images", "png"), ("files", "zip")):
        for path in (ROOT / "content" / folder).glob(f"*.{ending}"):
            files[f"{folder}/{path.name}"] = path.read_bytes()
    OUT.mkdir(exist_ok=True)
    old = {p.relative_to(OUT).as_posix() for p in OUT.rglob("*") if p.is_file()}
    listing = OUT / ".built"          # what the last build wrote, so only those files are ever removed
    ours = set(listing.read_text(encoding="utf-8").split("\n")) if listing.exists() else set()
    for name in sorted((old & ours) - files.keys() - {".built"}):
        (OUT / name).unlink()
    files[".built"] = "\n".join(sorted(files))
    for name, text in files.items():
        path = OUT / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(text, bytes):
            path.write_bytes(text)
        else:
            path.write_text(text, encoding="utf-8", newline="\n")
    return pages


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    pages = build()
    print(f"Built {len(pages) + 2} pages in {OUT.relative_to(ROOT)}/")
    for page in pages:
        if page.pending:
            print(f"  {page.path.name}: not linked yet, because these pages aren't written: {', '.join(sorted(page.pending))}")
