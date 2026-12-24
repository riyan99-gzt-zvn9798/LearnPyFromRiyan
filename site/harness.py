"""Runs a learner's code and marks exercises.

The same file is used twice: inside the browser (Pyodide loads it) and by
tools/site/check.py on a normal Python. That is why the output printed on a
page can be compared exactly with the output of a real run.
"""
import base64
import builtins
import contextlib
import decimal
import errno
import importlib
import importlib.abc
import importlib.util
import inspect
import io
import json
import linecache
import logging
import os
import pathlib
import re
import shutil
import sys
import sysconfig
import tempfile
import time
import traceback
import types
import warnings

FILE = "main.py"
HERE = (lambda: 0).__code__.co_filename  # this file, hidden from tracebacks
LIMIT = 100_000  # characters, so an endless loop of print() can't freeze the page
LIBRARY = (sysconfig.get_path("stdlib"), sysconfig.get_path("purelib"), "/lib/python", "<frozen ")   # where Python's own code and installed packages are
given = {}  # files that come with the page: name -> text


def _loop():
    """A loop for async code in the browser, where another loop is always running and there are no sockets."""
    from asyncio import selector_events

    class Loop(selector_events.BaseSelectorEventLoop):
        def __init__(self):
            super().__init__(_Clock())

        def _make_self_pipe(self):
            pass

        def _close_self_pipe(self):
            pass

        def _write_to_self(self):
            pass

    return Loop()


@contextlib.contextmanager
def _aside():
    """Put the loop of the page aside for a moment."""
    import asyncio
    page = asyncio.events._get_running_loop()
    asyncio.events._set_running_loop(None)
    try:
        yield
    finally:
        asyncio.events._set_running_loop(page)


def _run_async(main, *, debug=None, loop_factory=None):
    """asyncio.run for the browser."""
    import asyncio
    with _aside(), asyncio.Runner(debug=debug, loop_factory=_loop) as runner:
        return runner.run(main)


class _Portal:
    """FastAPI's test client runs the app in a thread. The browser has no threads, so here it runs in between."""
    def __init__(self):
        self.loop = _loop()

    def call(self, function, *args):
        async def go():
            result = function(*args)
            return await result if inspect.isawaitable(result) else result
        with _aside():
            return self.loop.run_until_complete(go())

    def start_task_soon(self, function, *args, name=None):
        return self.loop.create_task(function(*args))


def _without_threads():
    import anyio.from_thread
    import anyio.to_thread

    @contextlib.contextmanager
    def portal(*args, **kwargs):
        made = _Portal()
        try:
            yield made
        finally:
            with _aside():
                made.loop.close()

    async def at_once(function, *args, **kwargs):
        return function(*args)

    anyio.from_thread.start_blocking_portal, anyio.to_thread.run_sync = portal, at_once


class _Clock:
    """Stands in for the part of the loop that waits for the network: it only waits."""
    def select(self, timeout=None):
        if timeout and timeout > 0:
            time.sleep(timeout)
        return []

    def get_map(self):
        return {}

    def close(self):
        pass


