---
id: 9.16
title: Working with language
summary: Turn text into numbers, find the words that matter, and sort messages by subject.
before: regular expressions (lesson 7.1), Counter (lesson 7.3) and predicting categories (lesson 9.14)
related: 7.1, 7.3, 9.14, 9.15, how-to/find-similar-words
source: GE074 | Natural Language Processing with Python | Steven Bird, Ewan Klein and Edward Loper | chapters 3 and 6, Processing Raw Text, and Learning to Classify Text | https://www.nltk.org/book/ch06.html
source: GE009 | An Introduction to Statistical Learning with Applications in Python | Gareth James, Daniela Witten, Trevor Hastie, Robert Tibshirani and Jonathan Taylor | chapter 4, Classification (naive Bayes) | https://www.statlearning.com
---

## What it is and when to use it

Reviews, mails, questions from customers, news. Most of what people write down is text. A computer sees a row of letters. To do something with it, you go through a few steps:

1. **Tokens**: cut the text into words.
2. **Normalise**: capitals, endings, words such as "the" and "of" that say little.
3. **Count**: turn each text into a row of numbers.
4. **Use the numbers**: search, compare, or train a model.

That's enough for a surprising number of jobs: finding similar questions, sorting mail, seeing what people complain about. It's quick, it runs on any computer, and you can see why it says what it says.

Large language models do much more: they understand context, and write. They work with the same first step, tokens, but have learned from an enormous amount of text. For small, clear tasks, the methods in this lesson are often just as good, and far cheaper.

## The syntax

```syntax
from sklearn.feature_extraction.text import TfidfVectorizer

vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
table = vectorizer.fit_transform(texts)
vectorizer.get_feature_names_out()
---
TfidfVectorizer( :: Does steps 1 to 3 for you: cuts, counts, and weighs.
stop_words="english" :: Leaves out words such as "the", "is" and "of".
ngram_range=(1, 2) :: Also count pairs of words, such as "not good".
vectorizer.fit_transform(texts) :: One row for each text, and one column for each word.
```

### What is TF-IDF?

A word matters for a text if it's **often in this text** (term frequency), and **not in most others** (inverse document frequency). In a cookery blog, "pan" is everywhere, and tells you nothing about one recipe. "Saffron" does. TF-IDF multiplies the two.

## Examples

### Cut and count

```python "From text to tokens"
import re
from collections import Counter

text = "The tea was cold. The cakes weren't: they were warm, and I love warm cake!"

tokens = re.findall(r"[a-z]+(?:'[a-z]+)?", text.lower())
print(tokens)

STOP = {"the", "was", "they", "were", "and", "i", "a", "weren't"}
print(Counter(token for token in tokens if token not in STOP).most_common(3))
```
```output
['the', 'tea', 'was', 'cold', 'the', 'cakes', "weren't", 'they', 'were', 'warm', 'and', 'i', 'love', 'warm', 'cake']
[('warm', 2), ('tea', 1), ('cold', 1)]
```

"cakes" and "cake" are counted separately. And something is lost: "weren't" turned the meaning around, and it was thrown away as an unimportant word. Every choice you make here has a price.

### The stem of a word

```python "NLTK's stemmer"
from nltk.stem import PorterStemmer

stem = PorterStemmer().stem
for word in ["cakes", "cake", "loving", "loved", "ponies", "better", "organization", "organs"]:
    print(f"{word:13} {stem(word)}")
```
```output
cakes         cake
cake          cake
loving        love
loved         love
ponies        poni
better        better
organization  organ
organs        organ
```

NLTK is a large package for language: `python -m pip install nltk`. A **stemmer** cuts off endings, with simple rules. "loving" and "loved" become the same, and that's what you want. But "organization" and "organs" do too, and "better" has nothing to do with "good". For exact work, there are lemmatizers, which use a dictionary.

### Which words are typical?

```python "TF-IDF"
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

recipes = {
    "soup": "heat oil in a pan, fry the onions, add water, cook the soup, add more onions",
    "cake": "mix butter and sugar, add eggs and flour, bake the cake, let the cake cool",
    "paella": "heat oil in a pan, fry the rice, add saffron and water, cook the rice",
}
vectorizer = TfidfVectorizer(stop_words="english")
table = vectorizer.fit_transform(recipes.values()).toarray()
words = vectorizer.get_feature_names_out()

print(table.shape)
for name, row in zip(recipes, table):
    print(f"{name}: {pd.Series(row, words).nlargest(2).index.tolist()}, and add has {row[words == 'add'][0]:.2f}")
```
```output
(3, 20)
soup: ['onions', 'add'], and add has 0.38
cake: ['cake', 'bake'], and add has 0.17
paella: ['rice', 'saffron'], and add has 0.20
```

"add" is the most common word of all, but it's in every recipe, so it isn't typical of any. The model knows nothing about cooking. It only counted.

### Search: what looks like this?

