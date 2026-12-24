import sys, re, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import boot
S = sys.argv[1]
lines = open(f"{S}/list/langs.md", encoding="utf-8").read().splitlines()
i = lines.index("### Python") + 1
sec = "General"; out = []
pat = re.compile(r"^(\s*)\* \[((?:[^\]\\]|\\.)*)\]\(([^)\s]+(?:\([^)]*\))?[^)\s]*)\)(.*)$")
bad = []
while not lines[i].startswith("### "):
    l = lines[i]; i += 1
    if l.startswith("#### "): sec = l[5:].strip(); continue
    if not l.strip(): continue
    m = pat.match(l)
    if not m: bad.append(l); continue
    ind, title, url, rest = m.groups()
    extra = re.findall(r"\]\((https?://[^)]+)\)", rest)
    out.append(dict(section=sec, sub=bool(ind), title=title.replace("\\|","|"), url=url, note=rest.strip(" -"), extra=extra))
n = {}
for k, e in enumerate(out, 1):
    n[e["section"]] = n.get(e["section"], 0) + 1
    e["id"] = f"{ {'PyOpenCl':'CL','Pyramid':'PR'}.get(e['section'], e['section'][:2].upper())}{n[e['section']]:03d}"
json.dump(out, open(f"{S}/list/entries.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(n, "total", len(out), "framework", len(out) - n["General"], "unparsed", bad)
urls = {}
for e in out: urls.setdefault(e["url"], []).append(e["id"])
print("dupes", {u: v for u, v in urls.items() if len(v) > 1})
print("extras", [(e["id"], e["extra"]) for e in out if e["extra"]])
