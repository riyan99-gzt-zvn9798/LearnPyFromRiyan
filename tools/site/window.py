"""Runs programs that open a window (```window blocks), without showing anything on the screen.

    python tools/site/window.py content/lessons/11-01-tkinter.md      run them, and save the pictures for the page

Such a block has the program, a line ---, and then what to do with the window. That second part isn't on
the page. It runs when the window is open, and it can use everything in the program:

    button.invoke(); wait(); assert label["text"] == "5"       Tkinter
    hold(pygame.K_RIGHT); yield 30; assert player.x > 100       Pygame and Kivy: yield waits for so many frames
    shot()                                                      takes the picture

Without shot(), the picture is what the window looks like at the end.
"""
import ctypes
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import textwrap
import traceback

HERE = pathlib.Path(__file__).resolve()


def run_block(code, steps, files, picture=None):
    """Run a program in a new folder with these files. Returns what it printed, plus the error if there was one."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        for name, text in files.items():
            path = pathlib.Path(folder, name)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        pathlib.Path(folder, "_program.py").write_text(code, encoding="utf-8")
        pathlib.Path(folder, "_steps.py").write_text(steps, encoding="utf-8")
        env = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHON_COLORS": "0", "PYTHONDONTWRITEBYTECODE": "1", "KIVY_HOME": folder, "APPDATA": folder, "LOCALAPPDATA": folder,
               "KIVY_NO_CONSOLELOG": "1", "KIVY_NO_FILELOG": "1", "KIVY_NO_ARGS": "1", "PYGAME_HIDE_SUPPORT_PROMPT": "1"}
        done = subprocess.run([sys.executable, str(HERE), "--inside", str(picture or "")], cwd=folder, env=env, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, text=True, encoding="utf-8", timeout=40)
        return done.stdout + ("" if done.returncode == 0 else f"\n(stopped with code {done.returncode})")


# ----- inside the new process -------------------------------------------------

def hidden_desktop():
    """Windows can have more desktops than the one you see. Windows that open there don't disturb anybody."""
    if os.name != "nt":
        return
    user32 = ctypes.windll.user32
    user32.CreateDesktopW.restype = ctypes.c_void_p
    desktop = user32.CreateDesktopW("learnfromriyan-tests", None, None, 0, 0x10000000, None)
    if not desktop or not user32.SetThreadDesktop(ctypes.c_void_p(desktop)):
        raise SystemExit("couldn't open a hidden desktop")
    ctypes.windll.shcore.SetProcessDpiAwareness(1)


def photograph(handle, name, title):
    """What's in a window, with a plain title bar above it: on a hidden desktop, Windows draws an old-fashioned one."""
    from ctypes import wintypes
    from PIL import Image, ImageDraw, ImageFont
    user32, gdi32 = ctypes.windll.user32, ctypes.windll.gdi32
    for function in (user32.GetDC, gdi32.CreateCompatibleDC, gdi32.CreateCompatibleBitmap):
        function.restype = ctypes.c_void_p
    box = wintypes.RECT()
    user32.GetClientRect(ctypes.c_void_p(handle), ctypes.byref(box))
    wide, high = box.right, box.bottom
    window = ctypes.c_void_p(user32.GetDC(ctypes.c_void_p(handle)))
    memory = ctypes.c_void_p(gdi32.CreateCompatibleDC(window))
    bitmap = ctypes.c_void_p(gdi32.CreateCompatibleBitmap(window, wide, high))
    gdi32.SelectObject(memory, bitmap)
    user32.PrintWindow(ctypes.c_void_p(handle), memory, 1)          # 1: without the frame

    class Header(ctypes.Structure):
        _fields_ = [("size", wintypes.DWORD), ("wide", wintypes.LONG), ("high", wintypes.LONG), ("planes", wintypes.WORD), ("bits", wintypes.WORD),
                    ("compression", wintypes.DWORD), ("rest", wintypes.DWORD * 5)]
    header = Header(40, wide, -high, 1, 32, 0)
    data = ctypes.create_string_buffer(wide * high * 4)
    gdi32.GetDIBits(memory, bitmap, 0, high, data, ctypes.byref(header), 0)
    bar = 30
    picture = Image.new("RGB", (wide, high + bar), "#dfe3e6")
    picture.paste(Image.frombuffer("RGB", (wide, high), data, "raw", "BGRX", 0, 1), (0, bar))
    draw = ImageDraw.Draw(picture)
    draw.text((10, bar / 2), title, fill="#222", font=ImageFont.truetype("segoeui.ttf", 14), anchor="lm")
    draw.line([(wide - 20, 10), (wide - 11, 19)], fill="#444")
    draw.line([(wide - 11, 10), (wide - 20, 19)], fill="#444")
    picture.save(name)


def with_tkinter(space, steps, picture):
    import time
    import tkinter

    def mainloop(self, n=0):
        window = self.winfo_toplevel()

        def wait(seconds=0.1):
            end = time.monotonic() + seconds
            while time.monotonic() < end and window.winfo_exists():
                window.update()
                time.sleep(0.005)

        def shot():
            if picture:
                wait(0.2)
                photograph(int(window.wm_frame(), 16), picture, window.wm_title())
            taken.append(True)

        taken = []
        wait(0.3)
        exec(compile(steps, "steps", "exec"), space | {"wait": wait, "shot": shot, "window": window})
        try:
            if not taken:
                shot()
            window.destroy()
        except tkinter.TclError:
            pass                    # the program closed the window itself

    tkinter.Misc.mainloop = tkinter.mainloop = mainloop


