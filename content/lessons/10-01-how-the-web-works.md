---
id: 10.1
title: How the web works
summary: What happens between typing an address and seeing a page.
before: functions, dictionaries, JSON (lesson 4.7) and getting data from the web (lesson 7.6)
related: 4.7, 7.6, 10.2, 10.5, 10.7
source: DJ018 | Django Web Framework (Python) | MDN contributors | Client-server overview | https://developer.mozilla.org/en-US/docs/Learn_web_development/Extensions/Server-side/First_steps/Client-Server_overview
source: DJ004 | Django Girls Tutorial | Django Girls | How the Internet works | https://tutorial.djangogirls.org/en/how_the_internet_works/
---

## What it is and when to use it

You type `example.com/tea` and press Enter. A moment later there's a page. In between, two programs had a very short conversation:

- Your browser, the **client**, sent a **request**: "I'd like to have /tea, please".
- A program on another computer, the **server**, sent back a **response**: "Here you are", with the page.

That's all. Every website, every app on your phone, and every service works like this: question, answer, done. The server then forgets who you were.

In this module you write the server's side. Frameworks such as Flask, FastAPI and Django take care of the boring parts, but they all speak this same language: **HTTP**. If you know what's in a request and in a response, you understand all three of them. So this lesson uses no framework at all.

## The syntax

### A request

```still "What your browser really sends"
GET /search?q=green+tea&page=2 HTTP/1.1
Host: shop.example.com
Accept: text/html
Cookie: visitor=8f3a
```

- **GET** is the **method**: what do you want to do?
- `/search` is the **path**: which page?
- `q=green+tea&page=2` is the **query**: details of your question.
- The lines below are **headers**: extra information.

With a form, or with an app that sends data, there's also a **body**, below an empty line.

| Method | For | Changes something? |
|---|---|---|
| `GET` | read | no |
| `POST` | add something, send a form | yes |
| `PUT`, `PATCH` | replace or change something | yes |
| `DELETE` | remove something | yes |

### A response

```still "What comes back"
HTTP/1.1 200 OK
Content-Type: text/html; charset=utf-8
Set-Cookie: visitor=8f3a; HttpOnly

<h1>Green tea</h1>
```

A **status code** (200 means: fine), headers, an empty line, and the body: HTML for a page, or JSON for an app. [[7.6|Lesson 7.6]] has the most important codes.

### Cookies

The server forgets you after every answer. A **cookie** is how it recognises you. The server sends a small piece of text along (`Set-Cookie`), and from then on your browser adds it to each request (`Cookie`). Logging in works like that.

## See it happen

```picture "Sending in a form"
---
def talk(rows, note):
    pic = Picture()
    pic.cell(0, 0, 80, 30, "browser", "a")
    pic.cell(190, 0, 80, 30, "server", "b")
    y = 58
    for direction, text, look in rows:
        if direction == ">":
            pic.line(40, y, 228, y, look, arrow=True)
        else:
            pic.line(230, y, 42, y, look, arrow=True)
        pic.text(135, y - 7, text, middle=True)
        y += 34
    pic.line(40, 30, 40, 196, "dim")
    pic.line(230, 30, 230, 196, "dim")
    pic.text(0, 218, note, "dim")
    pic.width, pic.height = 275, 224
    return pic
A = [(">", "GET /order", "now")]
B = [(">", "GET /order", ""), ("<", "200 + form", "now")]
C = [(">", "GET /order", ""), ("<", "200 + form", ""), (">", "POST name=Ana", "now")]
D = C[:2] + [(">", "POST name=Ana", ""), ("<", "303 to /thanks", "now")]
E = D[:3] + [("<", "303 to /thanks", ""), (">", "GET /thanks", "now"), ]
steps = [talk(A, "you type the address"), talk(B, "you see an empty form"), talk(C, "you press Send"),
         talk(D, "saved! look at /thanks"), talk(E, "the browser goes there")]
---
- The browser asks for the page with the form.
- The server answers with status 200 and the HTML. That's the end of the first conversation.
- You fill in the form. The browser sends what you typed in the body of a POST.
- The server saves it. It doesn't answer with a page, but with "look over there": a **redirect**.
- The browser asks for that page by itself. If you now press F5, it only repeats this GET, and your order isn't sent twice.
```

## Examples

### Take a request apart

