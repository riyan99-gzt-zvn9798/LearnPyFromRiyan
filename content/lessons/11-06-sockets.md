---
id: 11.6
title: Network programming with sockets
summary: Let two programs talk to each other, on one computer or across the world.
before: bytes (lesson 4.5), threads (lesson 6.12) and asyncio (lesson 6.14)
related: 4.5, 6.12, 6.14, 7.6, 10.1
source: GE093 | Python documentation | Python Software Foundation | Socket programming guide | https://docs.python.org/3/howto/sockets.html
source: GE067 | Learning to Program | Alan Gauld | Network Programming | http://www.alan-g.me.uk/l2p2/tutsocket.htm
source: GE113 | Python Notes for Professionals | GoalKicker.com | the chapters on sockets and client-server communication | https://goalkicker.com/PythonBook/
---

## What it is and when to use it

A **socket** is one end of a line between two programs. What you put in at one end comes out at the other. Everything on the internet works with them: websites, email, games, video calls.

You don't often need sockets yourself. For websites and APIs, there are Flask, FastAPI and `httpx` ([[7.6|lesson 7.6]]), and they do this work for you. You'd use sockets for a game on your own network, for a device that has a language of its own, or to understand what's going on underneath.

## Set it up

There's nothing to install: `socket` and `asyncio` come with Python. A browser doesn't allow sockets, so run the examples on your own computer. The exercises run here.

If Windows asks if Python may use the network: for the examples on this page, it doesn't need to. They only talk within your own computer.

## How it works

Two programs have different parts to play:

- The **server** waits. It has an address (such as `127.0.0.1`, your own computer) and a number, the **port**.
- The **client** calls that address and port.

After that they're equal: both can send and receive.

| Server | Client |
|---|---|
| `bind((host, port))`, `listen()` | |
| `accept()` waits for a call | `connect((host, port))` |
| `recv`, `sendall` | `sendall`, `recv` |
| `close()` | `close()` |

Two things are different from a phone call:

- You send **bytes**, not text. So `encode()` before sending, and `decode()` after receiving.
- It's a **stream**, like water from a tap. If you send "hello" and "bye", the other side may get "hel", "lobye". It doesn't know where one message ends. You have to agree on that together, for instance: each message ends with a new line.

## Examples

### A server and a client

Normally these are two programs, each in its own terminal. Here they're in one file, so that you can see both. The server runs in a thread.

```local shout.py "It sends everything back in capitals"
import socket
import threading


def serve(server):
    line, address = server.accept()                       # wait until someone calls
    with line, line.makefile("r", encoding="utf-8") as incoming:
        for text in incoming:                             # one line at a time
            line.sendall(text.upper().encode())


server = socket.create_server(("127.0.0.1", 0))           # port 0: any free one
host, port = server.getsockname()
threading.Thread(target=serve, args=[server]).start()

with socket.create_connection((host, port), timeout=5) as line:
    with line.makefile("r", encoding="utf-8") as incoming:
        for text in ["hello", "two cups of tea, please", "héé"]:
            line.sendall(f"{text}\n".encode())
            print("sent:", text, "- got:", incoming.readline().strip())
server.close()
```
```output
sent: hello - got: HELLO
sent: two cups of tea, please - got: TWO CUPS OF TEA, PLEASE
sent: héé - got: HÉÉ
```

- `create_server` and `create_connection` do several steps at once. Use those, and not `socket.socket(...)` with everything by hand.
- `makefile` makes a file out of the line, so you can read whole lines. It also collects the pieces for you.
- `sendall` sends everything. Plain `send` may send only a part.
- With `timeout`, you don't wait for ever if nobody answers.

### Speak to a web server

A browser does nothing else than this:

```local web.py "HTTP, by hand"
import http.server
import socket
import threading


class Hello(http.server.BaseHTTPRequestHandler):
    """A small web server, so that the example also works without internet."""

    def do_GET(self):
        body = f"you asked for {self.path}\n".encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *details):
        pass


server = http.server.HTTPServer(("127.0.0.1", 0), Hello)
threading.Thread(target=server.serve_forever, daemon=True).start()

with socket.create_connection(server.server_address, timeout=5) as line:
    line.sendall(b"GET /tea HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n")
    answer = b""
    while piece := line.recv(1024):
        answer += piece

head, _, body = answer.partition(b"\r\n\r\n")
print(head.decode().splitlines()[0])
print(body.decode())
server.shutdown()
```
```output
HTTP/1.0 200 OK
you asked for /tea

```

