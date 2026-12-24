---
id: 11.13
title: Other web frameworks: Pyramid and Tornado
summary: Two more ways to build a site, and when you'd choose them.
before: Flask (lessons 10.2 and 10.3), and asyncio (lesson 6.14) for Tornado
related: 6.14, 10.1, 10.2, 10.7, 11.6
source: PR001 | Quick Tutorial for Pyramid | the Pylons Project | 01: Single-File Web Applications, and 11: Dispatching URLs To Views With Routing | https://docs.pylonsproject.org/projects/pyramid/en/latest/quick_tutorial/hello_world.html
---

## What it is and when to use it

Module 10 has the three frameworks that are used most. These two are less well known, but you may well meet them at work.

- **Pyramid** lies between Flask and Django. You begin with one file, and choose all the parts yourself. It's strong in large apps with complicated rules about who may do what.
- **Tornado** is a framework and a server in one. It was among the first that could keep thousands of lines open at the same time: for chats, live scores and notebooks. (Jupyter is built with it.)

If you begin something new, Flask, FastAPI or Django is mostly the better choice: there are more examples and more people who know them. Learn these if there's already a program that uses them.

## Set it up

```still "In your virtual environment"
python -m pip install pyramid tornado webtest
```

`webtest` is a test client for Pyramid. When it starts, Pyramid 2.1 may give a warning about `pkg_resources`. It's meant for its makers, and you can ignore it.

Run the examples on your own computer. The exercises run here.

## Examples

### Pyramid

In Flask, the address stands above the function. In Pyramid, you make a list of **routes** with names, and then say which **view** belongs to which name. That keeps the order of the addresses in one place.

```local shop.py "A small shop with Pyramid"
from pyramid.config import Configurator
from pyramid.httpexceptions import HTTPNotFound, HTTPSeeOther
from pyramid.view import view_config

teas = {1: "Green", 2: "Mint"}


@view_config(route_name="teas", renderer="json")
def show_all(request):
    return {"teas": list(teas.values())}


@view_config(route_name="tea", renderer="json")
def show_one(request):
    number = int(request.matchdict["number"])
    if number not in teas:
        raise HTTPNotFound("no such tea")
    return {"name": teas[number], "link": request.route_path("tea", number=number)}


@view_config(route_name="teas", request_method="POST")
def add(request):
    number = max(teas) + 1
    teas[number] = request.POST["name"]
    return HTTPSeeOther(request.route_path("tea", number=number))


def make_app():
    with Configurator() as config:
        config.add_route("teas", "/teas")
        config.add_route("tea", r"/teas/{number:\d+}")
        config.scan(__name__)
        return config.make_wsgi_app()


if __name__ == "__main__":
    from webtest import TestApp

    browser = TestApp(make_app())
    print(browser.get("/teas").json)
    reply = browser.post("/teas", {"name": "Ginger"})
    print(reply.status, reply.location)
    print(reply.follow().json)
    print(browser.get("/teas/9", status=404).status)
```
```output
{'teas': ['Green', 'Mint']}
303 See Other http://localhost/teas/3
{'name': 'Ginger', 'link': '/teas/3'}
404 Not Found
```

- `config.scan` looks for all functions with `@view_config`.
- One address can have several views, for instance one for GET and one for POST.
- `renderer="json"` turns your dictionary into JSON. For a page, you write the name of a template there.
- `make_wsgi_app()` gives the object that a server program wants ([[10.15|lesson 10.15]]). To try it in your browser: `from waitress import serve`, and then `serve(make_app(), port=6543)`.

### Tornado

In Tornado, each address has a class, a *handler*, with a method for each kind of request. Those may be `async`.

```local live.py "A page and an open line, with Tornado"
import asyncio

import tornado
from tornado.httpclient import AsyncHTTPClient
from tornado.httpserver import HTTPServer
from tornado.testing import bind_unused_port
from tornado.web import Application, HTTPError, RequestHandler
from tornado.websocket import WebSocketHandler, websocket_connect

scores = {"red": 0, "blue": 0}


class ScoreHandler(RequestHandler):
    def get(self, team):
        if team not in scores:
            raise HTTPError(404)
        self.write({"team": team, "score": scores[team]})

    async def post(self, team):
        scores[team] += 1
        for line in LiveHandler.lines:
            await line.write_message(f"{team} has {scores[team]}")
        self.set_status(204)


class LiveHandler(WebSocketHandler):
    """An open line to each visitor, on which the server can speak at any moment."""

    lines = set()

    def open(self):
        self.lines.add(self)

    def on_close(self):
        self.lines.discard(self)


def make_app():
    return Application([(r"/scores/(\w+)", ScoreHandler), (r"/live", LiveHandler)])


async def main():
    socket, port = bind_unused_port()
    server = HTTPServer(make_app())
    server.add_sockets([socket])

    visitor = await websocket_connect(f"ws://127.0.0.1:{port}/live")
    client = AsyncHTTPClient()
    for team in ["red", "blue", "red"]:
        await client.fetch(f"http://127.0.0.1:{port}/scores/{team}", method="POST", body="")
    for _ in range(3):
        print("the visitor hears:", await visitor.read_message())
    reply = await client.fetch(f"http://127.0.0.1:{port}/scores/red")
    print(reply.code, reply.body.decode())
    visitor.close()
    server.stop()


asyncio.run(main())
```
```output
the visitor hears: red has 1
the visitor hears: blue has 1
the visitor hears: red has 2
200 {"team": "red", "score": 2}
```