```python "From text to parts"
from urllib.parse import parse_qs, urlsplit

raw = """POST /search?page=2 HTTP/1.1
Host: shop.example.com
Content-Type: application/x-www-form-urlencoded
Cookie: visitor=8f3a; theme=dark

q=green+tea&size=large"""

head, _, body = raw.partition("\n\n")
first, *lines = head.split("\n")
method, address, version = first.split()
headers = dict(line.split(": ", 1) for line in lines)

print(method, urlsplit(address).path)
print("query:", parse_qs(urlsplit(address).query))
print("form:", parse_qs(body))
print("cookies:", dict(pair.split("=") for pair in headers["Cookie"].split("; ")))
```
```output
POST /search
query: {'page': ['2']}
form: {'q': ['green tea'], 'size': ['large']}
cookies: {'visitor': '8f3a', 'theme': 'dark'}
```

It's only text. A framework does exactly this for you, and also handles all the exceptions. Everything that comes in is **text**, by the way: the 2 is `"2"`.

### A server is a function

```python "The smallest web app"
def app(environ, start_response):
    path = environ["PATH_INFO"]
    pages = {"/": "<h1>Welcome</h1>", "/tea": "<h1>Tea</h1><p>2.50</p>"}
    if path in pages:
        start_response("200 OK", [("Content-Type", "text/html; charset=utf-8")])
        return [pages[path].encode()]
    start_response("404 Not Found", [("Content-Type", "text/plain")])
    return [b"There's nothing here"]

def visit(app, path):
    """Pretend to be a browser."""
    def start_response(status, headers):
        print(status, dict(headers))
    print(b"".join(app({"PATH_INFO": path, "REQUEST_METHOD": "GET"}, start_response)).decode())

visit(app, "/tea")
visit(app, "/cola")
```
```output
200 OK {'Content-Type': 'text/html; charset=utf-8'}
<h1>Tea</h1><p>2.50</p>
404 Not Found {'Content-Type': 'text/plain'}
There's nothing here
```

This way of working is called **WSGI**. It's an agreement between Python programs and web servers: the server calls a function with the request, and gets the response back. Flask and Django apps are such functions, with a great deal of comfort around it. (FastAPI uses the async version, ASGI.)

You can run this one for real. `wsgiref` comes with Python: `make_server("127.0.0.1", 8000, app).serve_forever()`, and then open `http://127.0.0.1:8000/tea`. The address `127.0.0.1` is always your own computer, and 8000 is the **port**: the number of the door behind which your program is listening.

### Remember someone

```python "With a cookie"
import secrets

carts = {}                                       # what the server remembers

def handle(cookies, product=None):
    """Returns (text, headers)."""
    visitor = cookies.get("visitor")
    headers = {}
    if visitor not in carts:
        visitor = secrets.token_hex(8)
        carts[visitor] = []
        headers["Set-Cookie"] = f"visitor={visitor}; HttpOnly; Secure; SameSite=Lax"
    if product:
        carts[visitor].append(product)
    return f"In your basket: {', '.join(carts[visitor]) or 'nothing'}", headers

browser = {}                                     # what the browser remembers
for product in [None, "tea", "cake"]:
    text, headers = handle(browser, product)
    if "Set-Cookie" in headers:
        browser["visitor"] = headers["Set-Cookie"].split(";")[0].split("=")[1]
        print("(new cookie)")
    print(text)

print("Someone else:", handle({})[0])
```
```output
(new cookie)
In your basket: nothing
In your basket: tea
In your basket: tea, cake
Someone else: In your basket: nothing
```

The basket isn't in the cookie, only a number that nobody can guess. `HttpOnly` means that scripts on the page can't read it, `Secure` that it only travels over https, and `SameSite` that other websites can't misuse it.

### A realistic one: a small service

