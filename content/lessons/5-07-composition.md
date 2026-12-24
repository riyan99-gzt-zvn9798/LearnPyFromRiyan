---
id: 5.7
title: Composition
summary: Build a large object out of smaller ones, each with its own job.
before: classes (lessons 5.1 and 5.2) and inheritance (lesson 5.6)
related: 5.6, 5.8, 5.13, 7.13
source: GE013 | Beyond the Basic Stuff with Python | Al Sweigart | chapter 16, Object-Oriented Programming and Inheritance (composition) | https://inventwithpython.com/beyond/chapter16.html
source: GE017 | Building Skills in Object-Oriented Design, V4 | Steven F. Lott | Roulette: Solution Overview | https://slott56.github.io/building-skills-oo-design-book/build/html/roulette/solution.html
---

## What it is and when to use it

A car isn't a kind of engine. It *has* an engine. An order has lines, a game has players, a player has a hand of cards. Putting objects inside other objects is called **composition**. It's the most common way to build something large, and much more common than inheritance.

The advantage is that every part keeps to its own job. The order doesn't know how tax is calculated. It asks its lines. If you want to change a part, or replace it by another one, the rest doesn't notice.

How do you choose?

- "is a" → perhaps inheritance ([[5.6|lesson 5.6]])
- "has a" or "uses a" → composition
- in doubt → composition. It's easier to change later

## The syntax

There's nothing new to learn. An attribute can hold any object, also one of your own.

```syntax
class Engine:
    def start(self):
        return "vroom"

class Car:
    def __init__(self, engine):
        self.engine = engine

    def start(self):
        return self.engine.start()

car = Car(Engine())
---
self.engine = engine :: The car has an engine. It's an ordinary attribute.
return self.engine.start() :: The car passes the work on to the engine. That's called **delegation**.
Car(Engine()) :: The engine is made outside the car, and handed over. So you can hand over another one.
```

## See it happen

```visual "One object in another"
class Tank:
    def __init__(self):
        self.litres = 40

class Car:
    def __init__(self, tank):
        self.tank = tank
    def drive(self):
        self.tank.litres -= 5

t = Tank()
car = Car(t)
car.drive()
---
- The plan of a tank.
- The plan of a car. It doesn't say anything about litres.
- First we make a tank. `__init__` runs for it.
- It has 40 litres in it.
- And it gets the name `t`.
- Now a car is made, and the tank goes in as an argument.
- The car stores it. It's the same tank, not a copy.
- The car is ready. It has a tank.
- `car.drive()`: inside the method, `self` is the car.
- The car reaches its tank, and takes 5 litres out.
- There's one tank, so `t` sees it too.
```

## Examples

### An order with lines

```python "Each class knows its own part"
class Line:
    def __init__(self, product, price, amount):
        self.product, self.price, self.amount = product, price, amount

    def total(self):
        return self.price * self.amount

class Order:
    def __init__(self, customer):
        self.customer = customer
        self.lines = []

    def add(self, product, price, amount=1):
        self.lines.append(Line(product, price, amount))

    def total(self):
        return sum(line.total() for line in self.lines)

order = Order("Ana")
order.add("tea", 2.5, 4)
order.add("cake", 18)
print(order.customer, order.total())
```
```output
Ana 28.0
```

If a line gets a discount one day, you change `Line.total`. The order stays the same.

### Replace a part

```python "The same shop, another way to deliver"
class Post:
    def cost(self, weight):
        return 4 + weight * 0.5

class Bike:
    def cost(self, weight):
        return 6 if weight < 10 else 9

class Shop:
    def __init__(self, delivery):
        self.delivery = delivery

    def price(self, goods, weight):
        return goods + self.delivery.cost(weight)

for delivery in [Post(), Bike()]:
    shop = Shop(delivery)
    print(type(delivery).__name__, shop.price(20, 12))
```
```output
Post 30.0
Bike 29
```

With inheritance, you'd need a `PostShop` and a `BikeShop`. If there are three ways to pay as well, that makes six classes. With parts, you just combine them.

### A stack that's really a stack

```python "The list stays inside"
class Stack:
    def __init__(self):
        self._items = []

    def push(self, item):
        self._items.append(item)

    def pop(self):
        if not self._items:
            raise IndexError("the stack is empty")
        return self._items.pop()

    @property
    def size(self):
        return len(self._items)

plates = Stack()
plates.push("blue")
plates.push("red")
print(plates.pop(), plates.size)
```
```output
red 1
```

In the previous lesson, a stack that inherited from `list` could do far too much. This one can do exactly three things. The list is a private matter.

### A realistic one: a card game

