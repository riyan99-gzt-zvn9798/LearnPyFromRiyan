# usage: crawl.py SCRATCH config.json group budget_seconds
import sys, os, re, json, time, threading, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import boot, requests
from extract import load, text
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin, urldefrag, urlsplit
S, cfg, group, budget = sys.argv[1], json.load(open(sys.argv[2])), sys.argv[3], float(sys.argv[4])
UA = {"User-Agent": "Mozilla/5.0 (compatible; catalogue-reader/1.0)"}
T0 = time.time(); PAR = 4
def crawl(id, c):
    root, prefix, lim = c["root"], c.get("prefix") or c["root"].rsplit("/", 1)[0] + "/", c.get("max", 60)
    d = f"{S}/raw/{id}/text"; os.makedirs(d, exist_ok=True)
    idx = f"{S}/raw/{id}/pages.json"; pages = json.load(open(idx, encoding="utf-8")) if os.path.exists(idx) else {}
    seen = {root}; queue = [root]; ses = requests.Session(); ses.headers.update(UA)
    skip = re.compile(c.get("skip", r"$^")); need = re.compile(c.get("match", "."))
    def one(u):
        if u in pages and "links" in pages[u]: return u, pages[u]
        if time.time() - T0 > budget: return u, None
        try:
            r = ses.get(u, timeout=(8, 20)); time.sleep(0.15)
            if r.status_code != 200 or "html" not in r.headers.get("content-type", ""): return u, dict(status=r.status_code if r.status_code != 200 else -1, links=[])
            links = []; doc = load(r.content); base = (doc.xpath("//base/@href") or [r.url])[0]; base = urljoin(r.url, base)
            for h in doc.xpath("//a/@href"):
                try: v = urldefrag(urljoin(base, h.strip()))[0]
                except ValueError: continue
                if v.startswith(prefix) and "?" not in v and v not in links and not re.search(r"\.(pdf|png|jpe?g|gif|svg|zip|py|ipynb|epub|csv|txt|gz|mobi|webp|xml)$", v, re.I) and not re.search(r"/(_sources|genindex|search|py-modindex|_modules|_downloads)", v) and not skip.search(v) and need.search(v): links.append(v)
            t, heads, s = text(r.content); n = hashlib.md5(u.encode()).hexdigest()[:8]
            open(f"{d}/{n}.txt", "w", encoding="utf-8").write(s)
            return u, dict(status=200, title=t, heads=heads[:80], words=len(s.split()), file=n, links=links)
        except Exception as e: return u, dict(status=0, err=f"{type(e).__name__}: {e}"[:150], links=[])
    order = []
    with ThreadPoolExecutor(PAR) as ex:
        while queue and len(order) < lim and time.time() - T0 < budget:
            batch, queue = queue[:lim - len(order)][:24], queue[24:] if len(queue) > 24 else []
            for u, p in ex.map(one, batch):
                if p is None: continue
                pages[u] = p; order.append(u)
                for v in p["links"]:
                    if v not in seen: seen.add(v); queue.append(v)
    json.dump(pages, open(idx, "w", encoding="utf-8"), ensure_ascii=False)
    ok = [u for u in order if pages[u].get("status") == 200]
    json.dump(ok, open(f"{S}/raw/{id}/order.json", "w"))
    return f"{id} pages={len(ok)}/{len(order)} words={sum(pages[u]['words'] for u in ok)} left={len(queue)} t={time.time()-T0:.0f}s"
todo = {k: v for k, v in cfg.items() if v["g"] == group}
with ThreadPoolExecutor(6) as ex:
    fs = [ex.submit(crawl, k, v) for k, v in todo.items()]
    for f in fs:
        try: print(f.result(), flush=True)
        except Exception as e: print("FAIL", e, flush=True)
