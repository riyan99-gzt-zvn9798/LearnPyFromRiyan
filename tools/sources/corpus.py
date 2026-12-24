import sys, os, json, re, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import boot, pymupdf
from extract import text
S=sys.argv[1]; part,of=int(sys.argv[2]),int(sys.argv[3])
E=json.load(open(f"{S}/list/entries.json",encoding="utf-8")); extra=[dict(id=x) for x in ("DOC1","DOC2","DOC3","DOC4")]
os.makedirs(f"{S}/corpus",exist_ok=True)
for n,e in enumerate(E+extra):
    if n%of!=part: continue
    i=e["id"]; R=f"{S}/raw/{i}"; out=[]; heads=[]
    def pdf(f):
        d=pymupdf.open(f,filetype="pdf")
        for a,b,c in d.get_toc(): heads.append((a,b,c))
        for k in range(min(len(d),900)): out.append(f"\n=== p{k+1} ===\n"+d[k].get_text())
    try:
        if i not in("GE055",) and glob.glob(f"{R}/dl/*.txt"):
            for f in sorted(glob.glob(f"{R}/dl/*.txt")):
                if "robots" in f: continue
                out.append(f"\n=== {os.path.basename(f)} ===\n"+open(f,encoding="latin-1").read())
        elif os.path.exists(f"{R}/dl/new.pdf"): pdf(f"{R}/dl/new.pdf")
        elif os.path.exists(f"{R}/dl/book.pdf") and open(f"{R}/dl/book.pdf","rb").read(4)==b"%PDF": pdf(f"{R}/dl/book.pdf")
        elif os.path.exists(f"{R}/dl/one.html"):
            t,h,s=text(open(f"{R}/dl/one.html","rb").read()); heads+=[(a,b,0) for a,b in h]; out.append(s)
        elif os.path.exists(f"{R}/order.json") and json.load(open(f"{R}/order.json")):
            P=json.load(open(f"{R}/pages.json",encoding="utf-8"))
            for u in json.load(open(f"{R}/order.json")):
                p=P[u]; heads.append((1,p["title"],u)); heads+=[(a+1,b,"") for a,b in p["heads"]]
                out.append(f"\n=== PAGE {p['title']} <{u}> ===\n"+open(f"{R}/text/{p['file']}.txt",encoding="utf-8").read())
        elif os.path.exists(f"{R}/gh.json") and glob.glob(f"{R}/text/*.txt"):
            for f in sorted(glob.glob(f"{R}/text/*.txt")):
                s=open(f,encoding="utf-8").read(); nm=os.path.basename(f)[:-4].replace("__","/"); heads.append((1,nm,"")); heads+=[(len(a)+1,b,"") for a,b in re.findall(r"^(#{1,4}) (.+)$",s,re.M)]
                out.append(f"\n=== FILE {nm} ===\n"+s)
        elif os.path.exists(f"{R}/entry.bin"):
            b=open(f"{R}/entry.bin","rb").read()
            if b[:4]==b"%PDF": pdf(f"{R}/entry.bin")
            else:
                t,h,s=text(b); heads.append((1,t,"")); heads+=[(a+1,x,"") for a,x in h]; out.append(s)
    except Exception as x: print(i,"FAIL",type(x).__name__,x); continue
    s="".join(out)
    if s: open(f"{S}/corpus/{i}.txt","w",encoding="utf-8").write(s)
    # licence sniff on corpus + raw landing page
    raw=open(f"{R}/entry.bin","rb").read().decode("utf-8","replace") if os.path.exists(f"{R}/entry.bin") and open(f"{R}/entry.bin","rb").read(4)!=b"%PDF" else ""
    lic=[]
    for src in (raw,s):
        for m in re.finditer(r"creativecommons\.org/(?:licenses|publicdomain)/([\w-]+/[\d.]+)|(Creative Commons [A-Z][\w\- ]{5,90})|(GNU Free Documentation License)|(All rights reserved)|(MIT License)|(BSD[ -]\w+)|(\bCC[ -]BY[\w\-‑ .]{0,14})|(Public Domain|CC0)|(GPL[ -]?v?\d)",src,re.I):
            v=" ".join(next(x for x in m.groups() if x).split())[:80]
            if v.lower() not in [z.lower() for z in lic]: lic.append(v)
    p2=len(re.findall(r"^\s*(?:>>> |\.\.\. )?print (?!\()[\"'\w%]",s,re.M)); p3=len(re.findall(r"\bprint\(",s))
    vers={}
    for v in re.findall(r"Python (\d\.\d+)",s): vers[v]=vers.get(v,0)+1
    feat={k:len(re.findall(p,s)) for k,p in {"fstr":r"\bf\"|\bf'","match":r"^\s*match .+:$","walrus":r":= ","async":r"\basync def","typing":r"-> \w+","dataclass":r"@dataclass","pathlib":r"pathlib"}.items()}
    json.dump(dict(id=i,words=len(s.split()),heads=heads[:900],lic=lic[:8],p2=p2,p3=p3,vers=sorted(vers.items(),key=lambda x:-x[1])[:4],feat=feat),open(f"{S}/corpus/{i}.json","w",encoding="utf-8"),ensure_ascii=False)
