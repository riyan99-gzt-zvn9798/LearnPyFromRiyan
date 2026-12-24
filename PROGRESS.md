# Progress

Read this first when starting a new session. The full brief is summarised at the bottom.

## Where things stand

| Step | State |
|---|---|
| 1. Go through the books | Every entry opened or tried and recorded in `sources.md`. Close reading happens lesson by lesson |
| 2. Plan the course | `SYLLABUS.md`, approved on 24 December 2026 |
| 3a. Site shell and one finished lesson | Approved on 24 December 2026 |
| 3b. Modules 1 to 12, how-to and syntax pages | **Written and checked on 25 December 2026** |
| 4. Final checks and report | See "Last full checks" |

On 24 December 2026 the user also asked for the name LearnFromRiyan at the top of the pages and in the titles, and for a side menu that folds, with buttons that react when you point at them. Both are done.

On 25 December 2026 the user asked for a luxury look: a splash screen, motion graphics on the home page only, animations, scroll effects and glass, with three themes to choose from. The design, with the reasons, is in `design/2026-12-25-luxury-redesign.md`. The site as it was before is in `backup/before-redesign-2026-12-25.zip`.

To see what exists, look in `content/`. A page that isn't finished is never put there.

## Next action

The site is complete. One part of the brief was only partly done: reading 2 to 4 books closely for every topic. See "Could still be done".

To change or add a page:

1. Use the python of a separate environment for `fill.py`, `projects.py`, `window.py` and `check.py`, with the packages of `tools/site/requirements.txt`. On this PC it's `%TEMP%\learnfromriyan-python\venv\Scripts\python`. `browser_check.py` runs with the ordinary python.
2. Read the matching chapters of its books (see "To fetch a book again" below), and write the page as `content/FORMAT.md` describes. Look at 3.6 for a lesson, 11.1 for a guide, 12.1 for a project.
3. Write `?` in the output blocks. `fill.py` fills in what the code prints, and `projects.py` what a terminal answers. Read it to see if that's what you meant.
4. Run `python tools/site/check.py --only=<id>` and `python tools/site/browser_check.py --only=<id>`. Both must end with "No problems found".
5. Name the chapters read in `tools/sources/notes.txt` (status `R` if a whole chapter was read), and run `python tools/sources/make_sources.py`.
6. Before publishing: `check.py --web` and `browser_check.py` without `--only`, and `tools/site/wording.py`.

In a lesson, code may only use what earlier lessons taught. The checks don't test this. Tests of exercises, guides and how-to pages may use anything.

## Last full checks

On 25 December 2026, after the redesign:

- `check.py`: 3,412 programs and results, 234 pages, 60,325 links, 500 exercises, 443 quiz questions. No problems. Links to other websites (`--web`) were last tried before the redesign, without problems; the only new outside address is the headline font.
- `browser_check.py --tabs=6` without `--only`: 234 pages at three widths (1280, 375 and 320), in the light and the emerald look, 1,186 code boxes and 500 exercises run in Chrome. It also checks the splash, the theme list, readable colours in all three looks, and that nothing stays hidden. No problems. Black and gold has the same layout as emerald; its colours were measured, and a few pages were looked at.
- Don't run two browser checks side by side: each tab starts its own Python, and this PC ran out of free memory.
- `wording.py`: only imports, error messages, standard outputs and short everyday phrases are shared with the books. Not run again: no lesson text changed.

## Could still be done

- A guide on GTK (Linux desktop apps). It was planned, but can't be tested on Windows. Whoever has Linux can write it.
- More step-by-step pictures in modules 10 to 12. There's one in 10.1, and one each in 12.11 (looking ahead), 12.12 (flooding a maze) and 12.15 (a sum becomes a tree).
- Reading more of the books in full. Eight were read for at least a whole chapter, and most of the others only in part. `sources.md` says for each one what was read.

Known limits:

- Browser checks were done in Chrome only, with phone sizes simulated. Firefox, Safari and a real phone haven't been tried.
- The steps for installing Python on a Mac and Linux come from the official docs. Only the Windows PC used here has run the code.
- Running code needs internet: Python and the fonts come from cdn.jsdelivr.net.
- 10 entries in the book list could not be opened; see "unreachable" in `sources.md`.

## Decisions so far

