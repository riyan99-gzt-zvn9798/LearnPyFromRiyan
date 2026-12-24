---
id: 7.6
title: Getting data from the web
summary: Ask websites and online services for data, take pages apart, and be a polite guest.
before: JSON (lesson 4.7), errors (lesson 4.1) and installing packages (lesson 4.10)
related: 4.7, 6.12, 7.1, 10.1, 10.7
source: GE011 | Automate the Boring Stuff with Python | Al Sweigart | chapter 13, Web Scraping | https://automatetheboringstuff.com/3e/chapter13.html
source: GE100 | Python for Everybody | Charles Severance | chapters 12 and 13, Networked programs and Using Web Services | https://www.py4e.com/html3/12-network
source: GE093 | Python documentation | Python Software Foundation | library, urllib | https://docs.python.org/3/library/urllib.html
---

## What it is and when to use it

When you open a page, your browser sends a **request** to a computer somewhere, and gets a **response**. Python can do the same. So a program can look up the weather, fetch exchange rates, or collect prices.

There are two kinds of answers:

- An **API** gives data that's meant for programs, nearly always as JSON. That's what you want. Many services have one: weather, maps, trains, GitHub.
- A **web page** is made for people. It's HTML, and you have to dig the data out yourself. That's called **scraping**. It breaks as soon as the page gets a new look, so only do it if there's no API.

## The syntax

The most popular package for this is `requests`. Install it with `python -m pip install requests`.

```syntax
import requests

reply = requests.get("https://api.example.com/weather", params={"city": "Oslo"}, timeout=10)
reply.raise_for_status()
data = reply.json()
---
requests.get( :: Sends the request, and waits for the answer.
params={"city": "Oslo"} :: What comes behind the `?` in the address. `requests` takes care of spaces and strange signs.
timeout=10 :: Give up after 10 seconds. Without this, your program may wait for ever.
reply.raise_for_status() :: Raises an error if the server said that something went wrong.
reply.json() :: The answer as lists and dictionaries. For ordinary text, use `reply.text`.
```

### What does the server say?

Every response has a number, the **status code**:

| Code | Means |
|---|---|
| 200 | fine |
| 301, 302 | it moved to another address |
| 400 | your question is wrong |
| 401, 403 | you're not allowed |
| 404 | there's nothing here |
| 429 | too many requests, slow down |
| 500, 503 | something's wrong at their side |

### The parts of an address

```values "urllib.parse knows the rules"
from urllib.parse import urlencode, urljoin, urlsplit
parts = urlsplit("https://shop.example.com/tea/list?page=2#top")
---
parts.hostname :: 'shop.example.com' :: which computer
parts.path :: '/tea/list' :: which page
parts.query :: 'page=2' :: the question
urlencode({"city": "São Paulo", "days": 3}) :: 'city=S%C3%A3o+Paulo&days=3' :: makes a safe question
urljoin("https://example.com/a/b", "c.html") :: 'https://example.com/a/c.html' :: a link on a page, made complete
```

## Examples

### A real request

This program starts a small server of its own on your computer, so that you can try requests without bothering anyone. It uses `urllib`, which comes with Python.

```local ask.py "A question and an answer"
import json
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlencode, urlsplit


class Weather(BaseHTTPRequestHandler):
    """The server: gives the weather as JSON."""

    def do_GET(self):
        city = parse_qs(urlsplit(self.path).query).get("city", [""])[0]
        temperatures = {"Oslo": -3, "Lima": 24}
        if city in temperatures:
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"city": city, "celsius": temperatures[city]}).encode())
        else:
            self.send_error(404, "unknown city")

    def log_message(self, *args):
        pass                                          # keep the screen clean


def ask(address, city):
    """The client: this is the part you'd write yourself."""
    url = f"{address}/weather?{urlencode({'city': city})}"
    try:
        with urllib.request.urlopen(url, timeout=5) as reply:
            return json.load(reply)["celsius"]
    except urllib.error.HTTPError as problem:
        return f"error {problem.code}: {problem.reason}"


server = HTTPServer(("127.0.0.1", 0), Weather)
threading.Thread(target=server.serve_forever, daemon=True).start()
address = f"http://127.0.0.1:{server.server_port}"

for city in ["Oslo", "Lima", "Atlantis"]:
    print(city, ask(address, city))
server.shutdown()
```
```output
Oslo -3
Lima 24
Atlantis error 404: unknown city
```

With `requests`, the function `ask` would be three lines. Module 10 is about making servers.

### Take a page apart

For HTML there's Beautiful Soup: `python -m pip install beautifulsoup4`.

```python "What's on the page?"
from bs4 import BeautifulSoup

page = """
<html><body>
  <h1>Used bikes</h1>
  <div class="ad"><a href="/bikes/1">City bike</a> <span class="price">€ 120</span></div>
  <div class="ad"><a href="/bikes/2">Race bike</a> <span class="price">€ 450</span></div>
  <div class="ad sold"><a href="/bikes/3">Kids bike</a> <span class="price">€ 60</span></div>
</body></html>
"""

soup = BeautifulSoup(page, "html.parser")
print(soup.h1.get_text())
for ad in soup.select("div.ad:not(.sold)"):
    link = ad.select_one("a")
    price = int(ad.select_one(".price").get_text().strip("€ "))
    print(link.get_text(), price, link["href"])
```
```output
Used bikes
City bike 120 /bikes/1
Race bike 450 /bikes/2
```

