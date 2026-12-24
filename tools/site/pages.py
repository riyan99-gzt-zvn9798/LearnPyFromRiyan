"""Reads the lesson files in content/ and turns them into HTML.

The file format is described in content/FORMAT.md. Anything the parser doesn't
recognise is an error, so a typing slip can't quietly drop part of a lesson.
"""
import dataclasses
import html
import json
import pathlib
import re

from pictures import record
from tracer import cuts, trace

ROOT = pathlib.Path(__file__).resolve().parents[2]
CONTENT = ROOT / "content"
esc = html.escape


class FormatError(Exception):
    pass


@dataclasses.dataclass
class Code:
    """A runnable box. mark is "", "wrong" or "fixed"."""
    title: str
    code: str
    output: str
    mark: str = ""
    typed: str = ""
    place: str = ""       # the ## section it is in


@dataclasses.dataclass
class File:
    """A program to run on your own computer, with the output it gives."""
    name: str
    title: str
    code: str
    output: str
    typed: str = ""


@dataclasses.dataclass
class Window:
    """A program that opens a window. tools/site/window.py runs it, with steps that do something in the window."""
    title: str
    name: str
    code: str
    steps: str
    picture: str
    output: str


@dataclasses.dataclass
class Exercise:
    key: str
    title: str
    task: str = ""        # HTML
    starter: str = ""
    solution: str = ""
    tests: str = ""
    typed: str = ""       # what the Input box holds at first
    why: str = ""         # HTML, shown with the solution
    wrong: list = dataclasses.field(default_factory=list)
    hints: list = dataclasses.field(default_factory=list)


@dataclasses.dataclass
class Question:
    text: str
    code: str
    answers: list         # [(is right, text, why)]


@dataclasses.dataclass
class Visual:
    title: str
    code: str
    captions: list
    steps: list


@dataclasses.dataclass
class Page:
    path: pathlib.Path
    kind: str             # "lesson", "how-to" or "syntax"
    meta: dict
    sources: list
    text: str
    url: str = ""
    key: str = ""         # "3.6" or "how-to/copy-a-list"
    body: str = ""
    headings: list = dataclasses.field(default_factory=list)   # [(id, text)]
    sections: list = dataclasses.field(default_factory=list)   # [(id, heading, plain text)] for search
    codes: list = dataclasses.field(default_factory=list)
    exercises: list = dataclasses.field(default_factory=list)
    questions: list = dataclasses.field(default_factory=list)
    visuals: list = dataclasses.field(default_factory=list)
    files: list = dataclasses.field(default_factory=list)
    windows: list = dataclasses.field(default_factory=list)
    given: dict = dataclasses.field(default_factory=dict)      # files that the code boxes find in their folder
    terminals: list = dataclasses.field(default_factory=list)  # [(title, text)]
    project: list = dataclasses.field(default_factory=list)    # files and terminals of a project, in the order of the page
    web_terminals: list = dataclasses.field(default_factory=list)  # the same, for commands that need the internet
    values: list = dataclasses.field(default_factory=list)     # [(setup code, [(expression, result, meaning)])]
    pending: set = dataclasses.field(default_factory=set)      # links to pages not written yet
    draft: bool = False                                        # downloads and pictures may still be missing

    def charts_of(self, number):
        """The pictures that code box `number` shows. fill.py saves them."""
        return sorted((CONTENT / "charts").glob(f"{self.path.stem}-{number}-*.png"))


def png_size(path):
    data = path.read_bytes()
    return int.from_bytes(data[16:20]), int.from_bytes(data[20:24])


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


GIVEN = re.compile(r"^```given (\S+)(?: from (\S+))?[^\n]*\n((?:(?!\n?```).)*)\n?```", re.S | re.M)


def given_files(text):
    """{name: content} of the given blocks. `from x` takes the file content/given/x.py, for files that several pages use."""
    files = {}
    for name, source, body in GIVEN.findall(text):
        files[name] = (CONTENT / "given" / f"{source}.py").read_text(encoding="utf-8") if source else body + "\n" if body else ""
    return files