```python "Cards, a deck and players"
import random

class Card:
    RANKS = "23456789TJQKA"

    def __init__(self, rank, suit):
        self.rank, self.suit = rank, suit

    def value(self):
        return self.RANKS.index(self.rank)

    def __repr__(self):
        return self.rank + self.suit

class Deck:
    def __init__(self, random_source):
        self.cards = [Card(rank, suit) for suit in "♣♦♥♠" for rank in Card.RANKS]
        random_source.shuffle(self.cards)

    def deal(self, count):
        hand = self.cards[:count]
        self.cards = self.cards[count:]
        return hand

class Player:
    def __init__(self, name):
        self.name = name
        self.hand = []

    def best(self):
        return max(self.hand, key=Card.value)

class Game:
    def __init__(self, names, random_source):
        self.deck = Deck(random_source)
        self.players = [Player(name) for name in names]

    def play(self):
        for player in self.players:
            player.hand = self.deck.deal(3)
            print(player.name, player.hand, "best:", player.best())
        return max(self.players, key=lambda player: player.best().value())

game = Game(["Ana", "Bo"], random.Random(7))
print("Winner:", game.play().name)
print(len(game.deck.cards), "cards left")
```
```output
Ana [6♦, 2♠, 7♥] best: 7♥
Bo [Q♣, 3♠, K♣] best: K♣
Winner: Bo
46 cards left
```

Four small classes, and each can be understood by itself. A card knows its value, a deck can deal, a player has a hand, and the game ties them together. `random.Random(7)` is handed over from outside, so the game is the same each time. That's handy for testing.

> **Try this:** let the game play three rounds, and count the points in `Player`.

## Common mistakes

### Reaching through everything

```python wrong "Who knows all of this?"
class Wallet:
    def __init__(self):
        self.money = 10

class Customer:
    def __init__(self):
        self.wallet = Wallet()

ana = Customer()
ana.wallet.money -= 25
print(ana.wallet.money)
```
```output
-15
```

The shop reaches into Ana's wallet, and takes more than there is. Ask the customer to pay, and let the wallet guard its own money:

```python fixed "Ask, don't reach"
class Wallet:
    def __init__(self):
        self.money = 10

    def take(self, amount):
        if amount > self.money:
            raise ValueError("not enough money")
        self.money -= amount

class Customer:
    def __init__(self):
        self.wallet = Wallet()

    def pay(self, amount):
        self.wallet.take(amount)

ana = Customer()
try:
    ana.pay(25)
except ValueError as problem:
    print(problem)
```
```output
not enough money
```

### Sharing a part by accident

```python wrong "One tank for two cars"
class Car:
    def __init__(self, tank):
        self.tank = tank

tank = {"litres": 40}
a, b = Car(tank), Car(tank)
a.tank["litres"] -= 30
print(b.tank["litres"])
```
```output
10
```

Both cars got the same object. Sometimes you want that: two players who share one deck. If not, make a new one for each: `Car({"litres": 40})`.

### Too many small classes

A class `Name` with one string in it, or a class `Price` with one number, is usually too much. Start with a plain value. Make a class of it when it gets rules or methods of its own.

## Exercises

::: exercise library "A shelf of books"
Make a class `Shelf`. `add(book)` puts a book on it, `pages()` gives the number of pages of all the books together, and `find(title)` returns the book with that title, or `None`.

```starter
class Book:
    def __init__(self, title, pages):
        self.title = title
        self.pages = pages

class Shelf:
    pass
```
hint: Keep a list `self.books`, made in `__init__`.
hint: In `find`, loop over the books, and return the one that fits. After the loop, `return None`.
```solution
class Book:
    def __init__(self, title, pages):
        self.title = title
        self.pages = pages

class Shelf:
    def __init__(self):
        self.books = []

    def add(self, book):
        self.books.append(book)

    def pages(self):
        return sum(book.pages for book in self.books)

    def find(self, title):
        for book in self.books:
            if book.title == title:
                return book
        return None

shelf = Shelf()
shelf.add(Book("Dune", 600))
print(shelf.pages(), shelf.find("Dune").pages)
```

```tests
# Two books
_s, _dune, _emma = Shelf(), Book("Dune", 600), Book("Emma", 450)
_s.add(_dune)
_s.add(_emma)
assert _s.pages() == 1050, f"I got {_s.pages()} pages."
# Finding one
assert _s.find("Emma") is _emma, "find('Emma') should return that book."
assert _s.find("Ulysses") is None, "A book that isn't there gives None."
# A second shelf is empty
assert Shelf().pages() == 0
```
```wrong
class Book:
    def __init__(self, title, pages):
        self.title = title
        self.pages = pages

class Shelf:
    def __init__(self):
        self.books = []

    def add(self, book):
        self.books.append(book)

    def pages(self):
        return len(self.books)

    def find(self, title):
        return title if title in [book.title for book in self.books] else None
```
:::

