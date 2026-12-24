"""Records what a short program does, line by line, for the step-by-step visuals.

The pictures are drawn from a real run, so they can't disagree with Python.
"""
import contextlib
import inspect
import io
import sys
import types

FILE = "visual.py"
SIMPLE = (int, float, str, bool, type(None))


def cuts(code):
    """Steps for a picture of a string being indexed and sliced.

    The first line makes a string, and each line after it is one name[...].
    step = {"line": 2, "text": "painting", "picked": [0, 1], "cuts": [0, 2], "result": "pa"}
    """
    first, *rest = code.split("\n")
    space = {}
    exec(first, space)
    name = first.split("=")[0].strip()
    text = space[name]

    class Key:
        def __getitem__(self, key):
            return key

    steps = [{"line": 1, "text": text, "picked": [], "cuts": [], "result": None}]
    for number, line in enumerate(rest, 2):
        key = eval(line, {name: Key()})
        picked = list(range(len(text)))[key]
        simple = isinstance(key, slice) and key.step in (None, 1)
        steps.append({"line": number, "text": text, "picked": picked if isinstance(picked, list) else [picked],
                      "cuts": list(key.indices(len(text))[:2]) if simple else [], "result": eval(line, space)})
    return steps


def trace(code):
    """Return a list of steps. Each step is the state just after a line ran.

    step = {"line": 3, "frames": [{"name": "", "vars": [["a", 1]]}],
            "objects": {"1": {"type": "list", "items": [["0", {"text": "5"}]]}}}
    An item is {"text": ...} for a plain value or {"to": id} for a reference.
    """
    steps, stack, numbers, alive = [], [], {}, []

    def number(thing):
        if id(thing) not in numbers:
            numbers[id(thing)] = len(numbers) + 1
            alive.append(thing)  # keeps Python from reusing the id
        return numbers[id(thing)]

    def add(thing, objects):
        n = number(thing)
        if str(n) in objects:
            return n
        entry = objects[str(n)] = {"type": type(thing).__name__}
        if isinstance(thing, SIMPLE):
            entry["text"] = repr(thing)
        elif isinstance(thing, types.FunctionType):
            entry["text"] = thing.__name__ + "()"
        elif isinstance(thing, (list, tuple)):
            entry["items"] = [[str(i), item(v, objects)] for i, v in enumerate(thing)]
        elif isinstance(thing, dict):
            entry["items"] = [[repr(k), item(v, objects)] for k, v in thing.items()]
        elif isinstance(thing, (set, frozenset)):
            entry["items"] = [["", item(v, objects)] for v in sorted(thing, key=repr)]
        elif isinstance(thing, type):
            shared = [(k, v) for k, v in vars(thing).items() if not k.startswith("_") and isinstance(v, (*SIMPLE, list, dict, set, tuple))]
            if shared:
                entry["type"] = f"class {thing.__name__}"
                entry["items"] = [[k, item(v, objects)] for k, v in shared]
            else:
                entry["text"] = thing.__name__
        elif type(thing).__name__ == "list_iterator":
            _, (source, *_), *place = thing.__reduce__()
            entry["type"] = "iterator"
            if place:
                entry["items"] = [["next position", {"text": str(place[0])}], ["of", item(source, objects)]]
            else:
                entry["text"] = "finished"
        elif isinstance(thing, types.GeneratorType):
            entry["text"] = "finished" if thing.gi_frame is None else "waiting"
        elif type(thing).__module__ == "__main__" and hasattr(thing, "__dict__"):
            entry["items"] = [[k, item(v, objects)] for k, v in vars(thing).items()]
        else:
            raise TypeError(f"visuals can't draw a {type(thing).__name__} yet: add it to tracer.py")
        return n

    def item(value, objects):
        return {"text": repr(value)} if isinstance(value, SIMPLE) else {"to": add(value, objects)}

    def record(line):
        objects, frames = {}, []
        for frame, _ in stack:
            names = [(k, v) for k, v in frame.f_locals.items()
                     if not k.startswith("__") and not isinstance(v, types.ModuleType)]
            name = "" if frame.f_code.co_name == "<module>" else frame.f_code.co_name
            frames.append({"name": name, "vars": [[k, add(v, objects)] for k, v in names]})
        steps.append({"line": line, "frames": frames, "objects": objects})

    def watch(frame, event, arg):
        if frame.f_code.co_filename != FILE or event == "call" and stack and not frame.f_code.co_flags & inspect.CO_OPTIMIZED:
            return None       # the inside of a class statement counts as one step
        if event == "call":
            stack.append([frame, None])
            if len(stack) > 1:
                record(stack[-2][1])
        elif event == "line":
            if stack[-1][1]:
                record(stack[-1][1])
            stack[-1][1] = frame.f_lineno
        elif event == "return":
            record(stack[-1][1])
            stack.pop()
        return watch

    program = compile(code, FILE, "exec")
    before = sys.gettrace()
    sys.settrace(watch)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            exec(program, {"__name__": "__main__"})
    finally:
        sys.settrace(before)
    # Inside a comprehension Python hides the other names for a moment. Such a line is shown as one step.
    kept, ever = [], set()
    for step in steps:
        names = {name for name, _ in step["frames"][0]["vars"]}
        if ever <= names or "del " in code:
            kept.append(step)
            ever |= names
    return kept
