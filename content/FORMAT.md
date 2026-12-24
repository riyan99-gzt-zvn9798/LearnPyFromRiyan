# How to write a page

Each page is one text file. `python tools/site/build.py` turns it into HTML. A mistake in the format stops the build and names the file, so nothing goes missing quietly.

- Lessons: `content/lessons/<module>-<two digits>-<name>.md`, for example `3-06-references-and-copying.md`
- How-to pages: `content/how-to/<name>.md`
- Syntax reference: `content/syntax/<number>-<name>.md`. The number sets the order in the menu and isn't part of the address.

A file that exists is in the menu, the search and the home page. So don't add a file until the page is finished.

## Header

    ---
    id: 3.6                         (lessons only)
    title: References and copying
    summary: One sentence. It may hold `code`.
    before: lists and functions     (optional: "You should already know ...")
    related: 3.1, how-to/copy-a-list-or-dictionary
    source: GE142 | Book title | Author | chapter | https://...
    ---

`source` can be repeated. The first part is the ID in `sources.md`. Only list what was really read.

## Text

Paragraphs, `##` and `###` headings, `- ` and `1. ` lists, tables, `> ` for a "Try this" note, `` `code` ``, `**bold**`, `*italic*`, `[text](https://...)`.

In a table, write `\|` for a `|` inside a cell.

`[[3.7|sets]]` links to another page. Until that page exists it shows as plain text, and it becomes a link by itself later.

Every lesson needs these `##` sections: What it is and when to use it, The syntax, Examples, Common mistakes, Exercises, Quiz.

## Blocks

A runnable example. The output must be exactly what Python prints. Add `wrong` or `fixed` after `python` in "Common mistakes". For a program that calls `input()`, add an `input` block after the output, one answer per line.

    ```python "Title"
    print("hi")
    ```
    ```output
    hi
    ```

Code to look at, without a Run button or an output. Nothing checks it, so use it only for code that can't run here, such as an endless loop. It can be marked `wrong`.

    ```still "Title"
    while True:
        pass
    ```

The syntax, part by part. Each part must appear in the code.

    ```syntax
    b = a.copy()
    ---
    b :: The new name.
    .copy() :: Makes a new list.
    ```

A step-by-step picture. The build runs the code and records each step, so write one caption per step. If the number is wrong, the build says which lines ran. It can draw numbers, strings, lists, tuples, dictionaries and functions, including names inside a running function. Other pictures (bars for sorting, trees) need a new drawing in `site/visual.js` and `tools/site/tracer.py`. Keep names and values short, so it fits a phone.

    ```visual "Title"
    a = [1]
    b = a
    ---
    - Caption for step 1
    - Caption for step 2
    ```

