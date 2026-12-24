"""Draws bars, rows, grids, trees, graphs and timelines for the step-by-step pictures.

A ```picture block has the code that's shown, then a hidden part that says how to
draw its variables, then the captions. The code really runs, line by line, so a
picture can't disagree with Python. See content/FORMAT.md.
"""
import contextlib
import io
import sys

FILE = "picture.py"
LETTER = 9      # width of a letter in the code font
KINDS = {"", "now", "good", "bad", "dim", "a", "b", "c", "wait"}


class Picture:
    """Shapes in one step. Drawings under each other are put together with +."""
    def __init__(self):
        self.shapes, self.width, self.height = [], 0, 0

    def add(self, kind, x, y, look="", key=None, **more):
        if look not in KINDS:
            raise ValueError(f"unknown look {look!r}")
        self.shapes.append({"kind": kind, "x": round(x, 1), "y": round(y, 1), **({"look": look} if look else {}), **({"key": key} if key is not None else {}), **more})
        self.width = max(self.width, x + more.get("w", 0), more.get("x2", 0))
        self.height = max(self.height, y + more.get("h", 0), more.get("y2", 0))

    def cell(self, x, y, w, h, text="", look="", key=None):
        self.add("cell", x, y, look, key, w=w, h=h, text=str(text))

    def text(self, x, y, text, look="", middle=False):
        """x is the start of the text, or its middle. y is the line it stands on."""
        self.add("text", x, y, look, text=str(text), **({"middle": True} if middle else {}))
        self.width = max(self.width, x + len(str(text)) * LETTER / (2 if middle else 1))
        self.height = max(self.height, y + 5)

    def line(self, x, y, x2, y2, look="", arrow=False):
        self.add("line", x, y, look, x2=round(x2, 1), y2=round(y2, 1), **({"arrow": True} if arrow else {}))

    def dot(self, x, y, r, text="", look="", key=None):
        self.add("dot", x, y, look, key, r=r, text=str(text))
        self.width, self.height = max(self.width, x + r), max(self.height, y + r)

    def __add__(self, other):
        both = Picture()
        both.shapes = list(self.shapes)
        both.width, both.height = self.width, self.height
        down = self.height + 14 if self.shapes else 0
        for shape in other.shapes:
            moved = {**shape, "y": round(shape["y"] + down, 1)}
            if "y2" in shape:
                moved["y2"] = round(shape["y2"] + down, 1)
            both.shapes.append(moved)
        both.width, both.height = max(self.width, other.width), other.height + down
        return both


def looks(marks):
    """{"now": [1, 2]} becomes {1: "now", 2: "now"}. The last one wins."""
    return {spot: look for look, spots in marks.items() for spot in (spots if isinstance(spots, (list, tuple, set, range, dict)) else [spots])}


def words(text, look=""):
    pic = Picture()
    pic.text(0, 14, text, look)
    return pic


def bars(values, keys=None, tall=110, **marks):
    """One bar for each number, with the number below it. bars([3, 1], now=[0])"""
    pic, look, top = Picture(), looks(marks), max([*values, 1])
    wide = max(26, max((len(str(v)) for v in values), default=1) * LETTER + 8)
    for i, value in enumerate(values):
        high = max(3, value / top * tall)
        pic.cell(i * (wide + 6), tall - high, wide, high, "", look.get(i, ""), keys[i] if keys else None)
        pic.text(i * (wide + 6) + wide / 2, tall + 18, value, middle=True)
    pic.height = tall + 24
    return pic


