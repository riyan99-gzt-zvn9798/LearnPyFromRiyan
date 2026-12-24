"""Runs every program on the site and checks every page. Run from the project root:

    python tools/site/check.py          build, run all code, check links inside the site
    python tools/site/check.py --web    also open every link to another website

What must hold:
- each example prints exactly the output shown on the page
- each exercise solution passes its own checks; the starter code and every
  answer listed as "wrong" fail at least one
- each program meant for your own computer gives the output shown, and so does
  each line typed in a terminal
- each result in a table of values is what Python works out
- each quiz program prints the answer marked right, and no other answer
- each lesson has the parts the brief asks for
- each link and #anchor inside the site leads somewhere
"""
import base64
import concurrent.futures
import contextlib
import html.parser
import io
import itertools
import json
import os
import pathlib
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import urllib.request

import build
import projects
import window
from pages import ROOT, load_all

from runner import harness

NEEDED = ["What it is and when to use it", "The syntax", "Examples", "Common mistakes", "Exercises", "Quiz"]
IN_A_GUIDE = ["What it is and when to use it", "Set it up", "Examples", "Exercises", "Where to go next"]
IN_A_PROJECT = ["What you'll make", "Step by step", "The whole program", "Go further"]


def shown(printed, error):
    return printed + ("\n" if printed and error and not printed.endswith("\n") else "") + error


def put_files(page, folder):
    for name, text in page.given.items():
        path = pathlib.Path(folder, name)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


# What someone sets on their server, for the pages that say so.
LIVE = {"SECRET_KEY": "8jN2vQx5Lr0TzWc7KpY3mB9sHd6FgA1uEo4iRtVnXqZbCkSyMw", "HOSTS": "club.example.com"}


def run_file(folder, *command, typed=""):
    """Run python with these words after it, as in a terminal."""
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHON_COLORS": "0", "COLUMNS": "80", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUNBUFFERED": "1",
           "PYTHONWARNINGS": "ignore::UserWarning:pyramid.asset", **LIVE}      # the page says that Pyramid gives this warning
    done = subprocess.run([sys.executable, *command], cwd=folder, input=typed.encode(), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=60, env=env)
    text = re.sub(r"\r*\n", "\n", done.stdout.decode("utf-8")).replace(str(pathlib.Path(folder).resolve()) + os.sep, "").replace(str(folder) + os.sep, "").replace("\\migrations\\", "/migrations/")
    return re.sub(r'File "[^"]*"', lambda m: m[0].replace("\\", "/"), text)


def steady(text):
    """pytest says how long it took, and that's never the same twice. On Windows, its lines are one sign shorter."""
    return re.sub(r"([=_])\1{3,}", r"\1\1\1", re.sub(r"\bin \d+\.\d+s\b", "in 0.01s", text))


def same(shown, real):
    """Compare an answer with what's on the page, where a line of ... stands for any lines."""
    parts = re.split(r"^\.\.\.\n?", shown.rstrip("\n") + "\n", flags=re.M)
    return re.fullmatch(".*".join(re.escape(p) for p in parts), real.rstrip("\n") + "\n", re.S)


DJANGO_SHELL = """
import contextlib, io, json, os, re, sys, traceback
sys.path.insert(0, "")
os.environ["DJANGO_SETTINGS_MODULE"] = re.search(r"'([a-z]+\\.settings)'", open("manage.py").read())[1]
import django; django.setup()
from django.apps import apps
space, seen = {m.__name__: m for m in apps.get_models()}, []
for typed in json.loads(sys.stdin.read()):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        try:
            exec(compile(typed + "\\n", "<python-input>", "single"), space)
        except Exception as problem:
            print("Traceback (most recent call last):\\n..." + "\\n" + traceback.format_exception_only(problem)[-1], end="")
    seen.append(out.getvalue())
print(json.dumps(seen))
"""


