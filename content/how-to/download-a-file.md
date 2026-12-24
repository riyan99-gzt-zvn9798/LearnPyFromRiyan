---
title: How do I download a file from the web?
summary: Open the address with `urllib.request.urlopen` and copy it to a file, or use the package `requests`.
related: 7.6, 4.5
source: GE093 | Python documentation | Python Software Foundation | library, urllib.request | https://docs.python.org/3/library/urllib.request.html
source: GE011 | Automate the Boring Stuff with Python | Al Sweigart | chapter 13, Web Scraping | https://automatetheboringstuff.com/3e/chapter13.html
---

## Short answer

```still "Without installing anything"
import shutil
from urllib.request import urlopen

with urlopen("https://example.com/photo.jpg", timeout=30) as reply, open("photo.jpg", "wb") as file:
    shutil.copyfileobj(reply, file)
```

`"wb"` writes the bytes as they are. `copyfileobj` copies in small pieces, so a large file doesn't have to fit in memory.

## Try it

This program first starts a small web server of its own, and then downloads from it. That way it works for everyone.

```local download.py "A complete round"
import functools
import http.server
import shutil
import threading
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import urlopen


def download(address, path):
    try:
        with urlopen(address, timeout=30) as reply, open(path, "wb") as file:
            shutil.copyfileobj(reply, file)
        return f"{path}: {Path(path).stat().st_size} bytes"
    except HTTPError as problem:
        return f"error {problem.code}"


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


Path("shared").mkdir(exist_ok=True)
Path("shared/notes.txt").write_text("Hello from the web!", encoding="utf-8")
server = http.server.HTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory="shared"))
threading.Thread(target=server.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{server.server_port}"

print(download(f"{base}/notes.txt", "notes.txt"))
print(download(f"{base}/missing.txt", "missing.txt"))
server.shutdown()
```
```output
notes.txt: 19 bytes
error 404
```

## With requests

```still "After python -m pip install requests"
import requests

with requests.get(address, stream=True, timeout=30) as reply:
    reply.raise_for_status()
    with open("photo.jpg", "wb") as file:
        for piece in reply.iter_content(100_000):
            file.write(piece)
```
