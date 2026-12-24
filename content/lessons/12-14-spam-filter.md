---
id: 12.14
title: Spam filter
summary: Teach your program to recognise junk mail from examples, and measure honestly how good it is.
before: dictionaries and Counter (lessons 3.5 and 7.3), and machine learning (lessons 9.13 to 9.15)
related: 7.1, 7.3, 9.12, 9.14, 9.15, 9.16
source: GE074 | Natural Language Processing with Python | Steven Bird, Ewan Klein and Edward Loper | 6. Learning to Classify Text | https://www.nltk.org/book/ch06.html
source: GE097 | Python Data Science Handbook | Jake VanderPlas | In Depth: Naive Bayes Classification | https://jakevdp.github.io/PythonDataScienceHandbook/05.05-naive-bayes.html
---

## What you'll make

```still "This is how it goes"
spam 100%  WIN a FREE phone!!! Click http://prizes.example
ham    5%  Are you free for lunch on Tuesday?
```

You could write rules: "if the word *free* is in it, it's spam". But then you'll miss a mail from a friend who's free on Friday. And the spammers write *fr3e* next week. So you let the program learn from examples: these are good messages, those are spam, find the difference yourself.

The method is called **naive Bayes**. It's more than 60 years old, small enough to write yourself, and it kept our mailboxes usable for a long time. In [[9.14|lesson 9.14]] you used ready-made models. Here you build one from nothing.

(Normal messages are called *ham*. Nobody quite knows why.)

## Step by step

### Step 1: from text to clues

The program looks at which words are in a message. But some clues aren't words: a link, an amount of money, words IN CAPITALS. Make a word out of those, too.

::: exercise spam-words "What stands out?"
Write `clues(text)`, which returns a **set** of words in small letters. Words are pieces of letters and `'`, of at least 2 signs. On top of that, these special clues if they're there:

- `<link>` for something that begins with `http://` or `https://`. The link itself doesn't count as words.
- `<money>` for a `$`, `€` or `£`
- `<capitals>` if there's a word of at least 3 letters that's all in capitals
- `<!!>` for two or more exclamation marks in a row

```starter
import re

def clues(text):
    return set(text.lower().split())

print(sorted(clues("WIN a FREE phone!!! Click http://prizes.example now, only $5")))
```
hint: First look for the link: `re.search(r"https?://\S+", text)`, and then take it out with `re.sub`.
hint: `re.findall(r"[a-z']{2,}", text.lower())` gives the words.
hint: `re.search(r"\b[A-Z]{3,}\b", text)` finds a word in capitals. Do that before you make small letters of it.
```solution
import re

LINK = re.compile(r"https?://\S+", re.IGNORECASE)

def clues(text):
    found = set()
    if LINK.search(text):
        found.add("<link>")
        text = LINK.sub(" ", text)
    if re.search(r"[$€£]", text):
        found.add("<money>")
    if re.search(r"\b[A-Z]{3,}\b", text):
        found.add("<capitals>")
    if "!!" in text:
        found.add("<!!>")
    return found | set(re.findall(r"[a-z']{2,}", text.lower()))

print(sorted(clues("WIN a FREE phone!!! Click http://prizes.example now, only $5")))
```

```tests
# Ordinary words
assert clues("Are we still on for lunch, Bo?") == {"are", "we", "still", "on", "for", "lunch", "bo"}, f"I got {clues('Are we still on for lunch, Bo?')}."
assert "don't" in clues("I don't know") and "i" not in clues("I don't know"), "don't is one word, and words of one letter don't count."
# A link
assert clues("see https://shop.example/WIN?x=1") == {"see", "<link>"}, f"The link itself doesn't count. I got {clues('see https://shop.example/WIN?x=1')}."
# Money, capitals, exclamation marks
assert clues("$5") == {"<money>"} and "<money>" in clues("only 5 €")
assert "<capitals>" in clues("a FREE phone") and "<capitals>" not in clues("OK, I am in Rome"), "Capitals only count for words of 3 letters or more."
assert "<!!>" in clues("hurry!!") and "<!!>" not in clues("Hi! Bye!")
# A set, and an empty text
assert isinstance(clues("a tea tea"), set) and clues("") == set()
```
```wrong
import re

def clues(text):
    found = set(re.findall(r"[a-z']{2,}", text.lower()))
    if "http" in text:
        found.add("<link>")
    if "$" in text:
        found.add("<money>")
    if text.upper() == text:
        found.add("<capitals>")
    if "!" in text:
        found.add("<!!>")
    return found
```
:::

### Step 2: learn

