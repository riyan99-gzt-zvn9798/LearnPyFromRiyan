---
title: How do I send an email?
summary: Make an `EmailMessage`, and send it with `smtplib.SMTP_SSL`.
related: 11.4, how-to/read-a-setting-from-the-environment
source: GE093 | Python documentation | Python Software Foundation | library, email: Examples | https://docs.python.org/3/library/email.examples.html
source: GE011 | Automate the Boring Stuff with Python | Al Sweigart | chapter 20, Sending Email, Texts, and Push Notifications | https://automatetheboringstuff.com/3e/chapter20.html
---

## Short answer

```still "With your own mail account"
import os
import smtplib
from email.message import EmailMessage

message = EmailMessage()
message["From"] = "ana@example.com"
message["To"] = "bo@example.com"
message["Subject"] = "Lunch?"
message.set_content("Are you free at one?")

with smtplib.SMTP_SSL("smtp.example.com", 465) as server:
    server.login("ana@example.com", os.environ["MAIL_PASSWORD"])
    server.send_message(message)
```

The name of the server is in the help pages of your provider. Many providers, such as Gmail, want an **app password** here, which you make in the settings of your account.

## Look at it before you send it

```python "With a file"
from email.message import EmailMessage

message = EmailMessage()
message["To"] = "bo@example.com, cleo@example.com"
message["Subject"] = "The menu"
message.set_content("Here it is.")
message.add_attachment("tea\npie\n", filename="menu.txt")

print(message["To"], "-", message["Subject"])
for part in message.walk():
    if not part.is_multipart():
        print(part.get_content_type(), part.get_filename(), repr(part.get_content()))
```
```output
bo@example.com, cleo@example.com - The menu
text/plain None 'Here it is.\n'
text/plain menu.txt 'tea\npie\n'
```

For a PDF or a photo, read the bytes, and say what it is: `message.add_attachment(path.read_bytes(), maintype="application", subtype="pdf", filename=path.name)`.

For many people at once, see [[11.4|the guide on office files and email]].