```python "The question that looks most like it"
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

questions = [
    "How do I reset my password?",
    "Where can I see my invoices?",
    "My parcel hasn't arrived yet",
    "How can I change my address?",
    "Can I return a product?",
]
vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 4)).fit(questions)
known = vectorizer.transform(questions)

for typed in ["forgot pasword", "the package still did not arrive", "send something back"]:
    scores = cosine_similarity(vectorizer.transform([typed]), known)[0]
    best = scores.argmax()
    print(f"{typed!r}: {questions[best] if scores[best] > 0.2 else 'no idea'} ({scores[best]:.2f})")
```
```output
'forgot pasword': How do I reset my password? (0.49)
'the package still did not arrive': My parcel hasn't arrived yet (0.47)
'send something back': no idea (0.17)
```

Here the pieces aren't words, but groups of 3 or 4 letters. So "pasword" with a mistake still looks like "password". The **cosine similarity** says how much two rows of numbers point in the same direction: 0 is nothing in common, and 1 is the same.

The last one shows the limits. For us, "send something back" is about returning a product. For the computer, it has only a few letters in common with each of the questions, by accident.

### A realistic one: sort the messages

```python "Which department is it for?"
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import cross_val_score
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline

messages = [
    ("my parcel is late, where is it", "delivery"), ("the package arrived broken", "delivery"),
    ("delivery came to the wrong address", "delivery"), ("when will my parcel arrive", "delivery"),
    ("the driver left the package outside", "delivery"), ("no parcel today, very late", "delivery"),
    ("i was charged twice on my card", "payment"), ("the invoice shows a wrong amount", "payment"),
    ("can i pay with another card", "payment"), ("i want my money back on my card", "payment"),
    ("payment failed but i was charged", "payment"), ("please send the invoice again", "payment"),
    ("i can't log in to my account", "account"), ("reset my password please", "account"),
    ("how do i change my email", "account"), ("my account is locked", "account"),
    ("delete my account and data", "account"), ("the password link does not work", "account"),
]
texts, labels = zip(*messages)

model = make_pipeline(TfidfVectorizer(ngram_range=(1, 2)), MultinomialNB(alpha=0.3))
print("cross-validation:", cross_val_score(model, texts, labels, cv=3).mean().round(2), "- by chance: 0.33")

model.fit(texts, labels)
for text in ["where is my package", "the card was charged but no invoice", "log in with a new password", "great shop, thanks!"]:
    sure = model.predict_proba([text])[0]
    answer = model.classes_[sure.argmax()] if sure.max() > 0.5 else "a person should look"
    print(f"{text!r}: {answer} ({sure.max():.0%})")
```
```output
cross-validation: 0.94 - by chance: 0.33
'where is my package': delivery (64%)
'the card was charged but no invoice': payment (80%)
'log in with a new password': account (65%)
'great shop, thanks!': a person should look (33%)
```

**Naive Bayes** asks for each word: how often does it occur with each subject? Then it multiplies the chances. It's called naive because it acts as if the words have nothing to do with each other. It works remarkably well for text, also with few examples.

Look at the last message. It belongs nowhere, and the model isn't sure. So it goes to a person. Building in that "I don't know" is often more useful than one percent more accuracy.

> **Try this:** add a fourth department, "praise", with five examples. How does the cross-validation change?

## Common mistakes

### Throwing away the word "not"

```python wrong "The opposite, with the same words"
from sklearn.feature_extraction.text import CountVectorizer

vectorizer = CountVectorizer(stop_words="english").fit(["the food was not good", "the food was good"])
print(vectorizer.get_feature_names_out())
```
```output
['food' 'good']
```

"not" is in the list of unimportant words. For opinions, it's the most important one. Leave out `stop_words`, and use pairs of words: `ngram_range=(1, 2)`. Then "not good" is a feature of its own.

### Training the vectorizer on everything

If you call `fit_transform` on all the texts, and only then split, the words of the test part are known already. Put the vectorizer in a pipeline, as above.

### Thinking that it understands

The model counts words. "I would have loved it if it had worked" has "loved" in it. Irony, context and spelling mistakes go wrong. Try it on real sentences from real people, and read the mistakes one by one. You learn more from that than from the score.

### Text about people

Messages contain names, addresses and medical details. Remove what you don't need, and think before you send them to a service on the internet.

## Exercises

::: exercise tokenize "Cut it up"
Write `tokens(text)`. It returns a list of the words in small letters. A word is a row of letters, and may have an apostrophe in the middle (`don't`). Numbers and other signs don't count.

```starter
import re

def tokens(text):
    return text.split()

print(tokens("Don't panic! It's 5 o'clock, 'tea' time."))
```
hint: `re.findall` with `[a-z]+` finds rows of letters.
hint: For the apostrophe: `[a-z]+(?:'[a-z]+)*`.
```solution
import re

def tokens(text):
    return re.findall(r"[a-z]+(?:'[a-z]+)*", text.lower())

print(tokens("Don't panic! It's 5 o'clock, 'tea' time."))
```