def as_frames(steps, space, helpers):
    """The steps as a generator. Each yield waits for a frame, or for that many."""
    names = {**space, **helpers} if space is None else space
    names.update(helpers)
    exec(compile("def _steps():\n" + textwrap.indent(steps + "\nyield", "    "), "steps", "exec"), names)
    for frames in names["_steps"]():
        for _ in range(frames or 1):
            yield


def with_pygame(space, steps, picture):
    os.environ["SDL_VIDEODRIVER"] = os.environ["SDL_AUDIODRIVER"] = "dummy"
    import collections
    import pygame
    held, taken, now, real_flip, real_update, real_pressed = set(), [], [0.0], pygame.display.flip, pygame.display.update, pygame.key.get_pressed

    class Clock:
        """As fast as possible, but the game thinks that each frame took its normal time."""

        def tick(self, fps=60):
            now[0] += 1000 / (fps or 60)
            return round(1000 / (fps or 60))

        tick_busy_loop = tick

        def get_fps(self):
            return 60.0

    def shot():
        if picture:
            pygame.image.save(pygame.display.get_surface(), picture)
        taken.append(True)

    def hold(key):
        held.add(key)
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=key, mod=0, unicode=""))

    def let_go(key):
        held.discard(key)
        pygame.event.post(pygame.event.Event(pygame.KEYUP, key=key, mod=0))

    def press(key):
        hold(key)
        let_go(key)

    def click(position, button=1):
        for kind in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
            pygame.event.post(pygame.event.Event(kind, pos=position, button=button))

    frames, counted = as_frames(steps, space, dict(shot=shot, hold=hold, let_go=let_go, press=press, click=click)), [0]

    def flip(*_):
        real_flip()
        counted[0] += 1
        if counted[0] > 20000:
            raise SystemExit("the program didn't stop when its window was closed")
        try:
            next(frames)
        except StopIteration:
            if not taken:
                shot()
            pygame.event.post(pygame.event.Event(pygame.QUIT))

    pygame.time.Clock, pygame.display.flip, pygame.display.update = Clock, flip, flip
    pygame.time.get_ticks = lambda: round(now[0])
    pygame.key.get_pressed = lambda: collections.defaultdict(bool, dict.fromkeys(held, True))


def with_kivy(space, steps, picture):
    from kivy.config import Config
    Config.set("graphics", "window_state", "hidden")
    Config.set("graphics", "width", "300")
    Config.set("graphics", "height", "380")
    Config.set("graphics", "multisamples", "0")
    for option, _ in Config.items("input"):          # pens and touch screens: they need a window that's really there
        if option != "mouse":
            Config.remove_option("input", option)
    from kivy.app import App
    from kivy.clock import Clock
    real_run, taken, wrong = App.run, [], []

    def shot():
        if picture:
            App.get_running_app().root.export_to_png(picture)
        taken.append(True)

    def run(self):
        def each_frame(_):
            try:
                next(frames)
                return True
            except StopIteration:
                if not taken:
                    shot()
            except BaseException as problem:
                wrong.append(problem)
            self.stop()

        frames = as_frames(steps, space, {"shot": shot, "app": self})
        Clock.schedule_once(lambda _: Clock.schedule_interval(each_frame, 0), 0.5)
        real_run(self)
        if wrong:
            raise wrong[0]

    App.run = run


def inside(picture):
    code, steps = (pathlib.Path(name).read_text(encoding="utf-8") for name in ("_program.py", "_steps.py"))
    sys.path.insert(0, os.getcwd())
    sys.argv = ["program.py"]
    space = {"__name__": "__main__", "__file__": "program.py"}
    text = code + "".join(p.read_text(encoding="utf-8") for p in pathlib.Path().glob("*.py") if p.name[0] != "_")
    used = {name for name in ("tkinter", "pygame", "kivy") if re.search(rf"^\s*(import|from) {name}\b", text, re.M)}
    if "kivy" not in used:                           # Kivy needs the graphics card. It gets an invisible window instead
        hidden_desktop()
    for name, prepare in (("tkinter", with_tkinter), ("pygame", with_pygame), ("kivy", with_kivy)):
        if name in used:
            prepare(space, steps, picture)
    try:
        exec(compile(code, "program.py", "exec"), space)
    except Exception:
        traceback.print_exc(file=sys.__stderr__)       # Kivy has its own idea of sys.stderr
        sys.exit(1)


if __name__ == "__main__":
    if sys.argv[1] == "--inside":
        inside(sys.argv[2])
    else:
        from pages import CONTENT, load_one
        sys.stdout.reconfigure(encoding="utf-8")
        for name in sys.argv[1:]:
            page = load_one(pathlib.Path(name))
            for window in page.windows:
                print(f"--- {window.title}")
                print(run_block(window.code, window.steps, page.given, window.picture and CONTENT / "images" / window.picture), end="")
