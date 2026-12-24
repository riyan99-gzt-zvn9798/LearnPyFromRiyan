import re
import lxml.html as LH
from lxml import etree
DROP = "//script|//style|//nav|//header[not(ancestor::article) and not(ancestor::main)]|//footer|//aside|//noscript|//svg|//form|//iframe|//*[contains(@class,'sidebar') or contains(@class,'sphinxsidebar') or contains(@class,'headerlink') or contains(@class,'navbar') or contains(@class,'linenos')]"
PICK = ["//article", "//main", "//div[@role='main']", "//div[@class='body']", "//div[@id='mw-content-text']", "//div[@id='content']", "//section[contains(@class,'normal')]", "//body"]
def load(b):
    try: return LH.document_fromstring(b)
    except Exception: return LH.document_fromstring(b.decode("utf-8", "replace").encode("utf-8"), parser=LH.HTMLParser(encoding="utf-8"))
def text(b):
    m = re.search(rb"charset=[\"']?([\w-]+)", b[:3000]); 
    doc = LH.document_fromstring(b, parser=LH.HTMLParser(encoding=(m.group(1).decode() if m else "utf-8")))
    t = doc.findtext(".//title") or ""
    for n in doc.xpath(DROP):
        if n.getparent() is not None and n.tag not in ('html','body','main','article') and not n.xpath('.//main|.//article'): n.drop_tree()
    b_ = doc.xpath('//body'); total = len(b_[0].text_content().split()) if b_ else 0
    best = None
    for p in PICK:
        c = doc.xpath(p)
        if c:
            c = max(c, key=lambda e: len(e.text_content()))
            n = len(c.text_content().split())
            if p == "//body" or n > max(40, 0.45 * total): best = c; break
    if best is None: best = doc
    out = []; heads = []
    def walk(e):
        if not isinstance(e.tag, str): 
            if e.tail: out.append(e.tail)
            return
        g = e.tag.lower()
        if g in ("h1","h2","h3","h4"):
            s = " ".join(e.text_content().replace("¶","").replace("#","").split())
            if s: heads.append((int(g[1]), s)); out.append("\n\n" + "#"*int(g[1]) + " " + s + "\n")
        elif g == "pre":
            out.append("\n```\n" + e.text_content().strip("\n") + "\n```\n")
        else:
            if g in ("p","div","li","tr","section","br","dt","dd","table","blockquote"): out.append("\n" + ("- " if g == "li" else ""))
            if e.text: out.append(e.text if g != "code" else e.text)
            for c in e: walk(c)
        if e.tail: out.append(e.tail)
    import sys; sys.setrecursionlimit(5000)
    walk(best)
    s = "".join(out); parts = re.split(r"(```\n.*?\n```)", s, flags=re.S)
    parts = [p if p.startswith("```") else re.sub(r"\n\s*\n+", "\n\n", re.sub(r"[ \t]+", " ", p)) for p in parts]
    return " ".join(t.split()), heads, "\n".join(x.strip("\n") for x in parts).strip()
