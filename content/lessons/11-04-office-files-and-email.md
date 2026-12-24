---
id: 11.4
title: Office files and email
summary: Let Python fill in Excel sheets, write Word documents, read PDFs and send the mail.
before: files and CSV (module 4), and installing packages (lesson 4.10)
related: 4.3, 4.6, 4.10, 9.5, 10.15
source: GE011 | Automate the Boring Stuff with Python, 3rd Edition | Al Sweigart | Chapter 14: Excel Spreadsheets, chapter 17: PDF and Word Documents, and chapter 20: Sending Email, Texts, and Push Notifications | https://automatetheboringstuff.com/3e/chapter17.html
---

## What it is and when to use it

Each month the same report. Fifty letters that only differ in a name. A folder with a hundred PDFs, and somewhere in there is one invoice. Work like that takes you hours, and Python a second.

| File | Package | What it's good at |
|---|---|---|
| Excel (`.xlsx`) | `openpyxl` | cells, formulas, colours, charts |
| Word (`.docx`) | `python-docx` | writing and changing documents |
| PDF | `pypdf` | reading text, splitting, joining |
| email | in Python itself | making and sending messages |

If you only want to *calculate* with a table from Excel, use pandas ([[9.5|lesson 9.5]]). Use `openpyxl` if it has to stay a neat Excel file, with colours and formulas.

These packages don't need Word or Excel. They read and write the files themselves, so it also works on a server.

## Set it up

```still "In your virtual environment"
python -m pip install openpyxl python-docx pypdf
```

Note that you install `python-docx`, but write `import docx`. The examples on this page run right here. The files that they make disappear afterwards, so in the examples we read them again to see what's in them.

## Examples

### An Excel sheet with formulas

```python "A bill for each customer"
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill

hours = [("Ana", "website", 6), ("Ana", "photos", 2.5), ("Bo", "repairs", 4)]
RATE = 45

book = Workbook()
sheet = book.active
sheet.title = "March"
sheet.append(["Customer", "What", "Hours", "Amount"])
for row, (customer, what, amount) in enumerate(hours, start=2):
    sheet.append([customer, what, amount, f"=C{row}*{RATE}"])
last = sheet.max_row
sheet.append(["Total", None, f"=SUM(C2:C{last})", f"=SUM(D2:D{last})"])

for cell in sheet[1]:
    cell.font = Font(bold=True, color="FFFFFF")
    cell.fill = PatternFill("solid", start_color="0B6238")
for cell in sheet["D"][1:]:
    cell.number_format = "#,##0.00"
sheet.column_dimensions["B"].width = 20
sheet.freeze_panes = "A2"
book.save("hours.xlsx")

again = load_workbook("hours.xlsx")["March"]
for row in again.iter_rows(values_only=True):
    print(row)
print(again["B2"].value, again["A1"].font.b)
```
```output
('Customer', 'What', 'Hours', 'Amount')
('Ana', 'website', 6, '=C2*45')
('Ana', 'photos', 2.5, '=C3*45')
('Bo', 'repairs', 4, '=C4*45')
('Total', None, '=SUM(C2:C4)', '=SUM(D2:D4)')
website True
```

`append` adds a row. Cells have names as in Excel (`"B2"`), and rows begin at 1, not at 0. A formula is a text that begins with `=`. **Excel** works it out when someone opens the file: `openpyxl` doesn't calculate.

If you open a file that was saved by Excel and want the results instead of the formulas, use `load_workbook("hours.xlsx", data_only=True)`.

### A letter for everyone

