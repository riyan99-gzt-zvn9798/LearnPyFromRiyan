"""Opens every page in headless Chrome and uses it. Run from the project root:

    python tools/site/browser_check.py [folder for screenshots] [--only=3.6] [--only=4]

--only checks one page, one module or one kind (how-to, syntax), plus the home and progress pages.
--tabs=5 uses fewer tabs at once (9 if you leave it out). Each tab runs a Python of its own, so with
  less than 8 GB of free memory, use fewer. Don't run two of these checks side by side.

On each page, at desktop, phone and small phone width, in light and dark: no console errors,
failed requests or sideways scrolling. Then, once per page: every Run button is pressed and the
result compared with the output shown, every exercise is solved with its own
solution, every quiz is answered and every visual is stepped through.
Then the site's own features are tried: search, saved progress, themes, Stop, Input.
In a browser of its own, movement() looks at the splash, the three looks (can you read
every colour?), and whether everything that glides in has arrived. That browser has no
graphics chip, so it also shows that the home page works without the ribbon.
"""
import asyncio
import concurrent.futures
import functools
import http.server
import json
import pathlib
import re
import sys
import tempfile
import threading
import time
import urllib.request

from cdp import Browser
from check import check_charts
from pages import ROOT, load_all

OUT = ROOT / "docs"
SIZES = {"desktop": (1280, 900, False), "phone": (375, 812, True), "small-phone": (320, 640, True)}


# Python for the browser is about 15 MB. The checks keep one copy on this computer and use that.
# One page still gets it from the real address: the one opened from disk.
PYTHON = re.search(r'BASE = "(.*?)"', (ROOT / "site/worker.js").read_text(encoding="utf-8"))[1]
KEPT = pathlib.Path(tempfile.gettempdir(), "learnfromriyan-python", PYTHON.split("/")[-3])
getting = {}        # file name: lock


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        if self.path == "/python.js":       # the site, but with Python from our own copy
            text = (OUT / "python.js").read_text(encoding="utf-8")
            assert PYTHON in text
            self.answer(text.replace(PYTHON, mirror).encode(), "text/javascript")
        else:
            super().do_GET()

    def answer(self, data, kind):
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "max-age=3600")
        self.end_headers()
        self.wfile.write(data)


class Mirror(Quiet):
    """Serves Pyodide's files, and downloads each one the first time it's asked for."""
    def do_GET(self):
        name = self.path.lstrip("/").split("?")[0]
        kept = keep(name)
        self.answer(kept.read_bytes(), {".mjs": "text/javascript", ".js": "text/javascript", ".wasm": "application/wasm", ".json": "application/json"}
                    .get(kept.suffix, "application/octet-stream"))


class Server(http.server.ThreadingHTTPServer):
    def handle_error(self, request, address):
        pass  # Chrome drops connections when a tab closes