`select` takes the same selectors as CSS: `div.ad` is a `div` with the class `ad`, `#menu` is the element with that id, and `ul li` is an `li` somewhere in a `ul`. In your browser, right-click something on the page and choose "Inspect" to see what it's called.

### Ask nicely

```python "May I?"
from urllib.robotparser import RobotFileParser

rules = RobotFileParser()
rules.parse("""
User-agent: *
Disallow: /private/
Crawl-delay: 5
""".splitlines())

for path in ["/bikes/1", "/private/orders"]:
    print(path, rules.can_fetch("my-little-program", "https://example.com" + path))
print("Seconds between requests:", rules.crawl_delay("my-little-program"))
```
```output
/bikes/1 True
/private/orders False
Seconds between requests: 5
```

Most websites have a file `robots.txt`, with what programs may and may not fetch. Being polite means:

- read `robots.txt` and the terms of use, and look for an API first
- wait a second or more between two requests
- save what you've fetched, so that you don't ask for it again
- don't collect data about people without a good reason

### A realistic one: a client that doesn't give up easily

```python "Try again, but not for ever"
import time

class ServiceError(Exception):
    """The service can't be reached."""

def get_json(fetch, url, attempts=3, wait=0.1):
    """fetch(url) gives (status code, data). Returns the data."""
    for attempt in range(1, attempts + 1):
        try:
            status, data = fetch(url)
        except ConnectionError:
            status, data = 0, None
        if status == 200:
            return data
        if 400 <= status < 500 and status != 429:
            raise ServiceError(f"{url}: status {status}")       # asking again won't help
        print(f"attempt {attempt}: status {status}, waiting")
        time.sleep(wait * 2 ** (attempt - 1))
    raise ServiceError(f"{url}: no luck after {attempts} attempts")

answers = iter([(503, None), (429, None), (200, {"rate": 1.08})])
print(get_json(lambda url: next(answers), "/rates"))

try:
    get_json(lambda url: (404, None), "/rats")
except ServiceError as problem:
    print(problem)
```
```output
attempt 1: status 503, waiting
attempt 2: status 429, waiting
{'rate': 1.08}
/rats: status 404
```

After each failure, it waits twice as long: 0.1, 0.2, 0.4 seconds. That gives a server that's too busy some room. With a 404, trying again makes no sense. And because `fetch` comes from outside, you can test this without a network.

> **Try this:** write a `fetch` that uses `requests.get`, and returns `(reply.status_code, reply.json())`.

## Common mistakes

### No timeout

```still wrong "It may hang for ever"
reply = requests.get(url)
```

If the server accepts your request and then says nothing, your program just stands there. Always pass `timeout=`.

### Not looking at the status

```python wrong "An error page is also a page"
import json

status, body = 404, "<h1>Not found</h1>"
print(json.loads(body))
```
```output
Traceback (most recent call last):
  File "main.py", line 4, in <module>
    print(json.loads(body))
          ~~~~~~~~~~^^^^^^
  (lines inside Python's libraries left out)
json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)
```

"Expecting value: line 1 column 1" nearly always means: this isn't JSON, but an error page. Check the status first, with `raise_for_status()`.

### Building the address by hand

```python wrong "A space and an ampersand"
city = "Trinidad & Tobago"
print("https://api.example.com/weather?city=" + city)
```
```output
https://api.example.com/weather?city=Trinidad & Tobago
```

The `&` begins a new question, so the server only sees `Trinidad `. Use `params={...}`, or `urlencode`.

### A key in your code

Many services give you a key, so that they know who's asking. Don't put it in your program, but in an environment variable ([[4.11|lesson 4.11]]). Keys that end up on GitHub are found within minutes.

## Exercises

::: exercise build-url "Make the address"
Write `search_url(base, **question)`. `search_url("https://example.com/find", q="green tea", page=2)` gives `"https://example.com/find?q=green+tea&page=2"`. Parts that are `None` are left out. If nothing's left, there's no `?` either.

```starter
def search_url(base, **question):
    return base + "?" + str(question)

print(search_url("https://example.com/find", q="green tea", page=2))
```
hint: Filter first: `{name: value for name, value in question.items() if value is not None}`.
hint: `urlencode(...)` from `urllib.parse` does the rest.
```solution
from urllib.parse import urlencode

def search_url(base, **question):
    asked = {name: value for name, value in question.items() if value is not None}
    return f"{base}?{urlencode(asked)}" if asked else base

print(search_url("https://example.com/find", q="green tea", page=2))
```