::: exercise robot-parts "Swap the voice"
A `Robot` gets a voice when it's made. `say(text)` passes the text on to `voice.speak(text)` and returns the answer. Write `Robot`, and a second voice `Quiet`, which gives the text in small letters. `robot.voice` can be replaced later.

```starter
class Loud:
    def speak(self, text):
        return text.upper() + "!"

print(Loud().speak("hello"))
```
hint: `Robot.__init__(self, voice)` stores the voice. `say` returns `self.voice.speak(text)`.
```solution
class Loud:
    def speak(self, text):
        return text.upper() + "!"

class Quiet:
    def speak(self, text):
        return text.lower()

class Robot:
    def __init__(self, voice):
        self.voice = voice

    def say(self, text):
        return self.voice.speak(text)

robot = Robot(Loud())
print(robot.say("Hello"))
robot.voice = Quiet()
print(robot.say("Hello"))
```

```tests
# A loud robot
_r = Robot(Loud())
assert _r.say("Hello") == "HELLO!", f"I got {_r.say('Hello')!r}."
# With another voice
_r.voice = Quiet()
assert _r.say("Hello") == "hello", f"With a Quiet voice I got {_r.say('Hello')!r}."
# Any voice will do
class _Echo:
    def speak(self, text):
        return text + text
assert Robot(_Echo()).say("a") == "aa", "A robot should work with any object that has a speak method."
```
```wrong
class Loud:
    def speak(self, text):
        return text.upper() + "!"

class Quiet:
    def speak(self, text):
        return text.lower()

class Robot:
    def __init__(self, voice):
        self.voice = voice

    def say(self, text):
        return text.upper() + "!" if isinstance(self.voice, Loud) else text.lower()
```
:::

::: exercise team-average "A team of players"
Make `Team(name)` with `add(player)`, `average()` and `captain()`. The average is of the `score` of the players, and 0 for an empty team. The captain is the player with the highest score.

```starter
class Player:
    def __init__(self, name, score):
        self.name = name
        self.score = score

class Team:
    def __init__(self, name):
        self.name = name
```
hint: Don't forget the empty team: check `if not self.players:`.
hint: `max(self.players, key=lambda player: player.score)`
```solution
class Player:
    def __init__(self, name, score):
        self.name = name
        self.score = score

class Team:
    def __init__(self, name):
        self.name = name
        self.players = []

    def add(self, player):
        self.players.append(player)

    def average(self):
        if not self.players:
            return 0
        return sum(player.score for player in self.players) / len(self.players)

    def captain(self):
        return max(self.players, key=lambda player: player.score)

team = Team("Reds")
team.add(Player("Ana", 8))
team.add(Player("Bo", 5))
print(team.average(), team.captain().name)
```

```tests
# Two players
_t = Team("Reds")
_t.add(Player("Ana", 5))
_t.add(Player("Bo", 8))
assert _t.average() == 6.5, f"The average is {_t.average()}."
assert _t.captain().name == "Bo", f"The captain is {_t.captain().name}."
# An empty team
assert Team("New").average() == 0, "An empty team has an average of 0."
```
```wrong
class Player:
    def __init__(self, name, score):
        self.name = name
        self.score = score

class Team:
    def __init__(self, name):
        self.name = name
        self.players = []

    def add(self, player):
        self.players.append(player)

    def average(self):
        return sum(player.score for player in self.players) / len(self.players)

    def captain(self):
        return max(self.players, key=lambda player: player.score)
```
:::

## Quiz

```quiz
? A house has rooms. What fits best?
- `class Room(House)` :: A room isn't a kind of house.
- `class House(Room)` :: And a house isn't a kind of room.
+ A `House` with a list of `Room` objects :: "Has" means composition.

? What does this print?
| class Lamp:
|     def __init__(self):
|         self.on = False
|
| class Room:
|     def __init__(self, lamp):
|         self.lamp = lamp
|
| lamp = Lamp()
| a, b = Room(lamp), Room(lamp)
| a.lamp.on = True
| print(b.lamp.on)
- `False` :: Both rooms have the same lamp.
+ `True` :: There's one lamp object, and two rooms point to it.
- `None` :: The lamp has a value.

? Why hand over the engine from outside, as in `Car(engine)`?
- It's shorter :: It's a little longer.
+ You can give it another engine, for instance in a test :: The car only needs something with a `start` method.
- Python can't make objects inside `__init__` :: It can.
```