Normally a browser asks, and the server answers. With a **WebSocket**, the line stays open, and the server can say something by itself. The visitor doesn't have to reload the page. The example plays both parts: the server and two clients. For a real server, you'd write `make_app().listen(8888)` and then `await asyncio.Event().wait()`.

The addresses are regular expressions. What's between round brackets goes to the method as an argument.

## The same page in five frameworks

| | The address | The view gets |
|---|---|---|
| Flask | `/teas/<int:n>` | `n` |
| FastAPI | `/teas/{n}` | `n: int` |
| Django | `teas/<int:n>/` | `request, n` |
| Pyramid | `/teas/{n}` | `request` |
| Tornado | `/teas/(\d+)` | `self, n` |

In Flask and FastAPI, the address stands above the function. In the other three, it's in a list. Flask and FastAPI make JSON out of what you return, Django wants an `HttpResponse`, Pyramid gives your dictionary to a renderer, and in Tornado you write the answer with `self.write`.

Once you know what a request, a route and a template are ([[10.1|lesson 10.1]]), a new framework takes you a day, and not a month.

## Common mistakes

### Something slow in Tornado

As in every `async` program, one slow line holds up all the visitors. Use `await` with a library that supports it, or `await asyncio.to_thread(slow_function)`.

### The order of routes in Pyramid

The first route that fits wins. If `/teas/{name}` comes before `/teas/new`, nobody ever gets to the second one.

### Old examples

You'll find examples for Tornado with `@gen.coroutine` and `yield`. That's how it was done before Python had `async` and `await`. It still works, but write it the new way.

## Exercises

::: exercise own-router "Your own list of routes"
What does a framework do with `/teas/{number}`? Write `match(pattern, path)`. It returns a dictionary with the parts between braces, or `None` if the path doesn't fit. A part between braces fits everything except a `/`, and not nothing. So `match("/teas/{number}", "/teas/7")` gives `{"number": "7"}`.

```starter
def match(pattern, path):
    return {} if pattern == path else None

print(match("/teas/{number}", "/teas/7"))
```
hint: Cut both at each `/`. If there aren't equally many pieces, it doesn't fit.
hint: Then compare them two by two with `zip`.
```solution
def match(pattern, path):
    wanted, given = pattern.split("/"), path.split("/")
    if len(wanted) != len(given):
        return None
    found = {}
    for want, piece in zip(wanted, given):
        if want.startswith("{") and want.endswith("}"):
            if not piece:
                return None
            found[want[1:-1]] = piece
        elif want != piece:
            return None
    return found

print(match("/teas/{number}", "/teas/7"))
```

```tests
# One part
assert match("/teas/{number}", "/teas/7") == {"number": "7"}, f"I got {match('/teas/{number}', '/teas/7')}."
# More parts, and none
assert match("/{shop}/teas/{number}", "/leaf/teas/12") == {"shop": "leaf", "number": "12"}
assert match("/about", "/about") == {}, "Without braces, it's an empty dictionary if it fits."
# It doesn't fit
for _p, _q in [("/teas/{number}", "/pies/7"), ("/teas/{number}", "/teas"), ("/teas/{number}", "/teas/7/edit"), ("/about", "/about/me")]:
    assert match(_p, _q) is None, f"{_q} doesn't fit {_p}, but I got {match(_p, _q)}."
# An empty part
assert match("/teas/{number}", "/teas/") is None, "The part between braces can't be empty."
# Special signs in the pattern
assert match("/a.b/{x}", "/aXb/1") is None, "A dot in the pattern is an ordinary dot."
```
```wrong
import re

def match(pattern, path):
    found = re.fullmatch(re.sub(r"\{(\w+)\}", r"(?P<\1>.*)", pattern), path)
    return found.groupdict() if found else None
```
:::

## Where to go next

- The [Quick Tutorial for Pyramid](https://docs.pylonsproject.org/projects/pyramid/en/latest/quick_tutorial/) goes on with templates, forms, a database and signing in.
- The [user's guide of Tornado](https://www.tornadoweb.org/en/stable/guide.html) begins with a program that visits many web pages at once.
- FastAPI has WebSockets as well, and more people use it.