```python "Fill in a Word document"
from datetime import date

from docx import Document

people = [
    {"name": "Ana Silva", "event": "Choir & soup", "day": date(2027, 4, 2)},
    {"name": "Bo Berg", "event": "Bicycle repair", "day": date(2027, 3, 6)},
]

def letter(person):
    document = Document()
    document.add_heading(person["event"], level=1)
    text = document.add_paragraph(f"Dear {person['name']}, we'll see you on ")
    text.add_run(f"{person['day']:%A} {person['day'].day} {person['day']:%B}").bold = True
    text.add_run(".")
    document.add_paragraph("What to bring:")
    for thing in ["good spirits", "a cup"]:
        document.add_paragraph(thing, style="List Bullet")
    return document

for person in people:
    letter(person).save(f"letter {person['name']}.docx")

document = Document("letter Bo Berg.docx")
for paragraph in document.paragraphs:
    print(f"[{paragraph.style.name}] {paragraph.text}")
print([run.text for run in document.paragraphs[1].runs if run.bold])
```
```output
[Heading 1] Bicycle repair
[Normal] Dear Bo Berg, we'll see you on Saturday 6 March.
[Normal] What to bring:
[List Bullet] good spirits
[List Bullet] a cup
['Saturday 6 March']
```

A document consists of **paragraphs**, and a paragraph of **runs**: pieces of text that look the same. So a bold word is a run of its own. If you want to use the letterhead of your organisation, open that file with `Document("letterhead.docx")`, and add your text to it.

### Look for something in a PDF

```python "Which page is it on?"
from io import BytesIO

from fpdf import FPDF
from pypdf import PdfReader, PdfWriter

# First we make a PDF, to have something to look in
pdf = FPDF()
pdf.set_font("Helvetica", size=14)
for text in ["Invoice 2041 for Ana Silva. Total 382.50", "Invoice 2042 for Bo Berg. Total 180.00", "Our conditions"]:
    pdf.add_page()
    pdf.write(text=text)
pdf.output("invoices.pdf")

reader = PdfReader("invoices.pdf")
print(len(reader.pages), "pages")
for number, page in enumerate(reader.pages, start=1):
    if "Bo Berg" in page.extract_text():
        print("found on page", number)
        writer = PdfWriter()
        writer.add_page(page)
        writer.write("invoice Bo Berg.pdf")

print(PdfReader("invoice Bo Berg.pdf").pages[0].extract_text())
```
```output
3 pages
found on page 2
Invoice 2042 for Bo Berg. Total 180.00
```

A PDF is made for looking at, and not for reading by programs. Often `extract_text` works well. Sometimes the words come out in a strange order. And if the PDF is a scan, there's only a picture in it, and you get an empty text. (The package `fpdf2` makes PDFs. You only need it for this example.)

### A realistic one: write emails, and then send them

```python "First look, then send"
import smtplib
from email.message import EmailMessage

def make_message(sender, person, attachment=None):
    message = EmailMessage()
    message["From"] = sender
    message["To"] = person["email"]
    message["Subject"] = f"Your invoice, {person['name']}"
    message.set_content(f"Dear {person['name']},\n\nYou'll find your invoice in the attachment.\n\nKind regards,\nthe bakery\n")
    if attachment:
        name, data = attachment
        message.add_attachment(data, maintype="application", subtype="pdf", filename=name)
    return message

def send_all(messages, connect, really=False):
    """Without really=True, it only shows what it would do."""
    if not really:
        for message in messages:
            files = [part.get_filename() for part in message.iter_attachments()]
            print(f"to {message['To']}: {message['Subject']} {files}")
        return 0
    with connect() as server:
        for message in messages:
            server.send_message(message)
    return len(messages)

class PretendedServer:
    """For trying things out: it keeps the messages, and doesn't send anything."""
    sent = []

    def __enter__(self):
        return self

    def __exit__(self, *problem):
        return False

    def send_message(self, message):
        self.sent.append(message["To"])

people = [{"name": "Ana", "email": "ana@example.com"}, {"name": "Bo", "email": "bo@example.com"}]
messages = [make_message("bakery@example.com", person, (f"{person['name']}.pdf", b"%PDF-...")) for person in people]

send_all(messages, PretendedServer)
print("sent:", send_all(messages, PretendedServer, really=True), PretendedServer.sent)
```
```output
to ana@example.com: Your invoice, Ana ['Ana.pdf']
to bo@example.com: Your invoice, Bo ['Bo.pdf']
sent: 2 ['ana@example.com', 'bo@example.com']
```