- Python 3.14 is the target: Pyodide 314.0.8 and the local Python are both 3.14. The official docs are at 3.15.
- `docs/` is the finished site. GitHub Pages can serve it as it is (Settings, Pages, branch, `/docs`). It also works by opening `docs/index.html` directly.
- Pyodide 314 only runs in "module" workers. Opened from disk, Chrome allows those only from a `data:` address, so `site/code.js` uses one there.
- `input()` reads from an "Input" box that appears when the code calls it.
- A browser can't interrupt running Python on GitHub Pages, so Stop ends the worker and the next Run starts Python again.
- Links to unwritten pages show as plain text and turn into links when the page appears.
- Where books disagree, the official docs decide. In 3.6 this affected the advice on deep copies.
- Books that say `int()` rounds down are wrong for negative numbers: it cuts towards zero. Module 1 follows the official docs.
- Look: program output is printed on green-bar listing paper, errors in red. In code and pictures a colour stands for a type of value. Font for lessons and code: Atkinson Hyperlegible, because it keeps 1, l, I, 0 and O apart. Headlines: Marcellus.
- Themes: Emerald, Black and gold (both dark) and Frosted glass (light). A new colour must be readable in all three; `browser_check.py` measures that.
- Only a few large surfaces blur what is behind them. Keep it that way, or long lessons scroll slowly.
- Never link to learnpythontherightway.com. The domain now belongs to a gambling site.

New since module 4, for whoever writes pages:

- Every run of a code box starts in a new, empty folder. A `given` block puts files in it. `terminal web` blocks are commands that install things, and only `check.py --web` runs them.
- Tracebacks leave out the lines inside Python's own library, and say so.
- `tools/site/runner.py` makes paths look the same on Windows as in the browser.
- The pictures can draw classes, objects, iterators and generators. A `picture` block draws bars, rows, grids, trees, graphs, boxes and timelines (`tools/site/pictures.py`).
- The page loads packages such as pytest, numpy and flask when code imports them (`site/worker.js`). `asyncio.run` works in the browser too.
- `plt.show()` works in a code box. `fill.py` saves the charts in `content/charts`, and `fill.py --all` makes every output on a page again.
- `check.py --only=9` runs the programs of one page, module or kind.
- `breakpoint()` works in a code box: the answers come from the Input box.
- `browser_check.py --only=5 --only=how-to` checks one module or one kind of page.

## Files

| File | What it is |
|---|---|
| `content/` | The lessons and how-to pages, as text. `FORMAT.md` explains the format |
| `site/` | Styles, page behaviour, and `harness.py`, which runs learners' code in the browser and in the checks |
| `site/motion.js` | Splash, reading line, things that glide in, stacking cards. The pages are complete without it |
| `site/ribbon.js` | The 3D paper ribbon on the home page (WebGL). Its text is real output, chosen by `printout()` in `build.py` |
| `docs/` | The built site. Don't edit it: change `content/` or `site/` and rebuild |
| `tools/site/build.py` | Builds `docs/` |
| `tools/site/fill.py` | Fills in the output of new examples |
| `tools/site/wording.py` | Looks for sentences that are too close to a book |
| `tools/site/check.py` | Builds, runs every program, checks every link |
| `tools/site/browser_check.py` | Uses every page in headless Chrome, at desktop (1280), phone (375) and small phone (320) width. Needs the `websockets` package. It keeps a copy of Pyodide in the temporary folder `learnfromriyan-python`, so it doesn't download Python for every page. One of its tests still uses the real download |
| `.claude/launch.json` | Lets Claude's browser pane show the site at localhost:8123 |
| `sources.md` | Every book, with status and reason. Generated, so don't edit it by hand |
| `SYLLABUS.md` | The course plan |
| `tools/sources/notes.txt` | What was found for each book. Edit this, then run `python tools/sources/make_sources.py` |
| `tools/sources/entries.json` | The 189 entries taken from the list |
| `tools/sources/*.py`, `crawl.json` | Scripts that fetch book pages as text for reading. Keep their output outside this project |

To fetch a book again, for example entry GE142, into a temporary folder. `list/entries.json` must be copied there first if `fetch.py` is used:

    python tools/sources/crawl.py <temp folder> tools/sources/crawl.json <group> 40

`<group>` is the `g` value of the book in `crawl.json`. web.archive.org is slow to connect, so allow 30 seconds.

## Brief, in short

- Static HTML, CSS and JavaScript for GitHub Pages; no backend. Lessons, how-to, syntax reference, projects.
- Code boxes run with Pyodide; show expected output and local steps where they can't.
- Step-by-step visuals, search, saved progress, dark mode, phone layout.
- Each lesson: plain-English intro, explained syntax, 3+ examples, common mistakes, 3-5 checked exercises with hints and solutions, a quiz, sources, related lessons.
- All text and code original; books credited; official Python 3 docs settle disagreements.
- No placeholder pages. Unfinished work stays out of the menu and is listed here.
- Done when: every source has a status; every example and solution has been run by a script and matches its shown output; every page has been checked in a browser at desktop and phone width with no console errors or broken links; a short final report is given.
