---
title: How do I share a folder on my network?
summary: Run `python -m http.server` in that folder, and open the address on the other computer.
related: 4.12, 10.1, 11.6, 12.16
source: GE093 | Python documentation | Python Software Foundation | library, http.server | https://docs.python.org/3/library/http.server.html#command-line-interface
---

## Short answer

Open a terminal in the folder, and type:

```still "On your computer"
python -m http.server 8000
```

On another computer or a phone in the same network, open `http://192.168.1.23:8000`, with the address of *your* computer in it. You see a list of the files, and can download them. Stop it with Ctrl+C.

You find your address with `ipconfig` on Windows, and in the network settings on a Mac or Linux. If it doesn't work, the firewall of your computer probably asks for permission first.

**Everyone** in that network can see everything in that folder. So don't do this in a café, and never in a folder with something private in it. It's also not meant for a real website ([[10.15|lesson 10.15]]).

## Only for yourself

To look at a website that you're making, you don't have to share it:

```still "Only on this computer"
python -m http.server 8000 --bind 127.0.0.1 --directory site
```

## From a program

```local share.py "One file, and one visitor"
import functools
import http.server
import threading
from pathlib import Path
from urllib.request import urlopen

Path("shared").mkdir()
Path("shared/menu.txt").write_text("tea and pie", encoding="utf-8")


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *details):
        pass


handler = functools.partial(Quiet, directory="shared")
with http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
    threading.Thread(target=server.serve_forever, daemon=True).start()
    with urlopen(f"http://127.0.0.1:{server.server_port}/menu.txt", timeout=5) as reply:
        print(reply.read().decode())
    server.shutdown()
```
```output
tea and pie
```