def load(path, kind):
    raw = path.read_text(encoding="utf-8")
    head = re.match(r"---\n(.*?)\n---\n", raw, re.S)
    if not head:
        raise FormatError(f"{path.name}: must start with a --- block")
    meta, sources = {}, []
    for line in head[1].splitlines():
        name, _, value = line.partition(":")
        if name == "source":
            parts = [p.strip() for p in value.split("|")]
            if len(parts) != 5:
                raise FormatError(f"{path.name}: a source needs 5 parts: {line}")
            sources.append(parts)
        elif name in meta or not value.strip():
            raise FormatError(f"{path.name}: bad header line: {line}")
        else:
            meta[name] = value.strip()
    needed = {"title", "summary"} | ({"id"} if kind == "lesson" else set())
    if missing := needed - meta.keys():
        raise FormatError(f"{path.name}: missing {missing}")
    page = Page(path, kind, meta, sources, raw[head.end():])
    if kind == "lesson":
        slug = re.sub(r"^\d+-\d+-", "", path.stem)
        page.url, page.key = f"lessons/{slug}.html", meta["id"]
    else:
        slug = re.sub(r"^\d+-", "", path.stem)
        page.url, page.key = f"{kind}/{slug}.html", f"{kind}/{slug}"
    return page


def load_one(path):
    """One page on its own, perhaps not finished. Links to other pages stay plain text."""
    page = load(path, "lesson" if path.parent.name == "lessons" else path.parent.name)
    page.draft = True
    Renderer(page, {}).render()
    return page


def load_all():
    lessons = [load(p, "lesson") for p in sorted((CONTENT / "lessons").glob("*.md"))]
    lessons.sort(key=lambda p: [int(n) for n in p.key.split(".")])
    how_to = [load(p, "how-to") for p in sorted((CONTENT / "how-to").glob("*.md"))]
    pages = lessons + how_to + [load(p, "syntax") for p in sorted((CONTENT / "syntax").glob("*.md"))]
    known = {p.key: p for p in pages}
    if len(known) != len(pages):
        raise FormatError("two pages share an id")
    for page in pages:
        Renderer(page, known).render()
    return pages