class _ChartPaper(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    """Tells Matplotlib how to show a chart: as a picture below the output. It's a module that exists only here."""
    def find_spec(self, name, path=None, target=None):
        return importlib.util.spec_from_loader(name, self) if name == "page_paper" else None

    def exec_module(self, module):
        import matplotlib.pyplot as plt
        from matplotlib.backends.backend_agg import FigureCanvasAgg

        def show(*args, **kwargs):
            for number in plt.get_fignums():
                keep_picture(plt.figure(number))
            plt.close("all")

        module.FigureCanvas, module.show = FigureCanvasAgg, show


charts = []      # the pictures that the last run showed, as base64 text
sounds = []      # (name, base64 text) of the .wav files that it made


def _keep_image(image, title=None):
    """What image.show() of Pillow does here: the picture appears below the output."""
    file = io.BytesIO()
    image.save(file, format="png")
    charts.append(base64.b64encode(file.getvalue()).decode())


def keep_picture(figure):
    file = io.BytesIO()
    figure.savefig(file, format="png", dpi=110, bbox_inches="tight", metadata={"Software": None})
    charts.append(base64.b64encode(file.getvalue()).decode())


sys.meta_path.append(_ChartPaper())
os.environ["MPLBACKEND"] = "module://page_paper"
if sys.platform == "emscripten":
    os.environ["DJANGO_ALLOW_ASYNC_UNSAFE"] = "true"      # here a program always runs beside the page's own loop
os.environ["PYTEST_ADDOPTS"] = "-W ignore::pytest.PytestAssertRewriteWarning"      # an earlier run may have loaded its plug-ins

if sys.platform == "emscripten":
    import asyncio
    asyncio.run = _run_async


def provide(files):
    """Set the files that every program on this page finds in its folder. files is JSON."""
    given.clear()
    given.update(json.loads(files or "{}"))


@contextlib.contextmanager
def _folder():
    """A new folder with the given files, for one run. Nothing is left of it afterwards."""
    before, no_cache = os.getcwd(), sys.dont_write_bytecode
    folder = os.path.realpath(tempfile.mkdtemp())
    for name, text in given.items():
        path = pathlib.Path(folder, name)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
    os.chdir(folder)
    sys.path.insert(0, folder)
    sys.dont_write_bytecode = True
    importlib.invalidate_caches()
    # A given random.py must be found before Python's own random, as it would be in a new program.
    hidden = {name: sys.modules.pop(name) for name in {n.partition("/")[0].removesuffix(".py") for n in given} if name in sys.modules}
    known = set(sys.modules)
    try:
        yield folder
    finally:
        sys.dont_write_bytecode = no_cache
        os.chdir(before)
        if folder in sys.path:
            sys.path.remove(folder)
        for name in set(sys.modules) - known:
            where = getattr(sys.modules[name], "__file__", None) or str(getattr(sys.modules[name], "__path__", ""))
            if folder in where:
                del sys.modules[name]
        sys.modules.update(hidden)
        linecache.clearcache()
        shutil.rmtree(folder, ignore_errors=True)


class OutputLimit(BaseException):
    """Raised when a program prints more than LIMIT characters."""


def _usual(text):
    """Browsers number system errors in their own way. Show the numbers that people know, such as [Errno 2]."""
    if text.startswith("> ") and "main.py(" in text:          # the debugger shows where the program is
        text = re.sub(r"(?m)^> .*?(main\.py\()", r"> \1", text)
    if "[Errno " not in text:
        return text
    known = {"EPERM": 1, "ENOENT": 2, "EACCES": 13, "EEXIST": 17, "ENOTDIR": 20, "EISDIR": 21, "EINVAL": 22, "ENOTEMPTY": 39}
    return re.sub(r"\[Errno (\d+)\]", lambda m: f"[Errno {known.get(errno.errorcode.get(int(m[1])), m[1])}]", text)


class _Screen(io.TextIOBase):
    def __init__(self, write):
        self._write, self.text = write, []
        self.size = 0

    def writable(self):
        return True

    def write(self, text):
        text = _usual(text)
        room = LIMIT - self.size
        self.size += len(text)
        if room > 0:
            self.text.append(text[:room])
            self._write(text[:room])
        if self.size > LIMIT:
            raise OutputLimit
        return len(text)


def _explain(error):
    """The traceback as Python prints it, without the lines from this file."""
    if isinstance(error, OutputLimit):
        return f"Stopped: the program printed more than {LIMIT:,} characters. Is there an endless loop?\n"
    report = traceback.TracebackException.from_exception(error)
    todo, seen = [report], set()
    while todo:
        part = todo.pop()
        if part is None or id(part) in seen:
            continue
        seen.add(id(part))
        kept = [f for f in part.stack if f.filename != HERE]
        part.stack = traceback.StackSummary.from_list(kept)
        todo += [part.__cause__, part.__context__, *(part.exceptions or [])]
    lines, inside = [], False
    for line in "".join(report.format()).splitlines(keepends=True):
        if line.startswith('  File "'):
            library = line[8:].startswith(LIBRARY) or ".pyx\"" in line or ".pxi\"" in line
            if library and not inside:
                lines.append("  (lines inside Python's libraries left out)\n")
            inside = library
        elif not line.startswith("    "):
            inside = False
        if not inside:
            lines.append(line)
    text = re.sub(r" \(consider renaming '[^']*' since [^)]*\)", "", _usual("".join(lines)))   # a hint that isn't given everywhere
    # Files in the folder are shown by their own name, without the place where the folder happens to be.
    return re.sub(re.escape(os.getcwd()) + r"[\\/]([^\s\"')]*)", lambda m: m[1].replace("\\", "/"), text)


@contextlib.contextmanager
def _fresh():
    """Undo settings that a program changes for the whole of Python, so the next run starts clean."""
    root, environment = logging.getLogger(), dict(os.environ)
    names, main = set(logging.root.manager.loggerDict), sys.modules["__main__"]
    try:
        with warnings.catch_warnings(), decimal.localcontext():
            for text in ("The [xy] parameter as float was deprecated", "JsProxy.as_object_map"):
                warnings.filterwarnings("ignore", message=text)    # packages that trip over the browser: nothing a learner can change
            yield
    finally:
        for name in set(logging.root.manager.loggerDict) - names:
            logger = logging.root.manager.loggerDict[name]
            for handler in list(getattr(logger, "handlers", [])):
                handler.close()
            del logging.root.manager.loggerDict[name]
        for name in [name for name in sys.modules if name.partition(".")[0] == "django"]:
            del sys.modules[name]                              # its settings can only be made once
        for handler in list(root.handlers):
            root.removeHandler(handler)
            handler.close()
        root.setLevel(logging.WARNING)
        logging.disable(logging.NOTSET)
        sys.modules["__main__"] = main
        os.environ.clear()
        os.environ.update(environment)
        if matplotlib := sys.modules.get("matplotlib.pyplot"):
            matplotlib.close("all")
            matplotlib.rcdefaults()


def run(code, typed="", write=lambda text: None):
    """Run code in a new folder. Returns (namespace, printed text, error text or "")."""
    with _folder(), _fresh():
        return _run(code, typed, write)


def _run(code, typed, write):
    charts.clear()
    sounds.clear()
    if sys.platform == "emscripten" and "fastapi" in code + "".join(given.values()):
        _without_threads()
    if re.search(r"^\s*(import|from) PIL\b", code, re.M):
        try:
            from PIL import Image
            Image.Image.show = _keep_image
        except ImportError:
            pass
    answers = iter(typed.split("\n") if typed else [])
    screen = _Screen(write)

    def fake_input(prompt=""):
        answer = next(answers, None)
        if answer is None:
            screen.write(str(prompt) + "\n")
            raise EOFError("input() needs another line. Add it to the Input box, one answer per line.")
        screen.write(f"{prompt}{answer}\n")
        return answer

    linecache.cache[FILE] = (len(code), None, code.splitlines(keepends=True), FILE)
    main = types.ModuleType("__main__")      # some packages look here to find out where the program is
    main.__file__ = FILE
    space = main.__dict__
    sys.modules["__main__"] = main           # until _fresh() puts the old one back
    sys.argv = [FILE]
    real_input, builtins.input = builtins.input, fake_input
    error = ""
    try:
        with contextlib.redirect_stdout(screen), contextlib.redirect_stderr(screen):
            try:
                exec(compile(code, FILE, "exec"), space)
            except SystemExit as leaving:
                if leaving.code is not None and not isinstance(leaving.code, int):
                    screen.write(f"{leaving.code}\n")      # as sys.exit("text") does in a terminal
            except BaseException as problem:
                error = _explain(problem)
    finally:
        builtins.input = real_input
        for file in sorted(pathlib.Path().glob("*.wav"))[:3]:
            if 44 < file.stat().st_size < 3_000_000:
                sounds.append((file.name, base64.b64encode(file.read_bytes()).decode()))
    return space, "".join(screen.text), error


def split_tests(tests):
    """Each test is a comment line that says what is checked, then code. Lines before the first one prepare it."""
    found, first = [], []
    for line in tests.strip().splitlines():
        if line.startswith("# "):
            found.append([line[2:], [] if found else first])
        elif found:
            found[-1][1].append(line)
        else:
            first.append(line)
    return [(label, "\n".join(lines)) for label, lines in found]


def check(code, tests, typed="", write=lambda text: None):
    """Run code, then its tests in the same folder. Returns (error text, [(label, passed, message)])."""
    with _folder(), _fresh():
        return _check(code, tests, typed, write)


def _check(code, tests, typed, write):
    space, printed, error = _run(code, typed, write)
    if error:
        return error, []

    def rerun(other):
        """Run the learner's code again with other input. Returns what it printed."""
        _, text, problem = run(code, other)
        assert not problem, f"With the input {other!r} your code stops: {problem.strip().splitlines()[-1]}"
        return text

    def changed(*pairs):
        """Run the code with old, new, old, new... replaced. Returns its names, plus _output."""
        other = code
        for old, new in zip(pairs[::2], pairs[1::2], strict=True):
            assert old in other, f"Keep `{old}` in your code."
            other = other.replace(old, new, 1)
        names, text, problem = run(other, typed)
        assert not problem, f"With `{'` and `'.join(pairs[1::2])}` your code stops: {problem.strip().splitlines()[-1]}"
        return {**names, "_output": text}

    space.update(_output=printed, _source=code, _rerun=rerun, _with=changed)
    results = []
    for label, test in split_tests(tests):
        message = ""
        try:
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                exec(compile(test, "test.py", "exec"), space)
            passed = True
        except AssertionError as problem:
            passed, message = False, str(problem)
        except NameError as problem:
            passed, message = False, f"Your code has no `{problem.name}`. Check the spelling."
        except Exception as problem:
            passed, message = False, f"{type(problem).__name__}: {problem}"
        results.append((label, passed, message))
    return "", results
