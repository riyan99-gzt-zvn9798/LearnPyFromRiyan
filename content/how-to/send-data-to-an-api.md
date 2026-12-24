---
title: How do I send data to an API?
summary: With `requests.post(address, json=data, timeout=10)`, and then look at the status.
related: 4.7, 7.6, 10.7, how-to/download-a-file
source: GE093 | Python documentation | Python Software Foundation | library, urllib.request | https://docs.python.org/3/library/urllib.request.html
---

## Short answer

```still "With the package requests"
import requests

reply = requests.post("https://api.example.com/orders", json={"product": "tea", "amount": 2}, timeout=10)
reply.raise_for_status()
print(reply.json())
```

- `json=` turns your dictionary into JSON, and says so in the headers.
- `raise_for_status()` gives an error if the answer isn't good. Otherwise you'd go on with an error message as if it were data.
- Always give a `timeout`. Without one, your program may wait for ever.

## Try it

This program starts a small server of its own, and sends something to it. It also shows how to do it without installing anything.

```local send.py "Post, with a key in the header"
import http.server
import json
import threading
from urllib.error import HTTPError
from urllib.request import Request, urlopen


class Shop(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        order = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        allowed = self.headers["Authorization"] == "Bearer secret"
        answer = json.dumps({"id": 1, **order} if allowed else {"error": "wrong key"}).encode()
        self.send_response(201 if allowed else 401)
        self.send_header("Content-Length", str(len(answer)))
        self.end_headers()
        self.wfile.write(answer)

    def log_message(self, *details):
        pass


def send(address, data, key):
    request = Request(address, data=json.dumps(data).encode(), method="POST",
                      headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"})
    try:
        with urlopen(request, timeout=10) as reply:
            return reply.status, json.load(reply)
    except HTTPError as problem:
        return problem.code, json.load(problem)


server = http.server.HTTPServer(("127.0.0.1", 0), Shop)
threading.Thread(target=server.serve_forever, daemon=True).start()
address = f"http://127.0.0.1:{server.server_port}/orders"
print(send(address, {"product": "tea", "amount": 2}, key="secret"))
print(send(address, {"product": "tea", "amount": 2}, key="guess"))
server.shutdown()
```
```output
(201, {'id': 1, 'product': 'tea', 'amount': 2})
(401, {'error': 'wrong key'})
```

Never put a real key in your program. [[how-to/read-a-setting-from-the-environment|Keep it out of your code]].
