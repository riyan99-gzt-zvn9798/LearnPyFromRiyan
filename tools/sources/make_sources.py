"""Build sources.md from entries.json (the list) and notes.txt (what was found).

Run from the project root:  python tools/sources/make_sources.py
"""
import collections, json, pathlib, re

here = pathlib.Path(__file__).parent
root = here.parent.parent
entries = json.loads((here / "entries.json").read_text(encoding="utf-8"))
notes = {}
for line in (here / "notes.txt").read_text(encoding="utf-8").splitlines():
    if line and not line.startswith("#"):
        key, *rest = line.split("|")
        assert len(rest) == 7, line
        assert key not in notes, key
        notes[key] = rest

STATUS = {"R": "read", "S": "skimmed", "K": "skipped", "U": "unreachable"}
MOVED = {
    "GE014": "https://biopython.org/docs/latest/Tutorial/", "GE023": "https://composingprograms.com/3ed/",
    "GE028": "https://allendowney.github.io/DSIRP/", "GE029": "https://diveintopython3.net/",
    "GE031": "https://programming-books.arslexis.io/essential/python/",
    "GE054": "https://openstax.org/books/introduction-python-programming/pages/1-introduction",
    "GE055": "https://www.kevinsheppard.com/files/teaching/python/notes/python_introduction_2021.pdf",
    "GE071": "https://allendowney.github.io/ModSimPy/", "GE100": "https://www.py4e.com/html3/",
    "GE117": "https://pythonnumericalmethods.studentorg.berkeley.edu/notebooks/Index.html",
    "GE120": "https://third-bit.com/py-rse/", "GE122": "https://lectures.scientific-python.org/",
    "GE134": "https://programminghistorian.org/en/lessons/", "GE142": "https://allendowney.github.io/ThinkPython/",
    "DJ012": "https://docs.djangoproject.com/en/6.1/", "FA003": "https://github.com/fastapi/full-stack-fastapi-template",
}
NO_LINK = {"GE063"}  # hijacked domain: never make it clickable


def author(entry):
    text = re.sub(r"\[\(PDF\)\]\([^)]*\)|\(\[Source\].*?\)\)|\*[^*]*\*|:\w+:", "", entry["note"])
    text = re.sub(r"\([^()]*\)", "", text)
    return re.sub(r"\s+", " ", text).strip(" -–.,") or "not stated"


def cell(text):
    return text.replace("|", "\\|")


out, counts, by_section = [], collections.Counter(), collections.OrderedDict()
for e in entries:
    who, version, licence, topics, status, lead, reason = notes.pop(e["id"])
    counts[STATUS[status]] += 1
    title = cell(e["title"])
    link = f"{title} (`{e['url']}`)" if e["id"] in NO_LINK else f"[{title}]({e['url'].replace(' ', '%20')})"
    if reason == "Nothing to add":
        reason = "Used for comparing topics"
    if e["id"] in MOVED:
        reason += f". [Address used]({MOVED[e['id']]})"
    if lead:
        reason += f". **Lead: module {lead}**" if "," not in lead else f". **Lead: modules {lead}**"
    row = [e["id"], link, cell(who or author(e)), version, cell(licence), cell(topics), STATUS[status], cell(reason)]
    by_section.setdefault(e["section"], []).append("| " + " | ".join(row) + " |")
assert not notes, notes
assert len(entries) == 189

head = f"""# Sources

Every entry in the "### Python" section of
[free-programming-books-langs.md](https://raw.githubusercontent.com/EbookFoundation/free-programming-books/main/books/free-programming-books-langs.md),
checked on 24 December 2026. The section has 189 entries: 147 general and 42 under the frameworks.

| Status | Entries | Meaning |
|---|---|---|
| read | {counts['read']} | at least one whole chapter was read start to finish for a lesson. The notes name the chapters. It does not mean the whole book |
| skimmed | {counts['skimmed']} | opened; contents list gone through, and the text searched by script for about 110 topics. The chapters were not read, except where the notes say so |
| skipped | {counts['skipped']} | needs an account or email, looks unofficial, is a duplicate, or a newer edition was used |
| unreachable | {counts['unreachable']} | the link is dead, refused access, or no longer leads to the book |

No book has been read cover to cover. For the syllabus I read parts of 17 chapters closely, from 14 sources; the notes say which.
Lead books move to "read", with the chapters listed, as each lesson is written.

"Python" is the version the text uses or names, not always what the list says. "Not stated" under licence means I found no licence on the pages opened.
No text from these books is stored in this project.
"""
out.append(head)
for section, rows in by_section.items():
    name = {"NumPY": "NumPy", "PyOpenCl": "PyOpenCL"}.get(section, section)
    out.append(f"## {name} ({len(rows)})\n\n| ID | Title | Author | Python | Licence | Topics | Status | Notes |\n|---|---|---|---|---|---|---|---|\n" + "\n".join(rows) + "\n")
(root / "sources.md").write_text("\n".join(out), encoding="utf-8", newline="\n")
print(dict(counts), {k: len(v) for k, v in by_section.items()})
