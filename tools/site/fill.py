"""Fills in output blocks while writing a page. Run from the project root:

    python tools/site/fill.py content/lessons/2-01-if.md

An output block that holds only ? gets what the program really prints.
Read what it filled in: it shows what the code does, not what you meant.
With --all, every output on the page is made again.
"""
import base64
import json
import pathlib
import re
import sys

from pages import ROOT, given_files
from runner import harness

BOX = re.compile(r"^```python(?P<title>[^\n]*)\n(?P<code>(?:(?!\n```).)*)\n```\n```output\n(?P<output>(?:(?!\n```)(?!^```).)*)\n?```(?:\n```input\n(?P<typed>.*?)\n```)?", re.S | re.M)


CHARTS = ROOT / "content/charts"


def fill(path, count, box):
    """Runs a box, puts its output in the page and saves its charts."""
    _, printed, error = harness.run(box["code"], box["typed"] or "")
    text = (printed + ("\n" if printed and error and not printed.endswith("\n") else "") + error).rstrip("\n")
    for old in CHARTS.glob(f"{path.stem}-{count}-*.png"):
        old.unlink()
    for n, picture in enumerate(harness.charts, 1):
        CHARTS.mkdir(exist_ok=True)
        (CHARTS / f"{path.stem}-{count}-{n}.png").write_bytes(base64.b64decode(picture))
    print(f"---{box['title']}" + (f"   [{len(harness.charts)} chart]" if harness.charts else "") + f"\n{text}")
    return f"```python{box['title']}\n{box['code']}\n```\n```output\n{text}\n```"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    again = "--all" in sys.argv
    for name in [a for a in sys.argv[1:] if a != "--all"]:
        path = pathlib.Path(name)
        page = path.read_text(encoding="utf-8")
        harness.provide(json.dumps(given_files(page)))
        count = 0

        def each(match):
            global count
            count += 1
            wants_charts = ".show()" in match["code"]
            if not again and match["output"] != "?" and not (wants_charts and not list(CHARTS.glob(f"{path.stem}-{count}-*.png"))):
                return match[0]
            typed = match["typed"]
            return fill(path, count, match) + (f"\n```input\n{typed}\n```" if typed is not None else "")

        path.write_text(BOX.sub(each, page), encoding="utf-8", newline="\n")