To really send them, you replace `PretendedServer` with a function that connects to your own mail server:

```still "With your real mail account"
import os

def connect():
    server = smtplib.SMTP_SSL("smtp.example.com", 465)
    server.login("bakery@example.com", os.environ["MAIL_PASSWORD"])
    return server

send_all(messages, connect, really=True)
```

You'll find the name of the server in the help pages of your email provider. With many providers, such as Gmail, your normal password doesn't work here. You have to make an **app password** in the settings of your account. Keep it in an environment variable ([[4.11|lesson 4.11]]), and never in your code.

Before you send something to a hundred people: look at the list first, then send one to yourself, and only then all of them. An email can't be taken back.

## Common mistakes

### The file is open in Excel

```still "PermissionError: [Errno 13] Permission denied: 'hours.xlsx'"
book.save("hours.xlsx")
```

On Windows, you can't write to a file that's open in Excel or Word. Close it first.

### Overwriting the original

`save` with the same name replaces the file, without asking. And some things that `openpyxl` doesn't know, such as certain pictures and shapes, can get lost. So always save under a new name.

### Replacing a word in Word

If you do `paragraph.text = paragraph.text.replace(...)`, the paragraph becomes one run, and all bold and italics are gone. Change `run.text` instead. The word may be cut into two runs, though, even if you can't see it.

### Mail that ends up as spam

Hundreds of identical messages from a normal account will be blocked. For a newsletter, use a service that's made for it. They also take care of the link to unsubscribe, which the law requires in many countries.

## Exercises

::: exercise sheet-report "A sheet from a dictionary"
Write `make_sheet(sales)`. `sales` is a dictionary with a name and an amount for each product. It returns a `Workbook` with one sheet, `Sales`: a heading row `Product`, `Amount`, then the products, highest amount first, and at the end a row `Total` with a formula that adds them up. The heading row and the total row are bold.

```starter
from openpyxl import Workbook
from openpyxl.styles import Font

def make_sheet(sales):
    book = Workbook()
    return book

book = make_sheet({"tea": 12, "pie": 30})
print(list(book.active.values))
```
hint: `sorted(sales.items(), key=lambda pair: -pair[1])`
hint: With n products, the amounts are in `B2` up to `B{n + 1}`.
hint: `for cell in sheet[1]: cell.font = Font(bold=True)`, and the same for `sheet[sheet.max_row]`.
```solution
from openpyxl import Workbook
from openpyxl.styles import Font

def make_sheet(sales):
    book = Workbook()
    sheet = book.active
    sheet.title = "Sales"
    sheet.append(["Product", "Amount"])
    for product, amount in sorted(sales.items(), key=lambda pair: -pair[1]):
        sheet.append([product, amount])
    sheet.append(["Total", f"=SUM(B2:B{len(sales) + 1})"])
    for row in (1, sheet.max_row):
        for cell in sheet[row]:
            cell.font = Font(bold=True)
    return book

book = make_sheet({"tea": 12, "pie": 30})
print(list(book.active.values))
```

```tests
_s = make_sheet({"tea": 12, "pie": 30, "bun": 5}).worksheets[0]
_v = list(_s.values)
# The name and the heading
assert _s.title == "Sales" and _v[0] == ("Product", "Amount"), f"The sheet is called {_s.title!r}, and the first row is {_v[0] if _v else None}."
# Highest first
assert _v[1:4] == [("pie", 30), ("tea", 12), ("bun", 5)], f"The rows are {_v[1:4]}."
# The total
assert _v[4:] == [("Total", "=SUM(B2:B4)")], f"The last row is {_v[4:]}, and should be ('Total', '=SUM(B2:B4)')."
# With another number of products
assert list(make_sheet({"tea": 1}).worksheets[0].values)[-1][1] == "=SUM(B2:B2)"
# Bold
assert [bool(_s.cell(_r, 1).font.b) for _r in range(1, 6)] == [True, False, False, False, True], "Only the first and the last row should be bold."
```
```wrong
from openpyxl import Workbook
from openpyxl.styles import Font

def make_sheet(sales):
    book = Workbook()
    sheet = book.active
    sheet.title = "Sales"
    sheet.append(["Product", "Amount"])
    for product, amount in sorted(sales.items(), key=lambda pair: -pair[1]):
        sheet.append([product, amount])
    sheet.append(["Total", sum(sales.values())])
    for row in (1, sheet.max_row):
        for cell in sheet[row]:
            cell.font = Font(bold=True)
    return book
```
:::