How strong is a clue? Suppose that `free` is in 30 of 100 spam messages, and in 2 of 100 good ones. Then it occurs 15 times as often in spam. We write that as a logarithm: `log(0.30 / 0.02)` is 2.7. Above zero means spam, below zero means ham, and zero says nothing. The nice thing about logarithms: you can simply add up the strengths of all the clues.

One problem: a word that was never in a good message would give a division by zero. That's why everything gets a small head start: we count one extra message *with* the word, and one *without* it.

::: exercise spam-train "The strength of each clue"
Write `train(messages)`. `messages` is a list of `(clues, is_spam)`, with a set and `True` or `False`. Return a dictionary with the strength of each clue: `log(share in spam / share in ham)`. The share is `(messages with this clue + 1) / (messages of this kind + 2)`.

```starter
from collections import Counter
from math import log

def train(messages):
    return {}

print(train([({"free", "phone"}, True), ({"free"}, True), ({"lunch", "phone"}, False)]))
```
hint: Two `Counter`s, one for spam and one for ham. `counter.update(clues)` adds 1 for each clue in the set.
hint: Go through all the clues that occur anywhere: `spam.keys() | ham.keys()`. A `Counter` gives 0 for what isn't in it.
```solution
from collections import Counter
from math import log

def train(messages):
    counts, totals = {True: Counter(), False: Counter()}, Counter()
    for found, is_spam in messages:
        counts[is_spam].update(found)
        totals[is_spam] += 1

    def share(clue, is_spam):
        return (counts[is_spam][clue] + 1) / (totals[is_spam] + 2)

    return {clue: log(share(clue, True) / share(clue, False)) for clue in counts[True].keys() | counts[False].keys()}

print(train([({"free", "phone"}, True), ({"free"}, True), ({"lunch", "phone"}, False)]))
```

```tests
_m = [({"free", "phone"}, True), ({"free"}, True), ({"lunch", "phone"}, False), ({"lunch"}, False)]
_s = train(_m)
# All the clues are there
assert set(_s) == {"free", "phone", "lunch"}, f"The clues are {set(_s)}."
# Spam is above zero, and ham below
assert _s["free"] > 0 > _s["lunch"] and abs(_s["phone"]) < 1e-9, f"free is a sign of spam, lunch of ham, and phone says nothing. I got {_s}."
# The exact strength
assert abs(_s["free"] - log((3 / 4) / (1 / 4))) < 1e-9, f"free is in 2 of 2 spam messages, and in 0 of 2 good ones: log((3/4) / (1/4)) = 1.099. I got {_s['free']:.3f}."
# Not equally many of both
_s = train([({"a"}, True)] + [({"a"}, False)] * 3 + [({"b"}, False)])
assert abs(_s["a"] - log((2 / 3) / (4 / 6))) < 1e-9 and abs(_s["b"] - log((1 / 3) / (2 / 6))) < 1e-9, "Divide by the number of messages of that kind, and not by all messages."
```
```wrong
from collections import Counter
from math import log

def train(messages):
    spam, ham = Counter(), Counter()
    for found, is_spam in messages:
        (spam if is_spam else ham).update(found)
    return {clue: log((spam[clue] + 1) / (ham[clue] + 1)) for clue in spam.keys() | ham.keys()}
```
:::

### Step 3: how good is it, honestly?

A filter that calls everything ham is right in 80% of the cases, if 80% is ham. So "80% right" says nothing. You want to know two things:

- Of everything that it called spam, how much really was spam? (**precision**) If this is low, good mail disappears.
- Of all the spam, how much did it catch? (**recall**) If this is low, your mailbox is still full of junk.

::: exercise spam-measure "Two kinds of mistakes"
Write `measure(results)`. `results` is a list of `(said, really)`, both `True` for spam. Return a dictionary with `"precision"` and `"recall"` (numbers from 0 to 1), and `"lost"`: how many good messages were thrown away. If nothing was called spam, the precision is 1. If there was no spam at all, the recall is 1.

```starter
def measure(results):
    right = sum(said == really for said, really in results)
    return {"precision": right / len(results), "recall": right / len(results), "lost": 0}

print(measure([(True, True), (True, False), (False, True), (False, False), (True, True)]))
```
hint: Count three things: caught (`said and really`), lost (`said and not really`) and missed (`not said and really`).
```solution
def measure(results):
    caught = sum(said and really for said, really in results)
    lost = sum(said and not really for said, really in results)
    missed = sum(not said and really for said, really in results)
    return {
        "precision": caught / (caught + lost) if caught + lost else 1,
        "recall": caught / (caught + missed) if caught + missed else 1,
        "lost": lost,
    }

print(measure([(True, True), (True, False), (False, True), (False, False), (True, True)]))
```

