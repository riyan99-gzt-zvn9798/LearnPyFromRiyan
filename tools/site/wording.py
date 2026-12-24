"""Finds runs of 7 or more words that our pages share with the books. Run from the project root:

    python tools/site/wording.py <folder with the text files of the books you read>

Error messages and short everyday phrases will turn up. Reword anything else.
"""
import pathlib
import re
import sys

SIZE = 7


def words(text):
    return re.findall(r"[a-z0-9']+", text.lower().replace("’", "'"))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    books, found = {}, 0
    for path in pathlib.Path(sys.argv[1]).rglob("*.txt"):
        w = words(path.read_text(encoding="utf-8", errors="replace"))
        for i in range(len(w) - SIZE + 1):
            books.setdefault(tuple(w[i:i + SIZE]), path.name)
    for path in sorted(pathlib.Path("content").glob("*/*.md")):
        w, i = words(re.sub(r"^---\n.*?\n---\n", "", path.read_text(encoding="utf-8"), flags=re.S)), 0
        while i <= len(w) - SIZE:
            book = books.get(tuple(w[i:i + SIZE]))
            if not book:
                i += 1
                continue
            end = i
            while end <= len(w) - SIZE and tuple(w[end:end + SIZE]) in books:
                end += 1
            print(f"{path.name} and {book}: {' '.join(w[i:end + SIZE - 1])}")
            found += 1
            i = end + SIZE - 1
    print(f"{found} shared runs, compared with {len(books)} in the books")


if __name__ == "__main__":
    main()