`recv(1024)` gives *at most* 1024 bytes, and empty bytes when the other side hangs up. That's why it's in a loop. In HTTP, an empty line stands between the head and the content.

### A realistic one: a chat room

With threads, you'd need one for each visitor. With `asyncio`, one program can have thousands of lines open. It has its own functions for this, and they're easier than sockets:

```local chat.py "Everyone hears everyone"
import asyncio


class ChatRoom:
    def __init__(self):
        self.visitors = {}                          # name: writer

    async def tell_everyone(self, text, but=None):
        for name, writer in list(self.visitors.items()):
            if name != but:
                writer.write(f"{text}\n".encode())
                await writer.drain()

    async def welcome(self, reader, writer):
        """One visitor, from the first line (the name) to the last."""
        name = (await reader.readline()).decode().strip()
        if not name or name in self.visitors:
            writer.write(b"choose another name\n")
            writer.close()
            return
        self.visitors[name] = writer
        await self.tell_everyone(f"* {name} came in", but=name)
        try:
            while line := await reader.readline():
                await self.tell_everyone(f"{name}: {line.decode().strip()}", but=name)
        finally:
            del self.visitors[name]
            writer.close()
            await self.tell_everyone(f"* {name} left")


async def visit(port, name):
    reader, writer = await asyncio.open_connection("127.0.0.1", port)
    writer.write(f"{name}\n".encode())
    await writer.drain()
    await asyncio.sleep(0.05)
    return reader, writer


async def main():
    room = ChatRoom()
    server = await asyncio.start_server(room.welcome, "127.0.0.1", 0)
    port = server.sockets[0].getsockname()[1]

    ana_hears, ana = await visit(port, "Ana")
    bo_hears, bo = await visit(port, "Bo")
    ana.write("hi Bo, tea?\n".encode())
    await asyncio.sleep(0.05)
    bo.write("yes please\n".encode())
    await asyncio.sleep(0.05)
    bo.close()
    await asyncio.sleep(0.05)
    ana.close()

    print("Ana heard:", (await ana_hears.read()).decode().splitlines())
    print("Bo heard:", (await bo_hears.read()).decode().splitlines())
    server.close()


asyncio.run(main())
```
```output
Ana heard: ['* Bo came in', 'Bo: yes please', '* Bo left']
Bo heard: ['Ana: hi Bo, tea?']
```

`start_server` calls `welcome` for each visitor, and they all run next to each other. The `finally` takes care that someone who suddenly disappears is taken off the list.

## Common mistakes

### Thinking that one `recv` is one message

It works on your own computer, and goes wrong as soon as it's busy, or far away. So always agree how a message ends: with a new line, or by sending its length first.

### Waiting for each other

The client waits for an answer, and the server for the rest of the question. Nothing happens any more. Perhaps you forgot the new line at the end, or `drain`. Always set a `timeout`, so that you get an error instead of silence.

### Letting the whole world in

`127.0.0.1` can only be reached from your own computer. With `0.0.0.0`, everyone on your network can come in. Do that only if you mean to, and never trust what you receive. Above all, never use `pickle` for it ([[how-to/save-objects-to-a-file|how to save objects]]): that can run code of a stranger.

### "Address already in use"

Another program has that port, or your previous server is still running. Stop it, or take another port.

## Exercises

::: exercise split-lines "Cut the stream into messages"
Write the class `Messages`. `feed(data)` gets a piece of the stream (bytes), and returns a list of the messages that are now complete, as texts. A message ends with `\n`. What's left over waits for the next piece. A letter such as é can be cut in two!