```python "GET, POST and DELETE, in JSON"
import json
from itertools import count

notes, numbers = {1: "call Bo"}, count(2)

def service(method, path, body=""):
    """Returns (status, JSON text)."""
    parts = path.strip("/").split("/")
    if parts[0] != "notes" or len(parts) > 2:
        return 404, json.dumps({"error": "not found"})

    if len(parts) == 1:
        if method == "GET":
            return 200, json.dumps(notes)
        if method == "POST":
            try:
                text = json.loads(body)["text"]
            except (json.JSONDecodeError, KeyError, TypeError):
                return 400, json.dumps({"error": 'send something like {"text": "..."}'})
            number = next(numbers)
            notes[number] = text
            return 201, json.dumps({"id": number, "text": text})
        return 405, json.dumps({"error": f"{method} isn't allowed here"})

    if not parts[1].isdigit() or int(parts[1]) not in notes:
        return 404, json.dumps({"error": "no such note"})
    if method == "DELETE":
        del notes[int(parts[1])]
        return 204, ""
    return 200, json.dumps({"id": int(parts[1]), "text": notes[int(parts[1])]})

for request in [("GET", "/notes"), ("POST", "/notes", '{"text": "buy tea"}'), ("GET", "/notes/2"),
                ("DELETE", "/notes/1"), ("GET", "/notes/1"), ("POST", "/notes", "oops")]:
    print(*request[:2], "->", *service(*request))
```
```output
GET /notes -> 200 {"1": "call Bo"}
POST /notes -> 201 {"id": 2, "text": "buy tea"}
GET /notes/2 -> 200 {"id": 2, "text": "buy tea"}
DELETE /notes/1 -> 204 
GET /notes/1 -> 404 {"error": "no such note"}
POST /notes -> 400 {"error": "send something like {\"text\": \"...\"}"}
```

This style is called **REST**: an address is a *thing* (`/notes/2`), and the method says what you want to do with it. So you don't need an address such as `/delete_note?id=2`. Each kind of mistake has its own status, so that the other program knows what to do.

> **Try this:** add `PUT /notes/2`, which replaces the text. Which status do you return if the note doesn't exist?

## Common mistakes

### Changing something with GET

A link such as `/delete?id=3` is dangerous. Search engines and browsers follow links by themselves, also to have them ready beforehand. GET is for looking only. Use POST or DELETE for everything that changes something.

### Trusting what comes in

```python wrong "Someone else types a script"
name = "<script>steal()</script>"
print(f"<p>Hello, {name}</p>")
```
```output
<p>Hello, <script>steal()</script></p>
```

If you put this on a page, the browser of every visitor runs that script. This is called **XSS**. Escape what comes from outside, and it's just text again:

```python fixed "It's harmless text"
from html import escape

name = "<script>steal()</script>"
print(f"<p>Hello, {escape(name)}</p>")
```
```output
<p>Hello, &lt;script&gt;steal()&lt;/script&gt;</p>
```

Templates in Flask and Django do that by themselves ([[10.3|lesson 10.3]]).

### Hiding something in the page

`<input type="hidden" name="price" value="18">` isn't secret, and not safe either. Anyone can change it to 1 with the tools in the browser. Check everything on the server: look the price up there.

### Password in the address

What's in the address ends up in the history, in log files, and in the address bar for everyone to see. Send it in the body of a POST, and always over https.

## Exercises

::: exercise parse-query "Take the query apart"
Write `read_query(address)`. It returns a dictionary with the parts of the query. `/find?q=green+tea&page=2` gives `{"q": "green tea", "page": "2"}`. If a name occurs twice, the last one counts. An address without a query gives an empty dictionary.

```starter
def read_query(address):
    return {}

print(read_query("/find?q=green+tea&page=2"))
```
hint: `urlsplit(address).query` gives the part behind the `?`.
hint: `parse_qsl(...)` gives a list of pairs, and `dict(...)` makes a dictionary of it.
```solution
from urllib.parse import parse_qsl, urlsplit

def read_query(address):
    return dict(parse_qsl(urlsplit(address).query))

print(read_query("/find?q=green+tea&page=2"))
```

```tests
# Two parts, with a space
assert read_query("/find?q=green+tea&page=2") == {"q": "green tea", "page": "2"}, f"I got {read_query('/find?q=green+tea&page=2')}."
# Special signs
assert read_query("/f?q=a%26b%3Dc") == {"q": "a&b=c"}, f"For a%26b%3Dc I got {read_query('/f?q=a%26b%3Dc')}."
# Twice the same name, and no query
assert read_query("/f?x=1&x=2") == {"x": "2"} and read_query("/about") == {}
```
```wrong
def read_query(address):
    _, _, query = address.partition("?")
    return dict(part.split("=") for part in query.replace("+", " ").split("&") if part)
```
:::

