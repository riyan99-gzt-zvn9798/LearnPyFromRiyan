# rd.py SCRATCH ID            -> list pages with word counts
# rd.py SCRATCH ID regex [start] [maxchars] -> print the matching page
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import boot
S,i=sys.argv[1:3]; s=open(f"{S}/corpus/{i}.txt",encoding="utf-8").read()
P=re.split(r"\n=== (?=PAGE |FILE |p\d+ ===|[\w.-]+\.txt ===)",s); P=[p for p in P if p.strip()]
if len(sys.argv)==3:
    print(i," ; ".join(f"{re.sub(r' <.*','',p.split(chr(10))[0])[:48]}={len(p.split())}" for p in P)[:3500]); sys.exit()
rx=re.compile(sys.argv[3],re.I); st=int(sys.argv[4]) if len(sys.argv)>4 else 0; mx=int(sys.argv[5]) if len(sys.argv)>5 else 12000
for p in P:
    if rx.search(p.split("\n")[0]):
        p=re.sub(r"\n{2,}","\n",p); print(f"[{i}] {p[:110].splitlines()[0]} len={len(p)}"); print(p[st:st+mx]); break
else: print("no match")