def answers(folder, text):
    """Type each line of a terminal. $ runs a command, >>> runs Python. Gives (prompt, typed, answer on the page, real answer)."""
    rows, space = [], {"__name__": "__main__"}
    for line in text.split("\n"):
        if typed := re.match(r"(\$|>>>)(?: (.*))?$", line):
            rows.append([typed[1], typed[2] or "", []])
        elif line.startswith("... ") and rows[-1][0] == ">>>":
            rows[-1][1] += "\n" + line[4:]
        elif line == "..." and rows[-1][0] == ">>>" and not rows[-1][2]:
            rows[-1][1] += "\n"
        else:
            rows[-1][2].append(line)
    shell = []                      # what each line in Django's own shell answers
    for i, (prompt, typed, answer) in enumerate(rows):
        words = shlex.split(typed) if prompt == "$" else []
        if typed == "python manage.py shell":
            lines = [t for _, t, _ in itertools.takewhile(lambda row: row[0] == ">>>", rows[i + 1:])]
            shell = json.loads(run_file(folder, "-c", DJANGO_SHELL, typed=json.dumps(lines)).splitlines()[-1])
            got = answer = ""
        elif prompt == ">>>" and shell:
            got = shell.pop(0)
        elif prompt == ">>>":
            got = ""
            if typed not in ("", "exit"):
                seen = io.StringIO()
                with contextlib.redirect_stdout(seen):
                    exec(compile(typed + "\n", "<python-input>", "single"), space)
                got = seen.getvalue()
        elif typed == "python --version":
            got, answer = "Python 3.14", [re.sub(r"(3\.14)\.\d+$", r"\1", a) for a in answer]
        elif words[:1] == ["python"] and len(words) > 1 and words[1:3] not in (["-m", "venv"], ["-m", "pip"]):
            got = run_file(folder, *words[1:])
        elif words[:1] == ["cd"] or typed in ("python", ""):
            got = ""
        else:
            got = None
        yield prompt, typed, answer, got


def check_terminal(folder, text):
    count, bad = 0, []
    for _, typed, answer, got in answers(folder, text):
        count += 1
        if got is None:
            bad.append(f"check.py doesn't know how to check the command {typed!r}")
        elif typed not in (">>>", "exit") and not same(steady("\n".join(answer)), steady(got)):
            bad.append(f"terminal line {typed!r} answered:\n{got}")
    return count, bad


def check_project(page):
    """Build the project of the page in a new folder, step by step, and run its commands on the way."""
    count, bad = 0, []
    if not page.project:
        return count, bad
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        projects.start(page, folder)
        for kind, name, *rest in page.project:
            if kind == "terminal":
                ran, wrong = check_terminal(folder, rest[0])
                count, bad = count + ran, bad + wrong
            elif wrong := projects.put(folder, name, *rest):
                bad.append(wrong)
        if names := projects.different(page, folder):
            bad.append(f"the download isn't up to date (run tools/site/projects.py {page.path.name}): {', '.join(names)}")
    return count, bad