::: exercise status-for "The right status"
Write `status(method, exists, allowed)`. Return the right code for a request about one thing:

- not allowed: 403
- it doesn't exist: 404
- `GET`: 200, `DELETE`: 204
- any other method: 405

Check them in this order.

```starter
def status(method, exists, allowed):
    return 200

print(status("GET", True, True))
```
hint: Four `if`s below each other, each with a `return`.
```solution
def status(method, exists, allowed):
    if not allowed:
        return 403
    if not exists:
        return 404
    return {"GET": 200, "DELETE": 204}.get(method, 405)

print(status("GET", True, True))
```

```tests
# Everything's fine
assert status("GET", True, True) == 200 and status("DELETE", True, True) == 204
# Not there
assert status("GET", False, True) == 404
# Not allowed goes first
assert status("GET", False, False) == 403, "If someone isn't allowed, don't tell them whether it exists."
# Another method
assert status("POST", True, True) == 405, f"For POST I got {status('POST', True, True)}."
```
```wrong
def status(method, exists, allowed):
    if not exists:
        return 404
    if not allowed:
        return 403
    return {"GET": 200, "DELETE": 204}.get(method, 405)
```
:::

::: exercise own-routes "Your own router"
Write `find(routes, path)`. `routes` is a dictionary with patterns and functions, such as `{"/hello/<name>": hello}`. A part between `<` and `>` fits any text, and becomes an argument for the function. Return what the function returns, or `"404"` if nothing fits.

```starter
def find(routes, path):
    return routes[path]() if path in routes else "404"

routes = {"/": lambda: "home", "/hello/<name>": lambda name: f"hello {name}"}
print(find(routes, "/"), find(routes, "/hello/Ana"))
```
hint: Split both the pattern and the path at `/`. They have to be equally long.
hint: Compare part by part. If the pattern has `<name>`, put the text in a dictionary, and call the function with `function(**found)`.
```solution
def find(routes, path):
    parts = path.split("/")
    for pattern, function in routes.items():
        wanted = pattern.split("/")
        if len(wanted) != len(parts):
            continue
        found = {}
        for want, part in zip(wanted, parts):
            if want.startswith("<") and part:
                found[want[1:-1]] = part
            elif want != part:
                break
        else:
            return function(**found)
    return "404"

routes = {"/": lambda: "home", "/hello/<name>": lambda name: f"hello {name}"}
print(find(routes, "/"), find(routes, "/hello/Ana"))
```
That's what `@app.route("/hello/<name>")` in the next lesson does behind the scenes.

```tests
_r = {"/": lambda: "home", "/hello/<name>": lambda name: f"hello {name}", "/shop/<kind>/<nr>": lambda nr, kind: f"{kind} {nr}", "/shop/<kind>/new": lambda kind: "new"}
# Without and with a variable part
assert find(_r, "/") == "home" and find(_r, "/hello/Ana") == "hello Ana", f"I got {find(_r, '/')} and {find(_r, '/hello/Ana')}."
# Two variable parts
assert find(_r, "/shop/tea/7") == "tea 7", f"For /shop/tea/7 I got {find(_r, '/shop/tea/7')}."
# Nothing fits
assert find(_r, "/hello") == "404" and find(_r, "/hello/") == "404" and find(_r, "/bye/Ana") == "404" and find(_r, "/hello/Ana/x") == "404", "Those addresses don't fit any pattern."
```
```wrong
def find(routes, path):
    for pattern, function in routes.items():
        start, cut, name = pattern.partition("<")
        if not cut and path == pattern:
            return function()
        if cut and path.startswith(start):
            return function(**{name.strip(">"): path[len(start):]})
    return "404"
```
:::

## Quiz

```quiz
? What does a server remember about you after it has sent the answer?
- Everything you did :: Only if the programmer builds that.
+ Nothing, unless there's a cookie or something like it :: HTTP itself forgets you.
- Your password :: Certainly not.

? A form adds an order. Which method does it use?
- `GET` :: That's for looking. A search engine might place orders by accident.
+ `POST` :: It changes something on the server.
- `DELETE` :: That's for removing things.

? Why does the server answer with a redirect after a form?
- It's faster :: It's one more request.
+ So that refreshing the page doesn't send the form again :: The browser then only repeats the GET.
- To hide the address :: The address simply changes.
```