def serve(kind=Quiet):
    server = Server(("127.0.0.1", 0), functools.partial(kind, directory=str(OUT)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{server.server_port}/"


mirror = serve(Mirror)


def keep(name):
    """Download one of Pyodide's files, unless it's here already."""
    kept = KEPT / name
    with getting.setdefault(name, threading.Lock()):
        if not kept.exists():
            KEPT.mkdir(parents=True, exist_ok=True)
            with urllib.request.urlopen(PYTHON + name, timeout=600) as reply:
                data = reply.read()
            part = kept.with_suffix(".part")
            part.write_bytes(data)
            part.replace(kept)
    return kept


def keep_packages(pages):
    """Download the packages that these pages import, so that a slow connection can't spoil the check."""
    known = json.loads(keep("pyodide-lock.json").read_text(encoding="utf-8"))["packages"]
    by_import = {name: key for key, package in known.items() for name in package["imports"]}
    by_name = {key.replace("_", "-"): key for key in known}
    code = "\n".join([c.code for p in pages for c in p.codes] + [e.solution + "\n" + e.starter for p in pages for e in p.exercises]
                     + [text for p in pages for text in p.given.values()])
    used = {name for name in re.findall(r"^\s*(?:from|import) (\w+)", code, re.M)}
    todo = [by_import[name] for name in used if name in by_import] + (["tzdata"] if "zoneinfo" in used else []) + (["httpx"] if "fastapi.testclient" in code else []) + (["micropip"] if "flask" in used else [])
    needed = set()
    while todo:
        key = todo.pop()
        if key not in needed:
            needed.add(key)
            todo += [by_name[other.replace("_", "-")] for other in known[key]["depends"]]
    with concurrent.futures.ThreadPoolExecutor(8) as pool:
        list(pool.map(keep, [known[key]["file_name"] for key in needed]))


TOO_WIDE = """(() => {
  const wide = Math.max(innerWidth, document.documentElement.scrollWidth) - WIDTH;   // a phone widens its window to fit
  if (wide <= 0) return "";
  const who = [...document.querySelectorAll("main *, .top *")].filter(e => e.getBoundingClientRect().right > WIDTH + 1 && !e.closest(".editor, .stage, .table, pre, .lines"));
  return wide + "px too wide: " + who.slice(0, 3).map(e => e.tagName + "." + e.className).join(", ");
})()"""
# Small tap targets on phones. Links inside sentences are exempt.
TOO_SMALL = """[...document.querySelectorAll("button, summary, .button, #side a")].filter(b => { const r = b.getBoundingClientRect(); return r.width && (r.height < 24 || r.width < 24); }).map(b => b.textContent.trim().slice(0, 30)).join(", ")"""


async def look(browser, base, url, shots, bad):
    tab = await browser.tab()
    for name, (width, height, phone) in SIZES.items():
        await tab.size(width, height, phone)
        for scheme in ("light", "dark") if name != "small-phone" else ("light",):   # colours don't depend on size
            await tab.scheme(scheme)
            await tab.open(base + url)
            await tab.js("document.fonts.ready.then(() => 1)")
            where = f"{url} ({name}, {scheme})"
            if await tab.js("document.documentElement.dataset.theme") != scheme:
                bad.append(f"{where}: theme doesn't follow the system")
            if wide := await tab.js(TOO_WIDE.replace("WIDTH", str(width))):
                bad.append(f"{where}: {wide}")
            if cut := await tab.js("[...document.querySelectorAll('.table')].filter(t => t.scrollWidth > t.clientWidth + 1).map(t => t.innerText.slice(0, 40)).join(' / ')"):
                bad.append(f"{where}: table is cut off: {cut}")
            if lost := await tab.js("[...document.querySelectorAll('main code')].filter(c => c.offsetParent && !c.closest('details:not([open])') && / {2}/.test(c.textContent) && !/ {2}/.test(c.innerText)).map(c => c.textContent).join(' / ')"):
                bad.append(f"{where}: double spaces are lost: {lost}")
            if phone and (small := await tab.js(TOO_SMALL)):
                bad.append(f"{where}: hard to tap: {small}")
            if shots:
                await tab.shot(shots / f"{url.replace('/', '_')}-{name}-{scheme}.png", full=True)
    bad += [f"{url}: {p}" for p in tab.problems]


async def press(tab, button, seconds=90):
    """Press a Run or Check button and wait until Python is done."""
    await tab.js(f"{button}.click()")
    if not await tab.until("![...document.querySelectorAll('.run, .check')].some(b => b.disabled || b.textContent === 'Stop')", seconds):
        raise RuntimeError(f"no answer after {seconds} s: {button}")


def steady(text):
    return re.sub(r"([=_])\1{3,}", r"\1\1\1", re.sub(r"\bin \d+\.\d+s\b", "in 0.01s", text))


SECONDS = re.compile(r"(?<![\d.])\d+\.\d(?= s\b)")


def same_output(shown, printed):
    """With nine pages busy at once, a program that waits 0.3 seconds may say 0.4 s. It's never quicker.
    check.py compares these times exactly, when the computer isn't as busy."""
    shown, printed = steady(shown).rstrip("\n"), steady(printed).rstrip("\n")
    times = zip(map(float, SECONDS.findall(shown)), map(float, SECONDS.findall(printed)))
    return SECONDS.sub("0.0", shown) == SECONDS.sub("0.0", printed) and all(-0.01 < late - wanted < 0.21 for wanted, late in times)


async def use(browser, base, page, bad):
    """Do what a learner would do, on one page."""
    tab = await browser.tab()
    await tab.size(1280, 900)
    url = page.url if page else "index.html"
    await tab.open(base + url)
    boxes = await tab.js("document.querySelectorAll('main > figure.code, .live figure.code').length")
    for n in range(boxes):
        box = f"document.querySelectorAll('main > figure.code, .live figure.code')[{n}]"
        before = await tab.js(f"{box}.querySelector('.paper pre').textContent")
        await tab.js(f"{box}.querySelector('.paper pre').textContent = ''")
        await press(tab, f"{box}.querySelector('.run')")
        after = await tab.js(f"{box}.querySelector('.paper pre').textContent")
        if not same_output(before, after):
            bad.append(f"{url}: box {n + 1} printed {after!r}, page shows {before!r}")
        if page:
            pictures = await tab.js(f"[...{box}.querySelectorAll('.paper img')].map(i => i.src.split('base64,')[1] || '')")
            bad += [f"{url}: box {n + 1} {p}" for p in check_charts(page.charts_of(n + 1), pictures)]
    if page and (page.files or page.project):
        await tab.js("document.querySelectorAll('.copy').forEach(b => b.click())")
        if not await tab.until("[...document.querySelectorAll('.file .state')].every(s => s.textContent)", 5):
            bad.append(f"{url}: Copy the code says nothing")
    for ex in page.exercises if page else []:
        box = f"document.querySelector('#exercise-{ex.key}')"
        await press(tab, f"{box}.querySelector('.check')")
        if not await tab.js(f"{box}.querySelector('.solved').hidden"):
            bad.append(f"{url}: exercise {ex.key} counts as solved with the starter code")
        await tab.js(f"(() => {{ const a = {box}.querySelector('textarea'); a.value = {json.dumps(ex.solution)}; a.dispatchEvent(new Event('input')); }})()")
        await press(tab, f"{box}.querySelector('.check')")
        if await tab.js(f"{box}.querySelector('.solved').hidden"):
            bad.append(f"{url}: exercise {ex.key} isn't solved by its solution: " + await tab.js(f"{box}.querySelector('.results').innerText"))
        for _ in ex.hints:
            await tab.js(f"{box}.querySelector('.hint').click()")
        if await tab.js(f"{box}.querySelectorAll('.hints li[hidden]').length") or not await tab.js(f"{box}.querySelector('.hint').hidden"):
            bad.append(f"{url}: exercise {ex.key}: hints don't all open")
    if page:
        for n, visual in enumerate(page.visuals):
            fig = f"document.querySelectorAll('figure.visual')[{n}]"
            for step in range(1, len(visual.steps) + 1):
                if await tab.js(f"{fig}.querySelector('.count').textContent") != f"Step {step} of {len(visual.steps)}" or not await tab.js(f"!!{fig}.querySelector('svg .tag, svg .cell, svg .box')"):
                    bad.append(f"{url}: visual {visual.title!r} is wrong at step {step}")
                await tab.js(f"{fig}.querySelector('.next').click()")
        if page.questions:
            await tab.js("document.querySelectorAll('.question').forEach(q => { q.querySelector('.answer:not([data-right])').click(); q.querySelector('[data-right]').click(); })")
            total = len(page.questions)
            if await tab.js("document.querySelector('.score').textContent") != f"{total} of {total} answered correctly.":
                bad.append(f"{url}: quiz score is wrong")
        if page.kind == "lesson":
            await tab.open(base + url)
            if not await tab.js("store.peek(document.body.dataset.key).done && document.querySelectorAll('.solved:not([hidden])').length === +document.body.dataset.exercises && document.querySelectorAll('.question.right').length === +document.body.dataset.questions"):
                bad.append(f"{url}: progress is lost after a reload")
    bad += [f"{url}: {p}" for p in tab.problems]
    return boxes


async def features(browser, base, page, bad):
    """Search, themes, progress files, Stop, Input and endless printing."""
    tab = await browser.tab()
    await tab.size(1280, 900)
    await tab.scheme("light")

    async def expect(what, expression, seconds=5):
        if not await tab.until(expression, seconds):
            bad.append(f"feature: {what}")

    async def program(code, typed=None):
        await tab.js(f"(() => {{ const a = document.querySelector('.editor textarea'); a.value = {json.dumps(code)}; a.dispatchEvent(new Event('input')); }})()")
        if typed is not None:
            await tab.js(f"document.querySelector('.typed textarea').value = {json.dumps(typed)}")

    printed, state = "document.querySelector('.paper pre').textContent", "document.querySelector('.state').textContent"
    await tab.open(base + "index.html")
    await tab.js("store.clear()")
    await tab.open(base + "index.html")
    await tab.js("document.querySelector('.open-search').click()")
    await tab.js("(() => { const f = document.querySelector('#search-field'); f.value = 'deep copy'; f.dispatchEvent(new Event('input')); })()")
    await expect("search finds the lesson", "document.querySelectorAll('#search-results a').length > 1")
    await tab.js("(() => { const f = document.querySelector('#search-field'); f.value = 'zzzz'; f.dispatchEvent(new Event('input')); })()")
    await expect("search says when nothing matches", "document.querySelector('#search-note').textContent.includes('zzzz')")
    await tab.js("document.querySelector('#search-close').click()")
    await tab.js("document.querySelector('#theme').click()")
    await expect("the theme list opens", "!document.querySelector('#theme-list').hidden && document.querySelector('#theme-list [aria-pressed=true]').dataset.look === 'frost'")
    await tab.js("document.querySelector('#theme-list [data-look=gold]').click()")
    await tab.open(base + "progress.html")
    await expect("the chosen theme is remembered", "document.documentElement.dataset.look === 'gold' && document.documentElement.dataset.theme === 'dark'")
    for old, look in (("dark", "emerald"), ("light", "frost")):       # from before there were three
        await tab.js(f"localStorage.setItem('pylearner-theme', '{old}')")
        await tab.open(base + "progress.html")
        await expect(f"whoever chose {old} gets {look}", f"document.documentElement.dataset.look === '{look}'")

    # Chrome pauses animations in tabs that aren't in front, so turn them off here.
    await tab.send("Emulation.setEmulatedMedia", features=[{"name": "prefers-reduced-motion", "value": "reduce"}])
    # On the home page the menu is a drawer.
    await tab.open(base + "index.html")
    drawer = "getComputedStyle(document.querySelector('#side')).visibility"
    await expect("the drawer starts closed", f"{drawer} === 'hidden' && document.querySelector('#menu').getAttribute('aria-expanded') === 'false'")
    await tab.js("document.querySelector('#menu').click()")
    await expect("the drawer opens", f"{drawer} === 'visible' && document.querySelector('#menu').getAttribute('aria-expanded') === 'true'")
    await tab.js("document.dispatchEvent(new KeyboardEvent('keydown', {key: 'Escape', bubbles: true}))")
    await expect("Escape closes the drawer", f"{drawer} === 'hidden'")
    # Elsewhere it's beside the page: fold it away, unfold a group, and point at a button.
    await tab.open(base + "progress.html")
    left = "document.querySelector('main h1').getBoundingClientRect().left"
    was = await tab.js(left)
    await tab.js("document.querySelector('#menu').click()")
    await expect("the menu folds away", "getComputedStyle(document.querySelector('#side')).visibility === 'hidden' && document.querySelector('#menu').getAttribute('aria-expanded') === 'false'")
    await tab.js("document.querySelector('#side .group summary').click()")
    await tab.open(base + "progress.html")
    await expect("the menu stays folded away on the next page", f"document.documentElement.dataset.menu === 'closed' && {left} < {was}")
    await tab.js("document.querySelector('#menu').click()")
    await tab.open(base + "progress.html")
    await expect("the menu comes back", f"getComputedStyle(document.querySelector('#side')).visibility === 'visible' && {left} === {was}")
    await expect("an unfolded group stays unfolded", "document.querySelector('#side .group').open")
    await tab.js("document.querySelector('#side').scrollTop = 0")
    x, y = await tab.js("(() => { const r = document.querySelector('#side .group a').getBoundingClientRect(); return [r.x + 20, r.y + 10]; })()")
    await tab.send("Input.dispatchMouseEvent", type="mouseMoved", x=x, y=y)
    await expect("a menu button reacts when you point at it", "getComputedStyle(document.querySelector('#side .group a')).backgroundSize === '100% 100%'")

    await tab.open(base + "index.html")
    await program("name = input('Name? ')\nprint('Hello,', name)", "Ana")
    await press(tab, "document.querySelector('.run')")
    await expect("input() reads the Input box", f"{printed} === 'Name? Ana\\nHello, Ana\\n'")
    await program("import time\nprint('go')\nwhile True:\n    pass")
    await tab.js("document.querySelector('.run').click()")
    await expect("Stop appears for a long run", "document.querySelector('.run').textContent === 'Stop'")
    await tab.js("document.querySelector('.run').click()")
    await expect("Stop ends an endless loop", f"{state} === 'Stopped.' && document.querySelector('.run').textContent === 'Run'")
    await program("while True:\n    print('x' * 500)")
    await press(tab, "document.querySelector('.run')")
    await expect("endless printing is cut off", f"{printed}.includes('Stopped: the program printed more than')")
    await program("x = 1")
    await press(tab, "document.querySelector('.run')")
    await expect("a silent program says so", f"{state} === 'The program ran and printed nothing.'")
    await tab.js("document.querySelector('.reset').click()")
    await expect("Undo my changes restores the code", "document.querySelector('.editor textarea').value.startsWith('steps =')")

    # The keyboard: Enter keeps the indent, Tab adds one, Ctrl+Enter runs, Escape then Tab leaves.
    await tab.js("(() => { const a = document.querySelector('.editor textarea'); a.focus(); a.select(); })()")

    async def key(name, code, text="", modifiers=0):
        await tab.send("Input.dispatchKeyEvent", type="keyDown", key=name, code=name, windowsVirtualKeyCode=code, text=text, modifiers=modifiers)
        await tab.send("Input.dispatchKeyEvent", type="keyUp", key=name, code=name, windowsVirtualKeyCode=code, modifiers=modifiers)
    await tab.send("Input.insertText", text="for n in range(2):")
    await key("Enter", 13, "\r")
    await tab.send("Input.insertText", text="print(n)")
    await key("Enter", 13, "\r")
    await key("Tab", 9)
    await key("Tab", 9, modifiers=8)
    await expect("Enter and Tab indent like an editor", "document.querySelector('.editor textarea').value === 'for n in range(2):\\n    print(n)\\n    '")
    await key("Enter", 13, "\r", modifiers=2)
    await expect("Ctrl+Enter runs the code", f"{printed} === '0\\n1\\n'", 30)
    await key("Escape", 27)
    await key("Tab", 9)
    await expect("Escape then Tab leaves the box", "document.activeElement.classList.contains('run')")

    await tab.open(base + page.url)
    await tab.js("document.querySelector('#finish').click()")
    await expect("a lesson can be marked finished", f"store.peek('{page.key}').done")
    await tab.open(base + "progress.html")
    await expect("the progress page shows it", "document.querySelector('[data-progress] td:last-child').textContent === 'Yes'")
    moved = await tab.js("""(() => { const text = store.text(); store.clear(); const gone = !store.peek('%s').done; store.load(text);
      let refused = false; try { store.load('{"version": 1, "lessons": {"1.1": 5}, "code": {}}'); } catch { refused = true; }
      return gone && store.peek('%s').done && refused; })()""" % (page.key, page.key))
    if not moved:
        bad.append("feature: progress can't be saved, erased and loaded again")
    await tab.open(base + "index.html")
    await expect("home offers to carry on", f"!document.querySelector('#continue').hidden && document.querySelector('#continue a').getAttribute('href') === '{page.url}'")
    bad += [f"feature check: {p}" for p in tab.problems]

    # Without a connection to the Python download, the page must say what to do.
    await tab.js('''PYTHON_WORKER = PYTHON_WORKER.replace(/BASE = ".*?"/, 'BASE = "http://127.0.0.1:9/"')''')
    await tab.js("document.querySelector('.run').click()")
    await expect("a failed download is explained", f"{state}.includes(\"couldn't load\") && !document.querySelector('.run').disabled", 20)


# Every colour that text has, on every surface where it's used. The glass is taken where the light behind it is strongest.
CONTRAST = """(() => {
  const root = document.documentElement, pen = document.createElement('canvas').getContext('2d', {willReadFrequently: true});
  const paint = (...layers) => { pen.clearRect(0, 0, 1, 1); for (const [colour, much] of layers) { pen.globalAlpha = much ?? 1; pen.fillStyle = colour; pen.fillRect(0, 0, 1, 1); } return [...pen.getImageData(0, 0, 1, 1).data].slice(0, 3); };
  const light = (rgb) => rgb.map((v) => (v /= 255) <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4).reduce((sum, v, i) => sum + v * [.2126, .7152, .0722][i], 0);
  const bad = [];
  for (const [look, theme] of [['emerald', 'dark'], ['gold', 'dark'], ['frost', 'light']]) {
    Object.assign(root.dataset, {look, theme});
    const css = getComputedStyle(root), v = (name) => css.getPropertyValue('--' + name).trim(), much = +v('glow-strength');
    const test = (text, where, layers) => { const [a, b] = [light(paint([v(text)])), light(paint(...layers))].sort((x, y) => y - x), ratio = (a + .05) / (b + .05);
      if (ratio < 4.5) bad.push(`${look}: ${text} on ${where} is ${ratio.toFixed(2)}`); };
    for (const text of ['ink', 'soft', 'foil', 'go', 'red', 'str', 'num', 'word', 'made', 'note']) for (const where of ['page', 'code', 'sheet']) test(text, where, [[v(where)]]);
    for (const text of ['ink', 'soft', 'red']) test(text, 'band', [[v('band')]]);
    for (const text of ['ink', 'go']) test(text, 'go-wash', [[v('go-wash')]]);
    for (const text of ['ink', 'str', 'num', 'word', 'made']) test(text, 'fresh', [[v('fresh')]]);
    for (const text of ['ink', 'red']) test(text, 'red-wash', [[v('red-wash')]]);
    for (const text of ['foil-1', 'foil-2']) test('foil-ink', text, [[v(text)]]);
    for (const glow of ['glow-a', 'glow-b', 'glow-c']) {
      const room = [[v('page')], [v(glow), much]];
      test('ink', glow, room);
      for (const text of ['ink', 'soft', 'foil']) { test(text, 'glass over ' + glow, [...room, [v('glass')]]); test(text, 'deep glass over ' + glow, [...room, [v('glass-deep')]]); }
    }
  }
  return bad;
})()"""


async def movement(base, pages, bad):
    """The splash, the three looks, and things that glide in. Only a tab in front moves, so it gets its own browser."""
    async with Browser() as browser:
        tab = await browser.tab()
        await tab.size(1280, 900)
        splash = "document.documentElement.dataset.splash"

        async def expect(what, expression, seconds=5):
            if not await tab.until(expression, seconds):
                bad.append(f"movement: {what}")
        lesson = next(p.url for p in pages if p.kind == "lesson")
        await tab.open(base + "index.html")
        await expect("the splash plays on the first page, and ends by itself", f"{splash} === 'done' && getComputedStyle(document.querySelector('.splash')).display === 'none'")
        await tab.open(base + lesson)
        await expect("the splash doesn't play again", f"{splash} === undefined && getComputedStyle(document.querySelector('.splash')).display === 'none'")
        again = "(() => { addEventListener('pagehide', () => localStorage.setItem('pylearner-seen', Date.now() - 31 * 60000)); })()"
        await tab.js(again)
        await tab.open(base + lesson)
        await expect("the splash plays on the next visit", f"{splash} === 'on'", 1)
        await tab.js("window.dispatchEvent(new PointerEvent('pointerdown'))")
        await expect("a click winds the splash forward", f"{splash} === 'done'", 1)

        # Scroll through a few pages of each kind. Nothing may stay hidden, and nothing on the first screen may start hidden.
        some = {"index.html", "progress.html", lesson} | {next(p.url for p in pages if p.kind == kind) for kind in ("how-to", "syntax")}
        some |= {next((p.url for p in pages if p.key == key), lesson) for key in ("3.6", "9.10", "11.1", "12.17")}
        for url in sorted(some):
            await tab.open(base + url)
            if early := await tab.js("[...document.querySelectorAll('.wait')].filter(e => e.getBoundingClientRect().top < innerHeight - 40).length"):
                bad.append(f"movement: {url}: {early} things on the first screen are hidden")
            await tab.js("""new Promise(done => { const down = () => { const at = scrollY; scrollBy({top: innerHeight * .8, behavior: 'instant'}); if (scrollY > at) setTimeout(down, 40); else done(1); }; down(); })""")
            await expect(f"{url}: everything has arrived", "!document.querySelector('.wait, .arrive')", 4)
        await tab.open(base + "index.html")
        await tab.js("scrollTo({top: document.querySelector('#module-6').getBoundingClientRect().top + scrollY, behavior: 'instant'})")
        await expect("module cards stack", "document.querySelectorAll('.card.under').length >= 3")
        missing = {p.url for p in pages} - set(await tab.js("[...document.querySelectorAll('main a')].map(a => a.getAttribute('href'))"))
        if missing:
            bad.append(f"home page: no link to {', '.join(sorted(missing)[:5])}")
        bad += [f"contrast: {line}" for line in await tab.js(CONTRAST)]

        await tab.js(again)
        await tab.send("Emulation.setEmulatedMedia", features=[{"name": "prefers-reduced-motion", "value": "reduce"}])
        await tab.open(base + "index.html")
        await expect("with reduced motion nothing plays or hides", f"{splash} === undefined && !document.querySelector('.wait, .card.pin')")
        bad += [f"movement: {p}" for p in tab.problems]


async def from_disk(browser, bad):
    """The site also has to work when index.html is double-clicked."""
    tab = await browser.tab()
    await tab.open((OUT / "index.html").as_uri())
    await press(tab, "document.querySelector('.run')", 400)
    if await tab.js("document.querySelector('.paper pre').textContent") != "1. read a little\n2. run the code\n3. change it\n":
        bad.append("opened from disk: Run doesn't work: " + await tab.js("document.querySelector('.state').textContent"))
    bad += [f"opened from disk: {p}" for p in tab.problems]


async def main():
    sys.stdout.reconfigure(encoding="utf-8")
    arguments = sys.argv[1:]
    only = {a[7:] for a in arguments if a.startswith("--only=")}
    folder = next((a for a in arguments if not a.startswith("--")), None)
    shots = pathlib.Path(folder) if folder else None
    if shots:
        shots.mkdir(parents=True, exist_ok=True)
    pages, bad, started = load_all(), [], time.time()
    chosen = [p for p in pages if not only or p.key in only or p.key.split(".")[0] in only or p.kind in only]
    keep_packages(chosen)
    urls = ["index.html", "progress.html"] + [p.url for p in chosen]
    tabs = int(next((a[7:] for a in arguments if a.startswith("--tabs=")), 9))
    limits = {"look": asyncio.Semaphore(max(1, tabs * 2 // 3)), "use": asyncio.Semaphore(tabs)}

    async def one(kind, work, what):
        async with limits[kind]:
            try:
                return await work
            except Exception as problem:
                bad.append(f"{what}: check stopped: {type(problem).__name__}: {problem}")

    # Each page has its own address, so they don't share saved progress.
    async with Browser() as browser:
        longest = sorted(chosen, key=lambda p: -len(p.codes) - 2 * len(p.exercises))
        looks = [one("look", look(browser, serve(), u, shots, bad), f"look at {u}") for u in urls]
        uses = [one("use", use(browser, serve(), p, bad), f"use {p.url if p else 'index.html'}") for p in [*longest, None]]
        # These say how quickly something must react, so they come first, while the computer has nothing else to do.
        await one("use", movement(serve(), pages, bad), "movement")
        await one("use", features(browser, serve(), next(p for p in pages if p.kind == "lesson"), bad), "features")
        await one("use", from_disk(browser, bad), "opened from disk")
        ran = (await asyncio.gather(*looks, *uses))[len(looks):]
    print(f"{len(urls)} pages opened at 3 widths, in light and dark, {sum(r or 0 for r in ran)} boxes and "
          f"{sum(len(p.exercises) for p in chosen)} exercises run in the browser, {time.time() - started:.0f} s")
    print("\n".join(["PROBLEMS:"] + bad) if bad else "No problems found")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