def check_web_terminal(page):
    """Commands that install things. They really run, one after the other, in a new folder."""
    bad, bin_folder = [], None
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHON_COLORS": "0", "PIP_DISABLE_PIP_VERSION_CHECK": "1", "PIP_NO_INPUT": "1"}
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        put_files(page, folder)
        for title, text in page.web_terminals:
            for part in re.split(r"^\$ ", text, flags=re.M)[1:]:
                typed, _, answer = part.partition("\n")
                if typed.endswith("activate"):
                    bin_folder = pathlib.Path(folder, ".venv", "Scripts" if os.name == "nt" else "bin")
                    env["PATH"] = str(bin_folder) + os.pathsep + env["PATH"]
                    continue
                words = shlex.split(typed)
                words[0] = shutil.which(words[0], path=env["PATH"]) or words[0]
                done = subprocess.run(words, cwd=folder, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", timeout=600)
                wanted = ".*".join(re.escape(p) for p in answer.rstrip("\n").split("..."))
                if not re.fullmatch(wanted, done.stdout.rstrip("\n"), re.S):
                    bad.append(f"{page.path.name}: {typed!r} answered:\n{done.stdout}")
    return bad


def check_values(setup, rows):
    with harness._folder():
        return work_out(setup, rows)


def work_out(setup, rows):
    space, bad = {}, []
    exec(setup, space)
    for expression, result, *_ in rows:
        try:
            got = repr(eval(expression, space))
        except Exception as problem:
            got = type(problem).__name__
        if got != result:
            bad.append(f"table says {expression} gives {result}, but it gives {got}")
    return len(rows), bad


def check_charts(saved, made):
    """Compare the pictures on the page with those of a new run. Tiny differences don't matter."""
    if len(saved) != len(made):
        return [f"shows {len(made)} charts, but the page has {len(saved)}. Run fill.py"]
    from PIL import Image, ImageChops
    bad = []
    for path, picture in zip(saved, made):
        old, new = (Image.open(io.BytesIO(data)).convert("L") for data in (path.read_bytes(), base64.b64decode(picture)))
        # Letters are drawn a little differently on each system, so only the larger shapes are compared.
        if max(abs(old.width - new.width), abs(old.height - new.height)) > 12:
            bad.append(f"{path.name} has another size now: {new.size} instead of {old.size}")
            continue
        old, new = (im.resize((80, 60), Image.Resampling.BOX) for im in (old, new))
        off = sum(v * n for v, n in enumerate(ImageChops.difference(old, new).histogram())) / 4800
        if off > 6:
            bad.append(f"{path.name} looks different now ({off:.1f})")
    return bad


def check_code(key):
    """All the code on one page. Returns (number of programs run, problems)."""
    page = next(p for p in load_all() if p.key == key)
    ran, bad = 0, []
    harness.provide(json.dumps(page.given))
    for box in page.codes:
        ran += 1
        _, printed, error = harness.run(box.code, box.typed)
        if steady(shown(printed, error)).rstrip("\n") != steady(box.output).rstrip("\n"):
            bad.append(f"example {box.title!r} printed:\n{shown(printed, error)}")
        bad += [f"example {box.title!r}: {p}" for p in check_charts(page.charts_of(ran), harness.charts)]
        if error and box.mark != "wrong":
            bad.append(f"example {box.title!r} stops with an error but isn't marked wrong")
    with tempfile.TemporaryDirectory() as folder:
        put_files(page, folder)
        for file in page.files:
            ran += 1
            pathlib.Path(folder, file.name).parent.mkdir(parents=True, exist_ok=True)
            pathlib.Path(folder, file.name).write_text(file.code + "\n", encoding="utf-8")
            got = run_file(folder, file.name, typed=file.typed)
            if steady(got).rstrip("\n") != steady(file.output).rstrip("\n"):
                bad.append(f"{file.name} printed:\n{got}")
        for box in page.windows:
            ran += 1
            got = window.run_block(box.code, box.steps, page.given)
            if got.rstrip("\n") != box.output.rstrip("\n"):
                bad.append(f"window {box.name} gave:\n{got}")
        for _, text in page.terminals:
            count, wrong = check_terminal(folder, text)
            ran, bad = ran + count, bad + wrong
    if page.project:
        count, wrong = check_project(page)
        ran, bad = ran + count, bad + wrong
    for setup, rows in page.values:
        count, wrong = check_values(setup, rows)
        ran, bad = ran + count, bad + wrong
    for ex in page.exercises:
        def passes(code):
            nonlocal ran
            ran += 1
            error, results = harness.check(code, ex.tests, ex.typed)
            return not error and results and all(r[1] for r in results), error or [r for r in results if not r[1]]
        good, why = passes(ex.solution)
        if not good:
            bad.append(f"exercise {ex.key}: the solution fails: {why}")
        for name, code in [("starter", ex.starter)] + [("wrong answer", c) for c in ex.wrong]:
            if passes(code)[0]:
                bad.append(f"exercise {ex.key}: the {name} passes, so the checks are too weak:\n{code}")
    for q in page.questions:
        if not q.code:
            continue
        ran += 1
        _, printed, error = harness.run(q.code)
        for right, text, _ in q.answers:
            text = text.replace("` and then `", "\n")          # two lines of output, written as `A` and then `B`
            if (text.strip("`").strip() == shown(printed, error).strip()) != right:
                bad.append(f"quiz {q.text!r}: printed {printed!r}, but {text} is marked {'right' if right else 'wrong'}")
    return ran, bad


def check_parts(page):
    if page.kind != "lesson":
        return [] if page.codes or page.values or page.files or page.project else ["has no example"]
    heads = [h for _, h in page.headings]
    module = build.module_of(page)
    bad = [f"has no section called {n!r}" for n in {11: IN_A_GUIDE, 12: IN_A_PROJECT}.get(module, NEEDED) if n not in heads]
    good = [c for c in page.codes if c.place != "Common mistakes"]
    good += page.files + page.windows + page.terminals + page.web_terminals + page.project
    wanted, least, questions = {11: (2, 1, 0), 12: (1, 2, 0)}.get(module, (3, 3, 3))
    if len(good) < wanted:
        bad.append(f"has {len(good)} examples, needs {wanted}")
    if not least <= len(page.exercises) <= 6:
        bad.append(f"has {len(page.exercises)} exercises, needs {least} or more")
    if len(page.questions) < questions:
        bad.append(f"needs at least {questions} quiz questions")
    if not page.sources:
        bad.append("has no sources")
    return bad


def check_sources(page):
    notes = {line.split("|")[0]: line.split("|")[5] for line in
             (ROOT / "tools/sources/notes.txt").read_text(encoding="utf-8").splitlines() if line and line[0] != "#"}
    return [f"credits {s[0]}, which was {'skipped' if notes.get(s[0]) == 'K' else 'not opened'}"
            for s in page.sources if notes.get(s[0]) not in ("R", "S")]


class Links(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.links = [], []

    def handle_starttag(self, tag, attributes):
        a = dict(attributes)
        if "id" in a:
            self.ids.append(a["id"])
        for name in ("href", "src"):
            if a.get(name) and not a[name].startswith("data:"):
                self.links.append(a[name])


def check_links(out):
    pages, outside, bad = {}, set(), []
    for path in out.rglob("*.html"):
        found = Links()
        found.feed(path.read_text(encoding="utf-8"))
        pages[path.resolve()] = found
        if twice := {i for i in found.ids if found.ids.count(i) > 1}:
            bad.append(f"{path.name}: ids used twice: {twice}")
    for path, found in pages.items():
        for link in found.links:
            if re.match(r"https?:", link):
                outside.add(link)
                continue
            file, _, anchor = link.partition("#")
            target = (path.parent / file).resolve() if file else path
            if not target.is_file():
                bad.append(f"{path.name}: broken link {link}")
            elif anchor and anchor not in pages[target].ids:
                bad.append(f"{path.name}: no such place on the page: {link}")
    index = json.loads((out / "search-index.js").read_text(encoding="utf-8").split(" = ", 1)[1].rstrip(";\n"))
    for entry in index:
        file, _, anchor = entry["u"].partition("#")
        target = (out / file).resolve()
        if target not in pages or anchor and anchor not in pages[target].ids:
            bad.append(f"search leads nowhere: {entry['u']}")
    return len(pages), sum(len(p.links) for p in pages.values()), outside, bad


def check_web(link):
    address, _, anchor = link.partition("#")
    try:
        request = urllib.request.Request(address, headers={"User-Agent": "Mozilla/5.0 (link check)"})
        with urllib.request.urlopen(request, timeout=30) as reply:
            text = reply.read().decode("utf-8", "replace")
        if anchor and not re.search(rf'(id|name)="?{re.escape(anchor)}["\s>]', text):
            return f"{link}: the page opens, but has no #{anchor}"
    except Exception as problem:
        return f"{link}: {problem}"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    pages, bad = build.build(), []
    only = {a[7:] for a in sys.argv if a.startswith("--only=")}       # one page, module or kind: only its programs are run
    chosen = [p for p in pages if not only or p.key in only or p.key.split(".")[0] in only or p.kind in only]
    with concurrent.futures.ProcessPoolExecutor(8) as pool:
        total = 0
        for page, (ran, problems) in zip(chosen, pool.map(check_code, [p.key for p in chosen])):
            total += ran
            bad += [f"{page.path.name}: {p}" for p in problems + check_parts(page) + check_sources(page)]
    _, printed, _ = harness.run(build.HOME_CODE)
    if printed != build.HOME_OUTPUT:
        bad.append(f"home page example printed:\n{printed}")
    count, links, outside, broken = check_links(build.OUT)
    bad += broken
    print(f"{total + 1} programs and results checked, {count} pages and {links} links followed, "
          f"{sum(len(p.exercises) for p in pages)} exercises, {sum(len(p.questions) for p in pages)} quiz questions, "
          f"{sum(len(p.steps) for page in pages for p in page.visuals)} visual steps")
    if "--web" in sys.argv:
        with concurrent.futures.ThreadPoolExecutor(8) as pool:
            for problems in pool.map(check_web_terminal, [p for p in pages if p.web_terminals]):
                bad += problems
            bad += [r for r in pool.map(check_web, sorted(outside)) if r]
        print(f"{len(outside)} links to other websites opened, and the commands that install things have run")
    print("\n".join(["PROBLEMS:"] + bad) if bad else "No problems found")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