A project with several files that grows on the page (Django, for instance). `check.py` builds it in a new folder, step by step in the order of the page, and runs the commands in between. A block can also change a file that's there already.

    ```project blog/views.py "The first page"
    (the whole file)
    ```
    ```project mysite/settings.py below `INSTALLED_APPS = [` "Tell Django about it"
        "blog",
    ```
    ```project mysite/urls.py instead of `path("admin/"` "Another address"
    (new lines for that one line)
    ```
    ```terminal project "Try it"
    $ python manage.py check
    System check identified no issues (0 silenced).
    ```

Answers of only `?` are filled in by `python tools/site/projects.py <page>`. It also saves the finished project as `content/files/<page>.zip`, for a download. Run it again after each change, in the order of the lessons. With `continues: 10-11-django-your-first-project` in the head of the page, the project begins with the files of that page. A file with nothing in it is a `project` block with an empty body. After `$ python manage.py shell`, lines with `>>>` are typed in Django's own shell.

    ```download 10-11-django-your-first-project "The project at the end of this lesson"
    A sentence behind the link.
    ```

A program that opens a window (Tkinter, Pygame or Kivy). The page shows the program and the picture. The second part isn't shown: it's what the test does in the window, with `wait()`, `shot()` and `yield`, as `tools/site/window.py` explains. The third part says what's in the picture, for people who can't see it. `python tools/site/window.py <page>` takes the pictures. Without a picture, leave out its name and the third part.

    ```window counter.py tk-counter.png "Click, and something happens"
    (the program)
    ---
    button.invoke(); wait(); assert count.get() == 1
    ---
    A small window with the number 1.
    ```

A picture that you made yourself, from `content/images`:

    ```image django-admin.png "The admin, with the events"
    What's in the picture, for people who can't see it.
    ```

A `given` file that several pages use is kept in `content/given`. It's folded on the page:

    ```given playground.py from django-playground "The settings for the code boxes"
    ```

A picture of anything else: bars for sorting, trees, grids, graphs, timelines. The first part is the code on the page, the second part (not shown) says how to draw it, and then the captions. The code really runs, line by line. `draw(line, v, stack)` gets the line that just ran and the variables, and returns a picture, or `None` to skip the line. Without code, make a list called `steps`. The drawing functions are in `tools/site/pictures.py`: `bars`, `row`, `grid`, `tree`, `graph`, `lanes`, `boxes` and `words`. Put drawings below each other with `+`. The looks are `now`, `good`, `bad`, `dim`, `wait`, `a`, `b` and `c`. Keep it under 280 wide, so it fits a phone.

    ```picture "Title"
    for i in range(3):
        total += items[i]
    ---
    def draw(line, v, stack):
        if line == 2: return bars(v["items"], now=[v["i"]])
    ---
    - One caption per picture
    ```

A picture of a string being indexed and sliced. The first line makes the string, and every line after it is one index or slice. Write one caption per line. Keep the string to 8 characters, so it fits a small phone.

    ```slices "Title"
    word = "painting"
    word[0:5]
    ---
    - Caption for the first line
    - Caption for the slice
    ```

A table of results. `check.py` works out every expression. Lines before `---` are shown above the table and run first. Leave them out, and the `---` too, if there are none. For an expression that fails, the result is the name of the error.

    ```values "Title"
    word = "tea"
    ---
    word.upper() :: 'TEA' :: all capitals
    word[9] :: IndexError :: no such position
    ```

A file that comes with the page. It is shown on the page, and every program in a code box or exercise on that page finds it in its folder. The name may hold folders (`shapes/round.py`). An empty file has nothing between the fences.

    ```given scores.csv "The file scores.csv"
    name,points
    Ada,12
    ```

Programs in code boxes can also make, read and delete files themselves. Every run starts in a new folder that holds only the given files. Tests run in the same folder, right after the learner's code.

A program to run on the reader's own computer. It has a Copy button and no Run button. `check.py` saves it under this name and runs it. An `input` block can follow the output.

    ```local today.py "Title"
    print("hi")
    ```
    ```output
    hi
    ```

What you type in a terminal, and the answers. `$` starts a command and `>>>` starts a line at the Python prompt. `check.py` types each line again. It knows `python` with a file or `-m module` and its options, `python --version` and `cd`; the files must be in `local` or `given` blocks on the same page. A line of `...` in an answer stands for lines that differ from computer to computer. Add other commands to `check_terminal` when a page needs them.

    ```terminal "Title"
    $ python today.py
    hi
    ```

`terminal web` is for commands that install things. Only `check.py --web` runs them, really and in order, in a new folder with the given files. Anywhere in an answer, `...` stands for text that can differ.

An exercise. The text before the solution is the task, and the text after it is shown with the solution. In `tests`, each `# ...` line says what is checked, and the code under it must not raise an error. For a program that calls `input()`, add an `input` block after the starter. Tests can use:

- `_output`: what was printed
- `_source`: the learner's code
- `_rerun("30\n12")`: runs the code again with other input and gives what it printed
- `_with("price = 18", "price = 20")`: runs the code again with one piece replaced, and gives its variables plus `_output`. It takes more pairs if needed. Use it to catch answers that are typed in instead of calculated.

Names made in tests start with `_`. `wrong` blocks aren't shown: they are likely mistakes that the tests must catch.

    ::: exercise some-key "Title"
    The task.

    ```starter
    ```
    hint: First hint.
    ```solution
    ```
    Why it works.

    ```tests
    # The list has two items
    assert len(items) == 2, "Message for the learner."
    ```
    ```wrong
    ```
    :::

A quiz. Mark the right answer with `+`. If a question has code, the right answer must be exactly what the code prints. Two lines of output are written as `` `A` and then `B` ``.

    ```quiz
    ? What does this print?
    | print(1 + 1)
    + `2` :: Why it's right.
    - `11` :: Why it's wrong.
    - `1` :: Why it's wrong.
    ```

## Checks

    python tools/site/check.py --web
    python tools/site/browser_check.py --only=3.6

The first builds the site, runs all the code and opens every link. The second uses the pages in headless Chrome. Both must end with "No problems found".

## Guides and projects

They're lessons too, with other headings. A guide (module 11) has "What it is and when to use it", "Set it up", "Examples", "Exercises" (one or more) and "Where to go next". A project (module 12) has "What you'll make", "Step by step" (two or more exercises, each of which begins with the solution of the one before it), "The whole program" and "Go further". `check.py` looks for these.

In a code box, `picture.show()` of Pillow shows the picture below the output, and a `.wav` file that the program makes can be played there.
