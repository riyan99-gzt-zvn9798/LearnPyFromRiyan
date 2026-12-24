import sys, os, json, time, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import boot, requests, urllib3
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlsplit
urllib3.disable_warnings()
UA = "Mozilla/5.0 (compatible; catalogue-reader/1.0)"
locks = {}; L = threading.Lock()
def host_lock(u):
    h = urlsplit(u).netloc
    with L: return locks.setdefault(h, threading.Semaphore(2))
def get(url, dest, cap=160*2**20, tries=1, timeout=(30, 60)):
    r = dict(url=url)
    for t in range(tries):
        try:
            with host_lock(url), requests.get(url, headers={"User-Agent": UA, "Accept": "*/*"}, timeout=timeout, stream=True, allow_redirects=True) as q:
                r.update(status=q.status_code, final=q.url, ctype=q.headers.get("content-type", ""), length=q.headers.get("content-length"))
                r.pop("error", None)
                n = 0; os.makedirs(os.path.dirname(dest), exist_ok=True)
                t0 = time.time()
                with open(dest, "wb") as f:
                    for c in q.iter_content(1 << 16):
                        f.write(c); n += len(c)
                        if n > cap or time.time() - t0 > 150: r["truncated"] = True; break
                r["bytes"] = n; r["file"] = dest
                head = open(dest, "rb").read(5)
                r["kind"] = "pdf" if head == b"%PDF-" else "html" if "html" in r["ctype"] else r["ctype"].split(";")[0]
            if r["status"] in (429, 500, 502, 503, 504) and t + 1 < tries: time.sleep(6); continue
            return r
        except Exception as e:
            r["error"] = f"{type(e).__name__}: {str(e)[:160]}"; time.sleep(3)
    return r
if __name__ == "__main__":
    S = sys.argv[1]; E = json.load(open(f"{S}/list/entries.json", encoding="utf-8"))
    only = set(sys.argv[2].split(",")) if len(sys.argv) > 2 else None
    path = f"{S}/list/" + (sys.argv[3] if len(sys.argv) > 3 else "fetch.json")
    res = json.load(open(path)) if os.path.exists(path) else {}
    todo = [e for e in E if (e["id"] in only if only else e["id"] not in res)]
    def job(e):
        r = get(e["url"], f"{S}/raw/{e['id']}/entry.bin")
        with L:
            res[e["id"]] = r; json.dump(res, open(path, "w"), indent=1)
        return e, r
    with ThreadPoolExecutor(14) as ex:
        for e, r in ex.map(job, todo):
            print(e["id"], r.get("status", "ERR"), r.get("kind", ""), r.get("bytes", ""), e["title"][:45], "|", (r.get("final") or "")[:90] if r.get("final") != e["url"] else "", r.get("error", "")[:120], flush=True)