```starter
class Messages:
    def feed(self, data):
        return data.decode().split("\n")

messages = Messages()
print(messages.feed(b"hel"))
print(messages.feed(b"lo\nbye\nsee"))
```
hint: Collect the bytes in `self.rest`, and only decode complete messages.
hint: `*complete, self.rest = (self.rest + data).split(b"\n")`
```solution
class Messages:
    def __init__(self):
        self.rest = b""

    def feed(self, data):
        *complete, self.rest = (self.rest + data).split(b"\n")
        return [message.decode() for message in complete]

messages = Messages()
print(messages.feed(b"hel"))
print(messages.feed(b"lo\nbye\nsee"))
```

```tests
_m = Messages()
# In pieces
assert _m.feed(b"hel") == [], "'hel' isn't a complete message yet."
assert _m.feed(b"lo\nbye\nsee") == ["hello", "bye"], "Now 'hello' and 'bye' are complete, and 'see' has to wait."
assert _m.feed(b" you\n") == ["see you"]
# An empty message, and nothing
assert _m.feed(b"\n") == [""] and _m.feed(b"") == []
# A letter that's cut in two
_b = "né\n".encode()
assert _m.feed(_b[:2]) == [] and _m.feed(_b[2:]) == ["né"], "The letter é is two bytes. Only decode complete messages."
# Two lines at the same time
_x, _y = Messages(), Messages()
_x.feed(b"a")
assert _y.feed(b"b\n") == ["b"], "Two objects mix up their messages."
# Byte by byte
assert [_t for _i in b"one\ntwo\n" for _t in _x.feed(bytes([_i]))] == ["aone", "two"]
```
```wrong
class Messages:
    def __init__(self):
        self.rest = ""

    def feed(self, data):
        *complete, self.rest = (self.rest + data.decode()).split("\n")
        return complete
```
:::

::: exercise parse-request "Read a request"
Write `parse(request)`, which takes apart an HTTP request (bytes). It returns `(method, path, headers, body)`. `headers` is a dictionary with the names in small letters, and `body` is bytes. If the first line doesn't have three parts, it raises a `ValueError`.

```starter
def parse(request):
    return request.split()

print(parse(b"GET /tea HTTP/1.1\r\nHost: localhost\r\n\r\n"))
```
hint: `head, _, body = request.partition(b"\r\n\r\n")`
hint: The first line of the head is `method path version`. The others are `Name: value`, and a value may have a colon in it, too.
```solution
def parse(request):
    head, _, body = request.partition(b"\r\n\r\n")
    first, *lines = head.decode().split("\r\n")
    parts = first.split(" ")
    if len(parts) != 3:
        raise ValueError(f"not a request: {first!r}")
    headers = {}
    for line in lines:
        name, _, value = line.partition(":")
        headers[name.strip().lower()] = value.strip()
    return parts[0], parts[1], headers, body

print(parse(b"GET /tea HTTP/1.1\r\nHost: localhost\r\n\r\n"))
```

```tests
_r = parse(b"POST /order?x=1 HTTP/1.1\r\nHost: shop.example:8000\r\nCONTENT-length:  5\r\n\r\na\r\n\r\nb")
# The first line
assert _r[:2] == ("POST", "/order?x=1"), f"The method and path are {_r[:2]}."
# The headers
assert _r[2] == {"host": "shop.example:8000", "content-length": "5"}, f"The headers are {_r[2]}."
# The body, even with an empty line in it
assert _r[3] == b"a\r\n\r\nb", f"The body is {_r[3]}."
# Without headers or body
assert parse(b"GET / HTTP/1.1\r\n\r\n") == ("GET", "/", {}, b"")
# Nonsense
for _x in [b"hello\r\n\r\n", b"\x00"]:
    try:
        parse(_x)
    except ValueError:
        continue
    raise AssertionError(f"{_x} should give a ValueError.")
```
```wrong
def parse(request):
    parts = request.split(b"\r\n\r\n")
    first, *lines = parts[0].decode().split("\r\n")
    method, path, version = first.split(" ")
    headers = {}
    for line in lines:
        name, value = line.split(": ")
        headers[name.lower()] = value
    return method, path, headers, parts[1]
```
:::

## Where to go next

- Split `chat.py` into two programs, a server and a client, and chat with someone on your own network.
- Read [Streams](https://docs.python.org/3/library/asyncio-stream.html) in the official documentation.
- For a chat on a web page, look at WebSockets. FastAPI has them built in.