class Renderer:
    def __init__(self, page, known):
        self.page, self.known = page, known
        self.root = "../"

    def fail(self, why):
        raise FormatError(f"{self.page.path.name}: {why}")

    # ----- text inside a line -------------------------------------------------

    def inline(self, text):
        kept = []

        def keep(piece):
            kept.append(piece)
            return f"\0{len(kept) - 1}\0"

        text = re.sub(r"`` (.+?) ``|`([^`]+)`", lambda m: keep(self.code(m[1] or m[2])), text)
        text = quotes(esc(text, quote=False))
        text = re.sub(r"\[\[([^\]|]+)\|([^\]]+)\]\]", lambda m: keep(self.link(m[1], self.styles(m[2]))), text)
        text = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", lambda m: keep(f'<a href="{esc(m[2])}">{self.styles(m[1])}</a>'), text)
        text = self.styles(text)
        while "\0" in text:
            text = re.sub("\0(\\d+)\0", lambda m: kept[int(m[1])], text)
        return text

    @staticmethod
    def code(text):
        short = ' class="short"' if len(text) <= 22 else ""   # short code never breaks across lines
        return f"<code{short}>{esc(text)}</code>"

    @staticmethod
    def styles(text):
        text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
        return re.sub(r"\*(\S(?:.*?\S)?)\*", r"<em>\1</em>", text)

    def link(self, key, text):
        """A link to another page, or plain text while that page isn't written."""
        if key in self.known:
            return f'<a href="{self.root}{self.known[key].url}">{text}</a>'
        self.page.pending.add(key)
        return text

    # ----- paragraphs, lists, tables ------------------------------------------

    def prose(self, lines):
        out, i = [], 0
        while i < len(lines):
            line = lines[i]
            if not line.strip():
                i += 1
                continue
            block = []
            if re.match(r"- |\d+\. ", line):
                tag = "ul" if line.startswith("- ") else "ol"
                mark = r"- " if tag == "ul" else r"\d+\. "
                while i < len(lines) and lines[i].strip():
                    if re.match(mark, lines[i]):
                        block.append(re.sub(f"^{mark}", "", lines[i]))
                    elif lines[i].startswith("  "):
                        block[-1] += " " + lines[i].strip()
                    else:
                        self.fail(f"bad list line: {lines[i]}")
                    i += 1
                out.append(f"<{tag}>" + "".join(f"<li>{self.inline(b)}</li>" for b in block) + f"</{tag}>")
            elif line.startswith("|"):
                while i < len(lines) and lines[i].startswith("|"):
                    cells = re.split(r"(?<!\\)\|", lines[i].strip().strip("|"))
                    block.append([c.strip().replace("\\|", "|") for c in cells])
                    i += 1
                if len(block) < 3 or not all(re.fullmatch(r"-+", c) for c in block[1]) or len({len(r) for r in block}) > 1:
                    self.fail(f"bad table near: {line}")
                heads = [self.inline(c) for c in block[0]]
                top = "".join(f'<th scope="col">{h}</th>' for h in heads)
                rows = "".join("<tr>" + "".join(f"<td>{self.inline(c)}</td>" for c in r) + "</tr>" for r in block[2:])
                out.append(f'<div class="table" tabindex="0" role="region" aria-label="Table"><table><thead><tr>{top}</tr></thead><tbody>{rows}</tbody></table></div>')
            elif line.startswith("> "):
                while i < len(lines) and lines[i].startswith(">"):
                    block.append(lines[i][1:].strip())
                    i += 1
                out.append(f'<p class="try">{self.inline(" ".join(block))}</p>')
            elif re.match(r"[#:`]", line) and not re.match(r"`[^`]", line):
                self.fail(f"unexpected line: {line}")
            else:
                while i < len(lines) and lines[i].strip() and not re.match(r"- |\d+\. |\||> |#|:::|```", lines[i]):
                    block.append(lines[i].strip())
                    i += 1
                out.append(f"<p>{self.inline(' '.join(block))}</p>")
        return "\n".join(out)

    # ----- whole page ----------------------------------------------------------

    def split(self, text):
        """Cut text into ("prose", lines), ("fence", info, body) and (":::", info, inner)."""
        parts, lines, i = [], text.split("\n"), 0

        def fence(i):
            for j in range(i + 1, len(lines)):
                if lines[j] == "```":
                    return ("fence", lines[i][3:].strip(), "\n".join(lines[i + 1:j])), j + 1
            self.fail(f"block never closed: {lines[i]}")

        while i < len(lines):
            line = lines[i]
            if line.startswith("```"):
                part, i = fence(i)
                parts.append(part)
            elif line.startswith("::: "):
                if ":::" not in lines[i + 1:]:
                    self.fail(f"block never closed: {line}")
                end = lines.index(":::", i + 1)
                parts.append((":::", line[4:].strip(), "\n".join(lines[i + 1:end])))
                i = end + 1
            else:
                if not parts or parts[-1][0] != "prose":
                    parts.append(("prose", []))
                parts[-1][1].append(line)
                i += 1
        return parts

    def render(self):
        page, out = self.page, []
        parts = self.split(page.text)
        section = ["", page.meta["title"], [page.meta["summary"].replace("`", "")]]
        page.sections.append(section)
        used_ids = set()
        i = 0
        while i < len(parts):
            part = parts[i]
            i += 1
            if part[0] == "prose":
                chunk = []
                for line in part[1] + ["## "]:
                    head = re.match(r"(##|###) (.*)", line)
                    if not head:
                        chunk.append(line)
                        continue
                    made = self.prose(chunk)
                    out.append(made)
                    section[2].append(plain(made))
                    chunk = []
                    if head[2]:
                        name, level = head[2], len(head[1])
                        anchor = slugify(re.sub(r"[`*]", "", name))
                        if anchor in used_ids:
                            self.fail(f"two headings called {name}")
                        used_ids.add(anchor)
                        out.append(f'<h{level} id="{anchor}">{self.inline(name)}</h{level}>')
                        shown = re.sub(r"[`*]", "", name)
                        if level == 2:
                            page.headings.append((anchor, shown))
                        section = [anchor, shown, []]
                        page.sections.append(section)
            elif part[0] == "fence":
                info, body = part[1], part[2]
                kind = info.split(" ")[0]
                title = (re.search(r'"(.+)"', info) or [None, ""])[1]
                if kind == "python":
                    extra = {}
                    while i < len(parts) and parts[i][0] == "fence" and parts[i][1] in ("output", "input"):
                        extra[parts[i][1]] = parts[i][2]
                        i += 1
                    if "output" not in extra or not title:
                        self.fail(f"a python block needs a title and an output block: {info}")
                    mark = next((w for w in ("wrong", "fixed") if f" {w}" in info.split('"')[0]), "")
                    box = Code(title, body, extra["output"], mark, extra.get("input", ""),
                               page.headings[-1][1] if page.headings else "")
                    page.codes.append(box)
                    out.append(self.code_box(box, len(page.codes)))
                    section[2].append(title + " " + body)
                elif kind == "local":
                    extra = {}
                    while i < len(parts) and parts[i][0] == "fence" and parts[i][1] in ("output", "input"):
                        extra[parts[i][1]] = parts[i][2]
                        i += 1
                    name = info.split('"')[0].split()[1:]
                    if "output" not in extra or not title or len(name) != 1:
                        self.fail(f"a local block needs a file name, a title and an output block: {info}")
                    file = File(name[0], title, body, extra["output"], extra.get("input", ""))
                    page.files.append(file)
                    out.append(self.file_box(file))
                    section[2].append(f"{title} {name[0]} {body}")
                elif kind == "window":
                    name, *picture = info.split('"')[0].split()[1:] or [""]
                    code, _, rest = body.partition("\n---\n")
                    steps, _, seen = rest.partition("\n---\n")
                    output = ""
                    if i < len(parts) and parts[i][0] == "fence" and parts[i][1] == "output":
                        output, i = parts[i][2], i + 1
                    if not title or not name.endswith(".py") or not steps.strip() or bool(picture) != bool(seen.strip()):
                        self.fail(f"a window block needs a file name, a title, steps, and with a picture also a description of it: {info}")
                    page.windows.append(Window(title, name, code, steps, picture[0] if picture else "", output))
                    out.append(self.file_box(File(name, title, code, output, "")))
                    if picture:
                        out.append(self.photo(picture[0], "", seen))
                    section[2].append(f"{title} {name} {code}")
                elif kind == "given":
                    name = info.split('"')[0].split()[1:]
                    if len(name) not in (1, 3) or not title:
                        self.fail(f"a given block needs a file name and a title: {info}")
                    if name[1:2] == ["from"]:
                        page.given |= given_files(f"```{info}\n```")
                        out.append(f'<details class="given"><summary>{self.inline(title)} <span class="mark name">{esc(name[0])}</span></summary>'
                                   f'<pre class="show"><code>{esc(page.given[name[0]].rstrip())}</code></pre></details>')
                        section[2].append(f"{title} {name[0]}")
                        continue
                    note = "" if page.given else '<p class="note">The code on this page finds this file in its folder. Every run starts with a fresh copy.</p>'
                    page.given[name[0]] = body + "\n" if body else ""
                    out.append(f'<figure class="still"><figcaption>{self.inline(title)}<span class="mark name">{esc(name[0])}</span></figcaption>'
                               f'<pre class="show{"" if name[0].endswith(".py") else " plain"}"><code>{esc(body) or " "}</code></pre></figure>{note}')
                    section[2].append(f"{title} {name[0]} {body}")
                elif kind == "project":
                    # A file of a project that grows on the page, together with ```terminal project blocks.
                    found = re.match(r'project (\S+)(?: (below|instead of) `(.+?)`)? "', info)
                    if not found or not title:
                        self.fail(f'write project path "Title", or project path below `a line` "Title": {info}')
                    name, how, line = found.groups()
                    page.project.append(("file", name, how, line, body))
                    where = f' <span class="where">{"Put this below the line with" if how == "below" else "This replaces"} <code>{esc(line)}</code>:</span>' if how else ""
                    out.append(f'<figure class="file"><figcaption>{self.inline(title)}<span class="mark name">{esc(name)}</span></figcaption>{where}'
                               f'<pre class="show{"" if name.endswith(".py") else " plain"}"><code>{esc(body)}</code></pre>'
                               f'<div class="actions"><button type="button" class="second copy">Copy the code</button><span class="state" role="status"></span></div></figure>')
                    section[2].append(f"{title} {name} {body}")
                elif kind == "download":
                    # The project of a lesson, as projects.py saved it.
                    name = info.split('"')[0].split()[1:]
                    packed = CONTENT / "files" / f"{name[0] if name else '?'}.zip"
                    if page.draft:
                        continue
                    if not packed.exists():
                        self.fail(f"there's no {packed.name} yet: run tools/site/projects.py for its page")
                    out.append(f'<p class="download"><a href="{self.root}files/{packed.name}" download>{self.inline(title)}</a> (zip file, {max(1, round(packed.stat().st_size / 1024))} KB). {self.inline(body)}</p>')
                elif kind == "image":
                    # A picture of something that can't run on the page. The text below the title says what's in it.
                    name = info.split('"')[0].split()[1:]
                    if not name or not title or not body.strip():
                        self.fail(f"an image block needs a file in content/images, a title and a description: {info}")
                    out.append(self.photo(name[0], title, body))
                    section[2].append(title)
                elif kind == "still":
                    if not title:
                        self.fail("a still block needs a title")
                    bad = " wrong" in info.split('"')[0]
                    mark = '<span class="mark wrong">Has a bug</span>' if bad else ""
                    out.append(f'<figure class="still"><figcaption>{self.inline(title)}{mark}</figcaption><pre class="show"><code>{esc(body)}</code></pre></figure>')
                    section[2].append(f"{title} {body}")
                elif kind == "terminal":
                    if not title:
                        self.fail("a terminal block needs a title")
                    where = info.split('"')[0].split()[1:]
                    if where == ["project"]:
                        page.project.append(("terminal", title, body))
                    else:
                        (page.web_terminals if where == ["web"] else page.terminals).append((title, body))
                    out.append(self.terminal(title, body))
                    section[2].append(f"{title} {body}")
                elif kind == "values":
                    out.append(self.value_table(title, body))
                    section[2].append(body.replace("::", " "))
                elif kind == "syntax":
                    out.append(self.syntax(body))
                    section[2].append(body)
                elif kind in ("visual", "slices"):
                    out.append(self.visual(title, body, trace if kind == "visual" else cuts))
                    section[2].append(title)
                elif kind == "picture":
                    code, _, rest = body.partition("---\n")
                    drawing, _, captions = rest.partition("\n---\n")
                    out.append(self.visual(title, code.rstrip("\n") + "\n---\n" + captions, lambda shown: record(shown, drawing)))
                    section[2].append(title)
                elif kind == "quiz":
                    out.append(self.quiz(body))
                    section[2].append("quiz")
                else:
                    self.fail(f"unknown block: {info}")
            else:
                exercise = self.exercise(part[1], part[2])
                out.append(self.exercise_box(exercise, len(page.exercises)))
                section[2].append(exercise.title + " " + plain(exercise.task))
        if page.given:
            out.append('<script type="application/json" class="given">' + json.dumps(page.given).replace("</", "<\\/") + "</script>")
        page.body = "\n".join(p for p in out if p)

    # ----- blocks ---------------------------------------------------------------

    def editor(self, code, label):
        rows = code.count("\n") + 1
        return (f'<div class="editor"><div class="layers"><pre aria-hidden="true"><code>{esc(code)}\n</code></pre>'
                f'<textarea rows="{rows}" spellcheck="false" autocapitalize="off" autocomplete="off" autocorrect="off" '
                f'aria-label="{esc(label)}" aria-describedby="editor-help">\n{esc(code)}</textarea></div></div>')

    def code_box(self, box, number):
        mark = {"": "", "wrong": '<span class="mark wrong">Has a bug</span>',
                "fixed": '<span class="mark fixed">Fixed</span>'}[box.mark]
        return (f'<figure class="code" id="code-{number}" data-typed="{esc(box.typed)}">'
                f"<figcaption>{self.inline(box.title)}{mark}</figcaption>"
                f"{self.editor(box.code, 'Code: ' + box.title)}"
                f'<div class="actions"><button type="button" class="run">Run</button>'
                f'<button type="button" class="plain reset" hidden>Undo my changes</button>'
                f'<span class="state" role="status"></span></div>'
                f"{paper(box.output, charts=[(c, png_size(c)) for c in (self.page.charts_of(number) if self.page else [])], title=box.title)}</figure>")

    def syntax(self, body):
        code, _, rest = body.partition("\n---\n")
        parts = [line.split(" :: ", 1) for line in rest.splitlines() if line.strip()]
        if not parts or any(len(p) != 2 for p in parts):
            self.fail("a syntax block is code, then ---, then lines of `part :: meaning`")
        for part, _ in parts:
            if part not in code:
                self.fail(f"syntax part {part!r} is not in the code")
        rows = "".join(f"<div><dt><code>{esc(p)}</code></dt><dd>{self.inline(m)}</dd></div>" for p, m in parts)
        return f'<div class="syntax"><pre class="show"><code>{esc(code)}</code></pre><dl>{rows}</dl></div>'

    def file_box(self, file):
        return (f'<figure class="file"><figcaption>{self.inline(file.title)}<span class="mark name">{esc(file.name)}</span></figcaption>'
                f'<pre class="show"><code>{esc(file.code)}</code></pre>'
                f'<div class="actions"><button type="button" class="second copy">Copy the code</button><span class="state" role="status"></span></div>'
                f"{paper(file.output) if file.output else ''}</figure>")

    def photo(self, name, title, seen):
        """A picture from content/images. `seen` says what's in it, for people who can't see it."""
        picture = CONTENT / "images" / name
        if self.page.draft:
            return ""
        if not picture.exists():
            self.fail(f"there's no content/images/{name} yet")
        wide, high = png_size(picture)
        about = f"<figcaption>{self.inline(title)}</figcaption>" if title else ""
        return (f'<figure class="photo"><img src="{self.root}images/{name}" width="{wide}" height="{high}" '
                f'alt="{esc(" ".join(seen.split()))}" loading="lazy">{about}</figure>')

    def terminal(self, title, body):
        """$ and >>> mark what the reader types. Everything else is the computer's answer."""
        rows = []
        for line in body.split("\n"):
            typed = re.match(r"(\$|>>>|\.\.\.)(?: (.*))?$", line)
            if typed:
                rows.append(f'<span class="prompt">{esc(typed[1])} </span><kbd{" class=py" if typed[1] != "$" else ""}>{esc(typed[2] or "")}</kbd>')
            else:
                rows.append(f"<samp>{esc(line)}</samp>")
        return (f'<figure class="terminal"><figcaption>{self.inline(title)}</figcaption>'
                f'<pre tabindex="0" aria-label="{esc(title)}">{"\n".join(rows)}</pre></figure>')

    def value_table(self, title, body):
        """Expressions with their results. check.py works out every one of them."""
        setup, cut, rest = body.rpartition("\n---\n")
        rows = [[p.strip() for p in line.split(" :: ")] for line in rest.splitlines() if line.strip()]
        if not rows or len({len(r) for r in rows}) != 1 or len(rows[0]) not in (2, 3):
            self.fail("a values block has lines of `expression :: result` or `expression :: result :: meaning`")
        self.page.values.append((setup, rows))
        lead = f'<pre class="show"><code>{esc(setup)}</code></pre>' if cut else ""
        heads = ["You write", "You get", "What it does"][:len(rows[0])]
        # On phones the rows become lines, so the roles say that it's still a table.
        top = "".join(f'<th scope="col" role="columnheader">{h}</th>' for h in heads)
        cell = lambda n, text: self.inline(text) if n == 2 else self.code(text)
        lines = "".join('<tr role="row">' + "".join(f'<td role="cell">{cell(n, c)}</td>' for n, c in enumerate(r)) + "</tr>" for r in rows)
        return lead + f'<div class="table values" tabindex="0" role="region" aria-label="{esc(title or "Results")}"><table role="table"><thead role="rowgroup"><tr role="row">{top}</tr></thead><tbody role="rowgroup">{lines}</tbody></table></div>'

    def visual(self, title, body, record):
        code, _, rest = body.partition("\n---\n")
        captions = [line[2:] for line in rest.splitlines() if line.startswith("- ")]
        steps = record(code)
        if len(steps) != len(captions):
            self.fail(f"visual {title!r} has {len(steps)} steps but {len(captions)} captions; "
                      f"lines run: {[s['line'] for s in steps]}")
        self.page.visuals.append(Visual(title, code, captions, steps))
        data = for_script({"steps": steps, "captions": [self.inline(c) for c in captions]})
        lines = "".join(f"<li><code>{esc(line) or ' '}</code></li>" for line in code.split("\n"))
        lines = f'<ol class="lines">{lines}</ol>' if code else ""
        return (f'<figure class="visual{" alone" if not code else " drawn" if "shapes" in steps[0] else ""}"><figcaption>{self.inline(title)}</figcaption>'
                f'{lines}<div class="stage"></div>'
                f'<p class="caption" aria-live="polite"></p>'
                f'<div class="actions"><button type="button" class="back">Back</button>'
                f'<button type="button" class="next">Next step</button><span class="count"></span></div>'
                f'<script type="application/json">{data}</script></figure>')

    def exercise(self, info, body):
        named = re.fullmatch(r'exercise ([a-z0-9-]+) "(.+)"', info)
        if not named:
            self.fail(f'write ::: exercise some-key "Title", not {info}')
        ex, task, why = Exercise(named[1], named[2]), [], []
        for part in self.split(body):
            if part[0] == "prose":
                for line in part[1]:
                    if line.startswith("hint: "):
                        ex.hints.append(self.inline(line[6:]))
                    else:
                        (why if ex.solution else task).append(line)
            elif part[1] == "input" and not ex.typed:
                ex.typed = part[2]
            elif part[1] == "wrong":
                ex.wrong.append(part[2])
            elif part[1] in ("starter", "solution", "tests") and not getattr(ex, part[1]):
                setattr(ex, part[1], part[2])
            else:
                self.fail(f"exercise {ex.key}: unexpected block {part[1]}")
        ex.task, ex.why = self.prose(task), self.prose(why)
        if not (ex.task and ex.starter and ex.solution and ex.tests and ex.hints):
            self.fail(f"exercise {ex.key} needs a task, starter, solution, tests and a hint")
        if ex.key in [e.key for e in self.page.exercises]:
            self.fail(f"two exercises called {ex.key}")
        self.page.exercises.append(ex)
        return ex

    def exercise_box(self, ex, number):
        hints = "".join(f"<li hidden>{h}</li>" for h in ex.hints)
        return (f'<section class="exercise" id="exercise-{ex.key}" data-key="{ex.key}">'
                f'<h3>Exercise {number}: {self.inline(ex.title)}<span class="solved" hidden>Solved</span></h3>{ex.task}'
                f'<figure class="code" data-typed="{esc(ex.typed)}">{self.editor(ex.starter, "Your code: " + ex.title)}'
                f'<div class="actions"><button type="button" class="check">Check my answer</button>'
                f'<button type="button" class="second run">Run</button>'
                f'<button type="button" class="plain reset" hidden>Start again</button>'
                f'<span class="state" role="status"></span></div>'
                f'{paper("", hidden=True)}<ul class="results" aria-live="polite" hidden></ul></figure>'
                f'<div class="help"><button type="button" class="plain hint">Show a hint</button><ol class="hints">{hints}</ol>'
                f'<details><summary>Show the solution</summary><pre class="show"><code>{esc(ex.solution)}</code></pre>{ex.why}</details></div>'
                f'<script type="application/json" class="tests">{for_script(ex.tests)}</script></section>')

    def quiz(self, body):
        questions = []
        for line in body.splitlines():
            if line.startswith("? "):
                questions.append(Question(line[2:], "", []))
            elif line.startswith("| ") or line == "|":
                questions[-1].code += line[2:] + "\n"
            elif line[:2] in ("- ", "+ "):
                text, _, why = line[2:].partition(" :: ")
                if not why:
                    self.fail(f"quiz answer needs ' :: why': {line}")
                questions[-1].answers.append((line[0] == "+", text, why))
            elif line.strip():
                self.fail(f"bad quiz line: {line}")
        out = []
        for n, q in enumerate(questions, 1):
            if sum(a[0] for a in q.answers) != 1 or len(q.answers) < 3:
                self.fail(f"question {n} needs at least 3 answers, exactly one marked +")
            code = f'<pre class="show"><code>{esc(q.code.rstrip())}</code></pre>' if q.code else ""
            answers = "".join(
                f'<li><button type="button" class="answer"{" data-right" if right else ""}>{self.inline(text)}</button>'
                f'<p class="why" hidden>{self.inline(why)}</p></li>' for right, text, why in q.answers)
            out.append(f'<li class="question"><p>{self.inline(q.text)}</p>{code}<ul class="answers">{answers}</ul></li>')
        self.page.questions += questions
        return f'<div class="quiz"><ol>{"".join(out)}</ol><p class="score" role="status"></p></div>'