```tests
_b = "https://example.com/find"
# A space and a number
assert search_url(_b, q="green tea", page=2) == _b + "?q=green+tea&page=2", f"I got {search_url(_b, q='green tea', page=2)}."
# Special signs
assert search_url(_b, q="a&b") == _b + "?q=a%26b", f"For 'a&b' I got {search_url(_b, q='a&b')}."
# None is left out
assert search_url(_b, q="tea", page=None) == _b + "?q=tea" and search_url(_b, page=None) == _b, f"With page=None I got {search_url(_b, page=None)}."
```
```wrong
def search_url(base, **question):
    return base + "?" + "&".join(f"{k}={str(v).replace(' ', '+')}" for k, v in question.items() if v is not None)
```
:::

::: exercise table-to-dicts "A table from a page"
Write `read_table(html)`. The page has one table. The first row has the names, in `th`, and the other rows have the cells, in `td`. Return a list of dictionaries.

```starter
from bs4 import BeautifulSoup

PAGE = """<table>
<tr><th>city</th><th>high</th></tr>
<tr><td>Oslo</td><td> 3 </td></tr>
<tr><td>Lima</td><td>24</td></tr>
</table>"""

def read_table(html):
    return []

print(read_table(PAGE))
```
hint: `soup.select("th")` gives the names. `soup.select("tr")` gives the rows, and in each of them `row.select("td")`.
hint: `get_text(strip=True)` gives the text without spaces around it. `dict(zip(names, cells))` puts them together.
```solution
from bs4 import BeautifulSoup

PAGE = """<table>
<tr><th>city</th><th>high</th></tr>
<tr><td>Oslo</td><td> 3 </td></tr>
<tr><td>Lima</td><td>24</td></tr>
</table>"""

def read_table(html):
    soup = BeautifulSoup(html, "html.parser")
    names = [cell.get_text(strip=True) for cell in soup.select("th")]
    rows = []
    for row in soup.select("tr"):
        cells = [cell.get_text(strip=True) for cell in row.select("td")]
        if cells:
            rows.append(dict(zip(names, cells)))
    return rows

print(read_table(PAGE))
```

```tests
# The two cities
assert read_table(PAGE) == [{"city": "Oslo", "high": "3"}, {"city": "Lima", "high": "24"}], f"I got {read_table(PAGE)}."
# Another table, with a link in a cell
_got = read_table("<p>Hi</p><table><tr><th>a</th><th>b</th></tr><tr><td><a href='/x'>one</a></td><td><b>2</b></td></tr></table>")
assert _got == [{"a": "one", "b": "2"}], f"For another table I got {_got}."
```
```wrong
from bs4 import BeautifulSoup

PAGE = """<table>
<tr><th>city</th><th>high</th></tr>
<tr><td>Oslo</td><td> 3 </td></tr>
<tr><td>Lima</td><td>24</td></tr>
</table>"""

def read_table(html):
    soup = BeautifulSoup(html, "html.parser")
    cells = [cell.get_text(strip=True) for cell in soup.select("td")]
    return [{"city": cells[i], "high": cells[i + 1]} for i in range(0, len(cells), 2)]
```
:::

::: exercise all-pages "Page after page"
Many services give their answers in pages. `fetch(page)` returns a dictionary with `"items"` (a list) and `"next"` (the number of the next page, or `None` if this was the last). Write a generator `all_items(fetch)` that gives all the items of all pages, starting at page 1. It must not fetch a page before it's needed.

```starter
def all_items(fetch):
    yield from fetch(1)["items"]

pages = {1: {"items": ["a", "b"], "next": 2}, 2: {"items": ["c"], "next": None}}
print(list(all_items(pages.get)))
```
hint: `page = 1`, and then `while page is not None:`.
```solution
def all_items(fetch):
    page = 1
    while page is not None:
        answer = fetch(page)
        yield from answer["items"]
        page = answer["next"]

pages = {1: {"items": ["a", "b"], "next": 2}, 2: {"items": ["c"], "next": None}}
print(list(all_items(pages.get)))
```

```tests
_asked = []
_pages = {1: {"items": ["a", "b"], "next": 2}, 2: {"items": [], "next": 5}, 5: {"items": ["c"], "next": None}}
def _fetch(page):
    _asked.append(page)
    return _pages[page]
# All pages, also an empty one
assert list(all_items(_fetch)) == ["a", "b", "c"], f"I got {list(all_items(_fetch))}."
# Not more than needed
_asked.clear()
_it = all_items(_fetch)
next(_it), next(_it)
assert _asked == [1], f"After two items, these pages had been fetched: {_asked}."
```
```wrong
def all_items(fetch):
    items = []
    page = 1
    while page is not None:
        answer = fetch(page)
        items += answer["items"]
        page = answer["next"]
    yield from items
```
:::

## Quiz

```quiz
? You get a response with status 404. What does that mean?
- The server is down :: Then you'd get 500 or higher, or no answer at all.
+ There's nothing at this address :: Check the address for a mistake.
- You sent too many requests :: That's 429.

? What do you do first if you want data from a website?
+ Look if there's an API :: It gives clean data, and it doesn't break when the page looks different.
- Write a scraper :: That's the last resort.
- Fetch every page as fast as you can :: That's a good way to be locked out.

? What's wrong with `requests.get(url)`?
- It can't get JSON :: `reply.json()` does that.
- It needs a password :: Most pages don't.
+ Without a `timeout`, it may wait for ever :: Always say how long you're prepared to wait.
```