```tests
_T, _F = True, False
# A bit of everything
_m = measure([(_T, _T)] * 6 + [(_T, _F)] * 2 + [(_F, _T)] * 4 + [(_F, _F)] * 88)
assert abs(_m["precision"] - 0.75) < 1e-9, f"8 were called spam, and 6 of them were: the precision is 0.75, not {_m['precision']}."
assert abs(_m["recall"] - 0.6) < 1e-9, f"There were 10 spam messages, and 6 were caught: the recall is 0.6, not {_m['recall']}."
assert _m["lost"] == 2, "2 good messages were thrown away."
# Perfect
assert measure([(_T, _T), (_F, _F)]) == {"precision": 1, "recall": 1, "lost": 0}
# Everything is ham, it says
assert measure([(_F, _T), (_F, _F)]) == {"precision": 1, "recall": 0, "lost": 0}, "If nothing was called spam, the precision is 1, and the recall 0."
# No spam at all
assert measure([(_F, _F)]) == {"precision": 1, "recall": 1, "lost": 0}
```
```wrong
def measure(results):
    caught = sum(said and really for said, really in results)
    lost = sum(said and not really for said, really in results)
    missed = sum(not said and really for said, really in results)
    return {"precision": caught / (caught + missed), "recall": caught / (caught + lost), "lost": lost}
```
:::

## The whole program

The messages below are made up. The program learns from the first group, and is tested with the second, which it has never seen. Never test with the messages that it learned from ([[9.15|lesson 9.15]]).

```given messages.py "The examples"
"""Made-up messages. 1 is spam, 0 is ham."""

LEARN = """\
1 WIN a FREE holiday now!!! Click http://sun.example
1 You have won $5000. Claim your prize today
1 Cheap pills, no prescription. Order now http://pills.example
1 URGENT: your account is blocked. Click http://bank-login.example
1 Make money from home, $300 per day, guaranteed
1 Free entry in our weekly prize draw! Text WIN to 12345
1 Hot offer: 80% off all watches, today only!!
1 Congratulations! You are selected for a free phone
1 Lose weight fast with this one trick http://slim.example
1 Claim your free gift card now, limited offer!!
1 Earn cash fast. No risk, guaranteed income
1 Your parcel is waiting. Pay $2 here http://parcel.example
1 Last chance!! Your prize expires today
1 Get a cheap loan now, no questions, instant cash
0 Are we still on for lunch tomorrow?
0 Can you send me the report before three?
0 Thanks for the lovely dinner, see you on Sunday
0 The meeting is moved to Tuesday at ten
0 Did you call the plumber about the kitchen?
0 I'm free on Friday, shall we go to the cinema?
0 Mum says happy birthday! Call her tonight
0 The train is late, I'll be home around eight
0 Here are the photos of the garden http://photos.example/garden
0 Could you buy bread and milk on your way home?
0 Your order of tea has been sent, thank you
0 Please pay the rent before the first, it's 600 euros
0 The dentist can see you on Monday at nine
0 I read your report, great work! One question about page two
0 We won the match, three to one! What a day
0 Do you have the number of the garage?
0 The children are at the party until six
0 Shall I bring cake or wine tomorrow?
"""

TEST = """\
1 WIN a FREE phone!!! Click http://prizes.example
1 Claim your $1000 prize now
1 Guaranteed cash, no risk, order today
1 Your account expires today. Login http://secure-bank.example
1 Cheap watches, free shipping, limited offer
1 Hello dear, I have a business proposal for you
0 Are you free for lunch on Tuesday?
0 The report is on page three of the photos folder
0 See you at the station at eight
0 Can you call me about the kitchen tomorrow?
0 I won't be home before nine, sorry
0 Thank you for the cake, it was great!
0 The new watch you gave me is lovely!! Click here for a photo http://photos.example/watch
0 Mum has a question about the train
"""


def load(text):
    """A list of (message, is it spam?)."""
    return [(line[2:], line[0] == "1") for line in text.splitlines()]
```