::: exercise mail-merge "Fill in the gaps"
Write `invitations(template, people)`. The template is a text such as `Dear {name}, bring {thing}.`, and each person is a dictionary that also has an `email`. It returns a list with an `EmailMessage` for each person: `To` is the address, `Subject` is `Invitation`, and the text is filled in. People without an email address are skipped. If a gap can't be filled, a `ValueError` says who it's about.

```starter
from email.message import EmailMessage

def invitations(template, people):
    return []

for message in invitations("Dear {name}, bring {thing}.", [{"name": "Ana", "thing": "tea", "email": "ana@example.com"}]):
    print(message)
```
hint: `template.format(**person)` fills in the gaps, and gives a `KeyError` if something is missing.
hint: `person.get("email")` is `None` if it isn't there.
```solution
from email.message import EmailMessage

def invitations(template, people):
    messages = []
    for person in people:
        if not person.get("email"):
            continue
        try:
            text = template.format(**person)
        except KeyError as missing:
            raise ValueError(f"no {missing} for {person.get('name', person['email'])}") from None
        message = EmailMessage()
        message["To"] = person["email"]
        message["Subject"] = "Invitation"
        message.set_content(text)
        messages.append(message)
    return messages

for message in invitations("Dear {name}, bring {thing}.", [{"name": "Ana", "thing": "tea", "email": "ana@example.com"}]):
    print(message)
```

```tests
_t = "Dear {name}, bring {thing}."
_p = [{"name": "Ana", "thing": "tea", "email": "ana@example.com"}, {"name": "Cleo", "thing": "pie"}, {"name": "Bo", "thing": "cake", "email": "bo@example.com"}, {"name": "Dan", "thing": "jam", "email": ""}]
_m = invitations(_t, _p)
# Only people with an address
assert [_x["To"] for _x in _m] == ["ana@example.com", "bo@example.com"], f"The messages go to {[_x['To'] for _x in _m]}."
# The subject and the text
assert all(_x["Subject"] == "Invitation" for _x in _m)
assert [_x.get_content().strip() for _x in _m] == ["Dear Ana, bring tea.", "Dear Bo, bring cake."], f"The texts are {[_x.get_content() for _x in _m]}."
# Something is missing
try:
    invitations(_t, [{"name": "Eva", "email": "eva@example.com"}])
except ValueError as _problem:
    assert "Eva" in str(_problem), f"The message should say who it's about: {_problem}"
else:
    raise AssertionError("If there's no thing for Eva, there should be a ValueError.")
```
```wrong
from email.message import EmailMessage

def invitations(template, people):
    messages = []
    for person in people:
        message = EmailMessage()
        message["To"] = person.get("email", "")
        message["Subject"] = "Invitation"
        message.set_content(template.format(**person))
        messages.append(message)
    return messages
```
:::

## Where to go next

- Let your report run each morning: with Task Scheduler on Windows, or `cron` on Mac and Linux.
- Read mail with `imaplib` and the package `email`, both in Python.
- [openpyxl](https://openpyxl.readthedocs.io/), [python-docx](https://python-docx.readthedocs.io/) and [pypdf](https://pypdf.readthedocs.io/) have good documentation.
- For Google Sheets, there's `gspread`. Sheets has its own address on the internet, and a file with a key.