```tests
# Apostrophes in the middle, not around a word
_got = tokens("Don't panic! It's 5 o'clock, 'tea' time.")
assert _got == ["don't", "panic", "it's", "o'clock", "tea", "time"], f"I got {_got}."
# Nothing
assert tokens("123 ... !") == [] and tokens("") == []
```
```wrong
import re

def tokens(text):
    return re.findall(r"[a-z']+", text.lower())
```
:::

::: exercise own-idf "Which word is special?"
Write `special(texts)`. `texts` is a list of lists of words. For each text, return the word with the highest `count / number of texts it's in`. With equal scores, take the word that comes first in the alphabet.

```starter
def special(texts):
    return [text[0] for text in texts]

print(special([["add", "add", "oil", "soup"], ["add", "add", "flour"], ["add", "oil", "rice", "rice"]]))
```
hint: First count in how many texts each word occurs. Use `set(text)`, so that a word counts once per text.
hint: `min(set(text), key=lambda word: (-score(word), word))` takes the highest score, and then the alphabet.
```solution
from collections import Counter

def special(texts):
    present = Counter(word for text in texts for word in set(text))
    result = []
    for text in texts:
        counts = Counter(text)
        result.append(min(counts, key=lambda word: (-counts[word] / present[word], word)))
    return result

print(special([["add", "add", "oil", "soup"], ["add", "add", "flour"], ["add", "oil", "rice", "rice"]]))
```

```tests
_t = [["add", "add", "oil", "soup"], ["add", "add", "flour"], ["add", "oil", "rice", "rice"]]
# "add" is in all of them, so it's never special
assert special(_t) == ["soup", "flour", "rice"], f"I got {special(_t)}."
# How often it occurs counts too
assert special([["b", "a", "a", "a"], ["a", "c"]]) == ["a", "c"], f"In the first text, a scores 3/2 and b 1/1. I got {special([['b', 'a', 'a', 'a'], ['a', 'c']])}."
# Equal scores: the alphabet
assert special([["z", "k"], ["y"]]) == ["k", "y"]
```
```wrong
from collections import Counter

def special(texts):
    everything = Counter(word for text in texts for word in text)
    return [min(set(text), key=lambda word: (everything[word], word)) for text in texts]
```
:::

::: exercise spam-words "Learn from examples"
Write `train(messages)` and `is_spam(model, text)`. `messages` is a list of `(text, spam)` pairs, with `spam` true or false. Use a pipeline with `CountVectorizer` and `MultinomialNB`. `is_spam` returns `True` or `False`.

```starter
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline

MESSAGES = [
    ("win money now", True), ("free money win prize", True), ("claim your free prize", True),
    ("lunch at noon", False), ("see you at the meeting", False), ("notes from the meeting", False),
]

def train(messages):
    return None

def is_spam(model, text):
    return False

print(is_spam(train(MESSAGES), "free prize"))
```
hint: `texts, labels = zip(*messages)` takes the pairs apart.
hint: `model.predict([text])[0]`: the model wants a list of texts, and gives a list of answers.
```solution
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline

MESSAGES = [
    ("win money now", True), ("free money win prize", True), ("claim your free prize", True),
    ("lunch at noon", False), ("see you at the meeting", False), ("notes from the meeting", False),
]

def train(messages):
    texts, labels = zip(*messages)
    return make_pipeline(CountVectorizer(), MultinomialNB()).fit(texts, labels)

def is_spam(model, text):
    return bool(model.predict([text])[0])

print(is_spam(train(MESSAGES), "free prize"))
```

```tests
_m = train(MESSAGES)
# Spam and not spam
assert is_spam(_m, "free prize") is True, "'free prize' should be spam."
assert is_spam(_m, "the meeting is at noon") is False, "'the meeting is at noon' isn't spam."
# It really learns from the examples
_n = train([("hello friend", True), ("friend hello friend", True), ("win money", False), ("money money", False)])
assert is_spam(_n, "money") is False and is_spam(_n, "friend") is True, "With other examples, the answers should be different."
```
```wrong
MESSAGES = [
    ("win money now", True), ("free money win prize", True), ("claim your free prize", True),
    ("lunch at noon", False), ("see you at the meeting", False), ("notes from the meeting", False),
]

def train(messages):
    return {"win", "money", "free", "prize", "claim"}

def is_spam(model, text):
    return any(word in model for word in text.split())
```
:::

## Quiz

```quiz
? What's a token?
- A secret key :: That too, but not here.
+ A piece of text to count, usually a word :: Everything begins with cutting the text up.
- A whole sentence :: That's usually too large.

? In which case does a word get a high TF-IDF?
- If it's in every text :: Then it doesn't tell the texts apart.
+ If it's often in this text, and rarely in others :: So it's typical of this one.
- If it's a long word :: The length doesn't matter.

? Your model for reviews thinks that "not good at all" is positive. What do you try first?
+ Keep the word "not", and count pairs of words :: `ngram_range=(1, 2)`, and no stop words.
- A stemmer :: That only cuts off endings.
- More stop words :: Then you lose even more.
```