def paper(output, hidden=False, charts=(), title=""):
    text, error = split_error(output)
    red = f'<span class="error">{esc(error)}</span>' if error else ""
    return (f'<div class="paper"{" hidden" if hidden else ""}><p>Output</p>'
            f'<pre tabindex="0" aria-label="Output"{" hidden" if charts and not output else ""}>{esc(text)}{red}</pre>'
            + "".join(f'<img src="../charts/{chart.name}" alt="Chart made by: {esc(title)}" loading="lazy" width="{size[0]}" height="{size[1]}">'
                      for chart, size in charts) + "</div>")


def for_script(value):
    """JSON that is safe inside a <script> element, where HTML escapes don't work."""
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")


def split_error(output):
    """Separate printed text from the traceback that follows it."""
    at = re.search(r"^(Traceback \(most recent call last\):|  File \"main.py\", line \d+$)", output, re.M)
    return (output[:at.start()], output[at.start():]) if at else (output, "")


def quotes(text):
    """Curly quotes and apostrophes, for prose only."""
    text = re.sub(r'(^|[\s(\[])"', r"\1“", text).replace('"', "”")
    return re.sub(r"(^|[\s(\[“])'", r"\1‘", text).replace("'", "’")


def plain(markup):
    text = re.sub(r"</?(code|strong|em|a|span)\b[^>]*>", "", markup)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", text))).strip()
