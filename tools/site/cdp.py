"""A small driver for headless Chrome, used by browser_check.py.

Talks to Chrome over its DevTools protocol. Needs the `websockets` package and
Chrome or Edge. Chrome runs with its own empty profile, never the user's.
"""
import asyncio, contextlib, json, os, pathlib, shutil, subprocess, tempfile, time, urllib.request

import websockets

BROWSERS = [
    os.environ.get("CHROME", ""),
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "/usr/bin/google-chrome", "/usr/bin/chromium",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
]


class Browser:
    """Use as `async with Browser() as b:` then `tab = await b.tab()`."""

    async def __aenter__(self):
        exe = next((p for p in BROWSERS if p and pathlib.Path(p).exists()), None)
        if not exe:
            raise SystemExit("No Chrome or Edge found. Set the CHROME environment variable to its path.")
        self.profile = tempfile.mkdtemp(prefix="pylearner-chrome-")
        self.process = subprocess.Popen(
            [exe, "--headless=new", "--remote-debugging-port=0", f"--user-data-dir={self.profile}",
             "--no-first-run", "--disable-gpu", "--hide-scrollbars", "--mute-audio", "about:blank"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        port_file = pathlib.Path(self.profile, "DevToolsActivePort")
        for _ in range(150):
            if port_file.exists() and len(port_file.read_text().split()) == 2:
                break
            await asyncio.sleep(0.1)
        else:
            raise SystemExit("Chrome did not start.")
        self.port = port_file.read_text().split()[0]
        return self

    async def __aexit__(self, *exc):
        self.process.terminate()
        self.process.wait(10)
        shutil.rmtree(self.profile, ignore_errors=True)

    async def tab(self):
        request = urllib.request.Request(f"http://127.0.0.1:{self.port}/json/new?about:blank", method="PUT")
        info = json.loads(await asyncio.to_thread(lambda: urllib.request.urlopen(request).read()))
        socket = await websockets.connect(info["webSocketDebuggerUrl"], max_size=None)
        tab = Tab(socket)
        for domain in ("Page", "Runtime", "Network", "Log"):
            await tab.send(f"{domain}.enable")
        return tab


class Tab:
    def __init__(self, socket):
        self.socket, self.waiting, self.number = socket, {}, 0
        self.problems = []          # console errors, exceptions, failed requests
        self.loaded = asyncio.Event()
        self.urls = {}
        self.reader = asyncio.create_task(self._read())

    async def _read(self):
        with contextlib.suppress(websockets.ConnectionClosed):   # the browser was closed
            async for raw in self.socket:
                self._hear(json.loads(raw))

    def _hear(self, message):
        if "id" in message:
            self.waiting.pop(message["id"]).set_result(message)
            return
        name, p = message["method"], message["params"]
        if name == "Page.loadEventFired":
            self.loaded.set()
        elif name == "Runtime.exceptionThrown":
            d = p["exceptionDetails"]
            self.problems.append("exception: " + d.get("exception", {}).get("description", d["text"])[:300])
        elif name == "Runtime.consoleAPICalled" and p["type"] in ("error", "warning", "assert"):
            self.problems.append(f"console {p['type']}: " + " ".join(str(a.get("value", a.get("description", ""))) for a in p["args"])[:300])
        elif name == "Log.entryAdded" and p["entry"]["level"] in ("error", "warning"):
            self.problems.append(f"log {p['entry']['level']}: {p['entry']['text'][:300]} {p['entry'].get('url', '')}")
        elif name == "Network.requestWillBeSent":
            self.urls[p["requestId"]] = p["request"]["url"]
        elif name == "Network.responseReceived" and p["response"]["status"] >= 400:
            self.problems.append(f"HTTP {p['response']['status']}: {p['response']['url']}")
        elif name == "Network.loadingFailed" and not p.get("canceled"):
            self.problems.append(f"failed request: {p['errorText']} {self.urls.get(p['requestId'], '')}")

    async def send(self, method, **params):
        self.number += 1
        future = self.waiting[self.number] = asyncio.get_running_loop().create_future()
        await self.socket.send(json.dumps({"id": self.number, "method": method, "params": params}))
        reply = await asyncio.wait_for(future, 120)
        if "error" in reply:
            raise RuntimeError(f"{method}: {reply['error']['message']}")
        return reply["result"]

    async def size(self, width, height, phone=False):
        await self.send("Emulation.setDeviceMetricsOverride", width=width, height=height,
                        deviceScaleFactor=2 if phone else 1, mobile=phone)
        await self.send("Emulation.setTouchEmulationEnabled", enabled=phone)

    async def scheme(self, value):
        await self.send("Emulation.setEmulatedMedia", features=[{"name": "prefers-color-scheme", "value": value}])

    async def open(self, url):
        self.loaded.clear()
        await self.send("Page.navigate", url=url)
        await asyncio.wait_for(self.loaded.wait(), 60)

    async def js(self, expression):
        """Run JavaScript in the page and return its value. Promises are awaited."""
        r = await self.send("Runtime.evaluate", expression=expression, awaitPromise=True, returnByValue=True)
        if "exceptionDetails" in r:
            d = r["exceptionDetails"]
            raise RuntimeError(d.get("exception", {}).get("description", d["text"]))
        return r["result"].get("value")

    async def until(self, expression, seconds=60):
        end = time.time() + seconds
        while time.time() < end:
            if await self.js(expression):
                return True
            await asyncio.sleep(0.15)
        return False

    async def shot(self, path, full=False):
        params = {"format": "png"}
        if full:
            m = (await self.send("Page.getLayoutMetrics"))["cssContentSize"]
            params |= {"captureBeyondViewport": True,
                       "clip": {"x": 0, "y": 0, "width": m["width"], "height": m["height"], "scale": 1}}
        import base64
        pathlib.Path(path).write_bytes(base64.b64decode((await self.send("Page.captureScreenshot", **params))["data"]))