def row(values, title="", names=None, spots=True, keys=None, wide=None, **marks):
    """Cells next to each other. names={"low": 0} puts words with a pointer below them."""
    pic, look = Picture(), looks(marks)
    top = 0
    if title:
        pic.text(0, 14, title, "dim")
        top = 24
    wide = wide or max(30, max((len(str(v)) for v in values), default=1) * LETTER + 14)
    if not len(values):
        pic.text(4, top + 20, "empty", "dim")
        pic.height = top + 32
    for i, value in enumerate(values):
        pic.cell(i * wide, top, wide, 32, value, look.get(i, ""), keys[i] if keys else None)
        if spots:
            pic.text(i * wide + wide / 2, top + 47, i, "dim", middle=True)
    below = {}
    for name, spot in (names or {}).items():
        if spot is not None:
            below.setdefault(spot, []).append(name)
    ends = {}                                   # how far the words reach on each line, so they don't run into each other
    for spot, here in sorted(below.items()):
        x, y = spot * wide + wide / 2, top + (54 if spots else 38)
        half = max(len(name) for name in here) * LETTER / 2
        level = next(n for n in range(9) if ends.get(n, -99) + 4 < x - half)
        for n in range(len(here)):
            ends[level + n] = x + half
        pic.line(x, y + 12 + level * 17, x, y, arrow=True)
        for n, name in enumerate(here):
            pic.text(x, y + 27 + (level + n) * 17, name, middle=True)
    return pic


def grid(rows, title="", size=30, heads=None, sides=None, **marks):
    """Rows of cells. Marks are (row, column) pairs."""
    pic, look = Picture(), looks(marks)
    top = 0
    if title:
        pic.text(0, 14, title, "dim")
        top = 24
    wide = max([size] + [len(str(v)) * LETTER + 10 for line in rows for v in line] + [len(str(h)) * LETTER + 8 for h in heads or []])
    left = max([0] + [len(str(s)) * LETTER + 8 for s in sides or []])
    for c, head in enumerate(heads or []):
        pic.text(left + c * wide + wide / 2, top + 14, head, "dim", middle=True)
    top += 22 if heads else 0
    for r, line in enumerate(rows):
        if sides:
            pic.text(0, top + r * size + size / 2 + 5, sides[r], "dim")
        for c, value in enumerate(line):
            pic.cell(left + c * wide, top + r * size, wide, size, value, look.get((r, c), ""))
    return pic


def tree(root, gap=None, **marks):
    """root is (value, left, right), with None for nothing. Marks are values."""
    pic, look, places = Picture(), looks(marks), {}
    count = 0

    def place(node, level):
        nonlocal count
        if node is None:
            return
        place(node[1], level + 1)
        places[id(node)] = (count, level)
        count += 1
        place(node[2], level + 1)

    def size(node):
        return 0 if node is None else max(len(str(node[0])), size(node[1]), size(node[2]))

    place(root, 0)
    r = max(16, size(root) * LETTER / 2 + 6)
    step = gap or r * 1.75
    spot = lambda node: (r + 1 + places[id(node)][0] * step, r + 1 + places[id(node)][1] * (r * 2 + 18))

    def lines(node):
        for child in node[1:]:
            if child is not None:
                x, y = spot(node)
                cx, cy = spot(child)
                pic.line(x, y, cx, cy, look.get((node[0], child[0]), ""))
                lines(child)

    def dots(node):
        if node is not None:
            pic.dot(*spot(node), r, node[0], look.get(node[0], ""), node[0])
            dots(node[1])
            dots(node[2])

    if root is None:
        return words("empty", "dim")
    lines(root)
    dots(root)
    return pic


def graph(places, links, notes=None, scale=1, r=17, **marks):
    """places = {"A": (x, y)}, links = {("A", "B"): text or None}. notes = {"A": 5} are written next to a dot."""
    pic, look = Picture(), looks(marks)
    for (a, b), text in links.items():
        (x, y), (x2, y2) = places[a], places[b]
        kind = look.get((a, b), look.get((b, a), ""))
        pic.line(x, y, x2, y2, kind)
        if text is not None:
            pic.add("label", (x + x2) / 2, (y + y2) / 2 + 5, kind, text=str(text))
    middle = sum(y for _, y in places.values()) / len(places)
    for name, (x, y) in places.items():
        pic.dot(x, y, r, name, look.get(name, ""), name)
        if notes and notes.get(name) is not None:
            pic.text(x, y - r - 5 if y <= middle else y + r + 16, notes[name], middle=True)
    return pic