```python "spam.py"
import re
from collections import Counter
from math import exp, log

from messages import LEARN, TEST, load

LINK = re.compile(r"https?://\S+", re.IGNORECASE)


def clues(text):
    """The words of a message, plus a few other things that stand out."""
    found = set()
    if LINK.search(text):
        found.add("<link>")
        text = LINK.sub(" ", text)
    if re.search(r"[$€£]", text):
        found.add("<money>")
    if re.search(r"\b[A-Z]{3,}\b", text):
        found.add("<capitals>")
    if "!!" in text:
        found.add("<!!>")
    return found | set(re.findall(r"[a-z']{2,}", text.lower()))


class SpamFilter:
    def __init__(self):
        self.counts, self.totals = {True: Counter(), False: Counter()}, Counter()

    def learn(self, text, is_spam):
        self.counts[is_spam].update(clues(text))
        self.totals[is_spam] += 1

    def strength(self, clue):
        """Above 0 is a sign of spam, below 0 of ham."""
        shares = [(self.counts[kind][clue] + 1) / (self.totals[kind] + 2) for kind in (True, False)]
        return log(shares[0] / shares[1])

    def chance(self, text):
        """How likely is it that this is spam? From 0 to 1."""
        score = log(self.totals[True] / self.totals[False])
        for clue in clues(text):
            if self.counts[True][clue] or self.counts[False][clue]:
                score += self.strength(clue)
        return 1 / (1 + exp(-score))

    def reasons(self, text, most=3):
        """The clues that count most in this message."""
        return sorted(clues(text), key=lambda clue: (-abs(self.strength(clue)), clue))[:most]


def measure(results):
    caught = sum(said and really for said, really in results)
    lost = sum(said and not really for said, really in results)
    missed = sum(not said and really for said, really in results)
    return {
        "precision": caught / (caught + lost) if caught + lost else 1,
        "recall": caught / (caught + missed) if caught + missed else 1,
        "lost": lost,
    }


spam_filter = SpamFilter()
for text, is_spam in load(LEARN):
    spam_filter.learn(text, is_spam)

strongest = sorted(spam_filter.counts[True] | spam_filter.counts[False], key=lambda clue: (spam_filter.strength(clue), clue))
print("signs of spam:", *strongest[:-6:-1])
print("signs of ham: ", *strongest[:5])
print()

for text, is_spam in load(TEST):
    chance = spam_filter.chance(text)
    mark = "  " if (chance > 0.5) == is_spam else "!!"
    print(f"{mark} {'spam' if chance > 0.5 else 'ham ':4} {chance:4.0%}  {text[:46]:46} {', '.join(spam_filter.reasons(text))}")
print()

for limit in (0.5, 0.9, 0.99):
    results = [(spam_filter.chance(text) > limit, is_spam) for text, is_spam in load(TEST)]
    numbers = measure(results)
    print(f"spam from {limit:3.0%}: precision {numbers['precision']:.0%}, recall {numbers['recall']:.0%}, good messages lost: {numbers['lost']}")
```
```output
signs of spam: now <!!> today prize no
signs of ham:  the on at of we

   spam 100%  WIN a FREE phone!!! Click http://prizes.exampl <!!>, <capitals>, <link>
   spam 100%  Claim your $1000 prize now                     now, <money>, prize
   spam 100%  Guaranteed cash, no risk, order today          no, today, cash
   spam  99%  Your account expires today. Login http://secur today, <link>, account
   spam 100%  Cheap watches, free shipping, limited offer    cheap, offer, free
!! ham   28%  Hello dear, I have a business proposal for you you, business, dear
   ham    5%  Are you free for lunch on Tuesday?             on, free, you
   ham    0%  The report is on page three of the photos fold the, on, of
   ham    0%  See you at the station at eight                the, at, see
   ham    0%  Can you call me about the kitchen tomorrow?    the, about, call
   ham   10%  I won't be home before nine, sorry             before, be, nine
   ham    1%  Thank you for the cake, it was great!          the, you, cake
!! spam  61%  The new watch you gave me is lovely!! Click he the, <!!>, <link>
   ham    0%  Mum has a question about the train             the, about, has

spam from 50%: precision 83%, recall 83%, good messages lost: 1
spam from 90%: precision 100%, recall 83%, good messages lost: 0
spam from 99%: precision 100%, recall 83%, good messages lost: 0
```

The lines with `!!` are mistakes. Look at them: they tell you more than any percentage.

The method is *naive* because it treats all the clues as if they had nothing to do with each other. That isn't true, of course: *prize* and *claim* often come together. So the percentages are far too sure of themselves. But for choosing between two boxes, it works surprisingly well.

And which limit do you take? That's not a question for the computer. If losing a good message is worse than seeing some spam, take a high one.

## Go further

- Let the user correct the filter: "this isn't spam". `learn` can go on for ever, so it gets better each day.
- Get real messages. Search for "SMS Spam Collection", a free set with 5,574 of them.
- Compare it with scikit-learn: `CountVectorizer` and `BernoulliNB` in a pipeline ([[9.16|lesson 9.16]]). Is it any better?
- Use the same program for something else: is a film review positive or negative? Which language is this?