def lanes(work, until=None, unit=26, title="", clock=True):
    """A timeline. work = {"Ana": [(0, 2, "a", "cut"), (2, 5, "wait", "")]}: from, to, look, words."""
    pic, y = Picture(), 0
    if title:
        pic.text(0, 14, title, "dim")
        y = 24
    left = max(len(name) for name in work) * LETTER + 8
    end = max((piece[1] for pieces in work.values() for piece in pieces), default=1)
    for name, pieces in work.items():
        pic.text(0, y + 21, name)
        pic.line(left, y + 31, left + end * unit, y + 31, "dim")
        for start, stop, look, text in pieces:
            shown = stop if until is None else min(stop, until)
            if shown > start:
                pic.cell(left + start * unit, y, (shown - start) * unit, 30, text if (shown - start) * unit > len(text) * LETTER else "", look)
        y += 40
    if clock:
        for second in range(0, int(end) + 1, 1 if end <= 12 else 5):
            pic.text(left + second * unit, y + 10, second, "dim", middle=True)
    if until is not None:
        pic.line(left + until * unit, 24 if title else 0, left + until * unit, y - 6, "now")
    pic.width = max(pic.width, left + end * unit + LETTER)
    return pic


def boxes(items, wide=None, down=False, **marks):
    """Boxes with an arrow from each to the next: linked lists, and steps in a process."""
    pic, look = Picture(), looks(marks)
    x = y = 0
    for i, text in enumerate(items):
        w = wide or len(str(text)) * LETTER + 16
        if i:
            if down:
                pic.line(20, y - 20, 20, y - 2, arrow=True)
            else:
                pic.line(x - 24, 16, x - 2, 16, arrow=True)
        pic.cell(x if not down else 0, y, w, 32, text, look.get(i, ""), str(text))
        if down:
            y += 54
        else:
            x += w + 26
    return pic


TOOLS = {f.__name__: f for f in (bars, row, grid, tree, graph, lanes, boxes, words)} | {"Picture": Picture}


def record(code, drawing):
    """Run code line by line, and draw after each line. Returns the steps.

    The drawing part defines draw(line, v, stack): line is the line that just ran, v holds
    the variables of the function that's running, and stack those of all of them.
    Return a picture, or None to skip this line. Without code, it makes a list called steps.
    """
    space = dict(TOOLS)
    exec(compile(drawing, "drawing.py", "exec"), space)
    if "draw" not in space:
        return [as_step(None, pic) for pic in space["steps"]]
    steps, running = [], []

    def after(event_line, extra=None):
        views = [dict(frame.f_locals) for frame, _ in running]
        view = views[-1]
        if extra is not None:
            view["return"] = extra
        pic = space["draw"](event_line, view, views)
        if pic is not None:
            steps.append(as_step(event_line, pic))

    def watch(frame, event, arg):
        if frame.f_code.co_filename != FILE or event == "call" and frame.f_code.co_name.startswith("<") and running:
            return None
        if event == "call":
            running.append([frame, None])
        elif event == "line":
            if running[-1][1]:
                after(running[-1][1])
            running[-1][1] = frame.f_lineno
        elif event == "return":
            if running[-1][1]:
                after(running[-1][1], arg)
            running.pop()
        return watch

    program = compile(code, FILE, "exec")
    before = sys.gettrace()
    sys.settrace(watch)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            exec(program, {"__name__": "__main__"})
    finally:
        sys.settrace(before)
    return steps


def as_step(line, pic):
    return {"line": line, "w": round(pic.width + 4), "h": round(pic.height + 4), "shapes": pic.shapes}
