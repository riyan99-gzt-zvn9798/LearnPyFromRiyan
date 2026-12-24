---
id: 12.8
title: Text adventure
summary: Build a small world out of objects, and let people walk through it by typing.
before: classes (module 5), especially lessons 5.1, 5.2 and 5.7
related: 3.10, 5.2, 5.7, 5.10, 8.11, 12.4
source: GE057 | Invent Your Own Computer Games with Python | Al Sweigart | Chapter 5: Dragon Realm | https://inventwithpython.com/invent4thed/chapter5.html
source: GE125 | Software Design by Example | Greg Wilson | Objects and Classes | https://third-bit.com/sdxpy/oop/index.html
---

## What you'll make

```still "This is how it goes"
The beach
Grey sand, and a lighthouse on the rocks. Far away, there's a ship.
You can go east, north. You see: matches.
> take the matches
You take the matches.
> n
The door
A heavy wooden door in a stone wall. It's locked.
...
```

Before there were computers that could draw, people played like this. The game describes a place, and you type what you do.

The world is a set of **objects** that know each other. A place knows which places are next to it, and what's lying around. The game knows where you are and what you're carrying. The words that people type become calls to methods. It's a perfect example of a program that's easy with classes, and a mess without them.

## Step by step

### Step 1: places

::: exercise adventure-place "Places that are connected"
Write the class `Place`. `Place(name, text)` has the attributes `name`, `text`, `exits` (a dictionary, empty at first) and `things` (a set, empty at first). `connect(direction, other)` makes an exit to the other place, and at the same time the way back. The opposites are north and south, east and west, up and down. `describe()` returns three lines: the name, the text, and `You can go north, up. You see: key, lamp.` Both lists are sorted. Without things, that second part is left out.

```starter
class Place:
    def __init__(self, name, text):
        self.name = name
        self.text = text

beach, door = Place("The beach", "Grey sand."), Place("The door", "It's locked.")
```
hint: A dictionary with the opposites, outside the class: `{"north": "south", "south": "north", ...}`.
hint: `other.exits[OPPOSITE[direction]] = self` is the way back.
```solution
OPPOSITE = {"north": "south", "south": "north", "east": "west", "west": "east", "up": "down", "down": "up"}

class Place:
    def __init__(self, name, text):
        self.name = name
        self.text = text
        self.exits = {}
        self.things = set()

    def connect(self, direction, other):
        self.exits[direction] = other
        other.exits[OPPOSITE[direction]] = self

    def describe(self):
        line = f"You can go {', '.join(sorted(self.exits))}."
        if self.things:
            line += f" You see: {', '.join(sorted(self.things))}."
        return f"{self.name}\n{self.text}\n{line}"

beach, door = Place("The beach", "Grey sand."), Place("The door", "It's locked.")
beach.connect("north", door)
print(beach.describe())
```

```tests
_a, _b, _c = Place("A", "Text a."), Place("B", "Text b."), Place("C", "Text c.")
# There and back
_a.connect("north", _b); _a.connect("up", _c)
assert _a.exits == {"north": _b, "up": _c}, f"After connecting, the exits of A are {_a.exits}."
assert _b.exits == {"south": _a} and _c.exits == {"down": _a}, "From B you should be able to go back south, and from C down."
# Two places don't share anything
assert Place("D", "").exits == {} and Place("D", "").things == set(), "A new place has no exits and no things."
_a.things.add("lamp")
assert _b.things == set(), "The things of A are in B, too."
# What it says
_a.things.add("key")
assert _a.describe() == "A\nText a.\nYou can go north, up. You see: key, lamp.", f"I got {_a.describe()!r}."
assert _b.describe() == "B\nText b.\nYou can go south.", f"Without things I got {_b.describe()!r}."
```
```wrong
OPPOSITE = {"north": "south", "south": "north", "east": "west", "west": "east", "up": "down", "down": "up"}

class Place:
    exits = {}
    things = set()

    def __init__(self, name, text):
        self.name = name
        self.text = text

    def connect(self, direction, other):
        self.exits[direction] = other
        other.exits[OPPOSITE[direction]] = self

    def describe(self):
        return f"{self.name}\n{self.text}\nYou can go {', '.join(sorted(self.exits))}. You see: {', '.join(sorted(self.things))}."
```
:::

### Step 2: understand what people type

::: exercise adventure-words "A verb and a thing"
Write `understand(line)`. It returns `(verb, thing)`. Capitals don't matter, and the words `the`, `a`, `an`, `to` and `my` are left out. A few verbs have more than one name: `get`, `grab` and `pick` mean `take`, `look at` and `examine` mean `look`, and `n`, `s`, `e`, `w`, `u`, `d` are short for the directions. A direction alone means `go`: `north` gives `("go", "north")`. An empty line gives `("", "")`. With `pick up the lamp`, the word `up` doesn't count.

```starter
def understand(line):
    verb, _, thing = line.partition(" ")
    return verb, thing

print(understand("Pick up the lamp"))
```
hint: First make a list of the words, without the ones that don't count.
hint: `SAME = {"get": "take", "n": "north", ...}`, and `SAME.get(word, word)`.
hint: `if words[0] == "pick" and words[1:2] == ["up"]`: remove the second word. The same goes for `look at`.
```solution
SAME = {"get": "take", "grab": "take", "pick": "take", "examine": "look",
        "n": "north", "s": "south", "e": "east", "w": "west", "u": "up", "d": "down"}
DIRECTIONS = {"north", "south", "east", "west", "up", "down"}
SKIP = {"the", "a", "an", "to", "my"}

def understand(line):
    words = [word for word in line.lower().split() if word not in SKIP]
    if words[:2] in (["pick", "up"], ["look", "at"]):
        del words[1]
    if not words:
        return "", ""
    verb, rest = SAME.get(words[0], words[0]), words[1:]
    if verb in DIRECTIONS and not rest:
        return "go", verb
    if verb == "go" and rest:
        rest = [SAME.get(rest[0], rest[0])]
    return verb, " ".join(rest)

print(understand("Pick up the lamp"))
```

```tests
def _same(line, wanted):
    assert understand(line) == wanted, f"For {line!r} I got {understand(line)}, and it should be {wanted}."
# Plain
_same("take lamp", ("take", "lamp")); _same("look", ("look", ""))
# Words that don't count, and capitals
_same("Take the OLD lamp", ("take", "old lamp")); _same("go to the north", ("go", "north"))
# Other names
_same("grab a key", ("take", "key")); _same("Pick up the lamp", ("take", "lamp")); _same("look at my lamp", ("look", "lamp")); _same("examine lamp", ("look", "lamp"))
# Directions
_same("north", ("go", "north")); _same("n", ("go", "north")); _same("go u", ("go", "up")); _same("D", ("go", "down"))
# Nothing, and something strange
_same("", ("", "")); _same("  ", ("", "")); _same("the", ("", "")); _same("sing a song", ("sing", "song"))
```
```wrong
SAME = {"get": "take", "grab": "take", "pick": "take", "examine": "look",
        "n": "north", "s": "south", "e": "east", "w": "west", "u": "up", "d": "down"}

def understand(line):
    words = line.lower().replace("the ", "").replace("a ", "").replace("up ", "").replace("at ", "").split()
    if not words:
        return "", ""
    verb = SAME.get(words[0], words[0])
    if verb in ("north", "south", "east", "west", "up", "down"):
        return "go", verb
    return verb, " ".join(words[1:])
```
:::

### Step 3: the game itself

::: exercise adventure-game "From a verb to a method"
Write the class `Game`. `Game(start)` begins at that place, with an empty set `bag`. `do(verb, thing)` returns a text. It looks for a method with the name `do_` and the verb:

- `do_go`: moves, and returns the description of the new place, or `You can't go west.`
- `do_take`: moves the thing from the place to the bag, and returns `You take the lamp.`, or `There's no lamp here.`
- `do_drop`: the other way round: `You put down the lamp.`, or `You don't have a lamp.`
- `do_look`: the description of the place.

For an unknown verb, the answer is `I don't know how to sing.`

```starter
class Place:
    def __init__(self, name, text):
        self.name, self.text = name, text
        self.exits, self.things = {}, set()

    def describe(self):
        return f"{self.name}\n{self.text}"

class Game:
    def __init__(self, start):
        self.place = start

    def do(self, verb, thing):
        return self.place.describe()

beach = Place("The beach", "Grey sand.")
beach.things.add("lamp")
game = Game(beach)
print(game.do("take", "lamp"))
print(game.do("sing", "song"))
```
hint: `method = getattr(self, f"do_{verb}", None)` gives you the method, or `None` if it isn't there.
hint: Every method gets `thing`, also `do_look`, even if it doesn't need it.
```solution
class Place:
    def __init__(self, name, text):
        self.name, self.text = name, text
        self.exits, self.things = {}, set()

    def describe(self):
        return f"{self.name}\n{self.text}"

class Game:
    def __init__(self, start):
        self.place = start
        self.bag = set()

    def do(self, verb, thing):
        method = getattr(self, f"do_{verb}", None)
        if method is None:
            return f"I don't know how to {verb}."
        return method(thing)

    def do_look(self, thing):
        return self.place.describe()

    def do_go(self, direction):
        if direction not in self.place.exits:
            return f"You can't go {direction}."
        self.place = self.place.exits[direction]
        return self.place.describe()

    def do_take(self, thing):
        if thing not in self.place.things:
            return f"There's no {thing} here."
        self.place.things.remove(thing)
        self.bag.add(thing)
        return f"You take the {thing}."

    def do_drop(self, thing):
        if thing not in self.bag:
            return f"You don't have a {thing}."
        self.bag.remove(thing)
        self.place.things.add(thing)
        return f"You put down the {thing}."

beach = Place("The beach", "Grey sand.")
beach.things.add("lamp")
game = Game(beach)
print(game.do("take", "lamp"))
print(game.do("sing", "song"))
```

```tests
_a, _b = Place("A", "Text a."), Place("B", "Text b.")
_a.exits["north"], _b.exits["south"] = _b, _a
_a.things.add("lamp")
_g = Game(_a)
# Look, and an unknown verb
assert _g.do("look", "") == "A\nText a.", f"look gives {_g.do('look', '')!r}."
assert _g.do("sing", "song") == "I don't know how to sing.", f"For an unknown verb I got {_g.do('sing', 'song')!r}."
# Take
assert _g.do("take", "key") == "There's no key here." and _g.do("take", "lamp") == "You take the lamp."
assert _g.bag == {"lamp"} and _a.things == set(), f"After taking the lamp, the bag has {_g.bag}, and the place {_a.things}."
assert _g.do("take", "lamp") == "There's no lamp here.", "You can't take the lamp twice."
# Go
assert _g.do("go", "west") == "You can't go west." and _g.place is _a
assert _g.do("go", "north") == "B\nText b." and _g.place is _b, "After going north, you should be in B."
# Drop somewhere else
assert _g.do("drop", "key") == "You don't have a key." and _g.do("drop", "lamp") == "You put down the lamp."
assert _b.things == {"lamp"} and _g.bag == set(), "The lamp should now be in B."
# Two games
assert Game(_a).bag == set() and Game(_a).bag is not _g.bag
```
```wrong
class Place:
    def __init__(self, name, text):
        self.name, self.text = name, text
        self.exits, self.things = {}, set()

    def describe(self):
        return f"{self.name}\n{self.text}"

class Game:
    def __init__(self, start):
        self.place = start
        self.bag = set()

    def do(self, verb, thing):
        if verb == "look":
            return self.place.describe()
        if verb == "go":
            self.place = self.place.exits.get(thing, self.place)
            return self.place.describe()
        if verb == "take":
            self.bag.add(thing)
            return f"You take the {thing}."
        if verb == "drop":
            self.bag.discard(thing)
            return f"You put down the {thing}."
        return f"I don't know how to {verb}."
```
:::

## The whole program

The story comes last. The class `Lighthouse` inherits everything from `Game`, and only adds what's special in this world: a door with a lock, and an end.

```python "The lighthouse"
OPPOSITE = {"north": "south", "south": "north", "east": "west", "west": "east", "up": "down", "down": "up"}
SAME = {"get": "take", "grab": "take", "pick": "take", "examine": "look", "i": "bag", "inventory": "bag",
        "n": "north", "s": "south", "e": "east", "w": "west", "u": "up", "d": "down"}
SKIP = {"the", "a", "an", "to", "my"}


class Place:
    def __init__(self, name, text, *things):
        self.name, self.text = name, text
        self.exits, self.things = {}, set(things)

    def connect(self, direction, other):
        """Makes a way there and a way back."""
        self.exits[direction] = other
        other.exits[OPPOSITE[direction]] = self

    def describe(self):
        line = f"You can go {', '.join(sorted(self.exits))}."
        if self.things:
            line += f" You see: {', '.join(sorted(self.things))}."
        return f"{self.name}\n{self.text}\n{line}"


class Game:
    """Everything that's the same in every adventure."""

    def __init__(self, start):
        self.place, self.bag, self.over = start, set(), False

    @staticmethod
    def understand(line):
        words = [word for word in line.lower().split() if word not in SKIP]
        if words[:2] in (["pick", "up"], ["look", "at"]):
            del words[1]
        if not words:
            return "look", ""
        verb, rest = SAME.get(words[0], words[0]), words[1:]
        if verb in OPPOSITE and not rest:
            return "go", verb
        if verb == "go" and rest:
            rest = [SAME.get(rest[0], rest[0])]
        return verb, " ".join(rest)

    def do(self, line):
        verb, thing = self.understand(line)
        method = getattr(self, f"do_{verb}", None)
        return method(thing) if method else f"I don't know how to {verb}."

    def do_look(self, thing):
        return self.place.describe()

    def do_bag(self, thing):
        return f"You have: {', '.join(sorted(self.bag)) or 'nothing'}."

    def do_go(self, direction):
        if direction not in self.place.exits:
            return f"You can't go {direction or 'there'}."
        self.place = self.place.exits[direction]
        return self.place.describe()

    def do_take(self, thing):
        if thing not in self.place.things:
            return f"There's no {thing or 'such thing'} here."
        self.place.things.remove(thing)
        self.bag.add(thing)
        return f"You take the {thing}."

    def do_drop(self, thing):
        if thing not in self.bag:
            return f"You don't have a {thing}."
        self.bag.remove(thing)
        self.place.things.add(thing)
        return f"You put down the {thing}."


class Lighthouse(Game):
    """This story. Find a way in, and light the lamp at the top before the ship comes."""

    def __init__(self):
        beach = Place("The beach", "Grey sand, and a lighthouse on the rocks. Far away, there's a ship.", "matches")
        self.door = Place("The door", "A heavy wooden door in a stone wall. It's locked.")
        cave = Place("The cave", "It's wet here, and it smells of seaweed.", "key", "shell")
        self.stairs = Place("The stairs", "Two hundred steps, round and round.")
        self.top = Place("The top", "Wind, windows, and a great lamp. It isn't burning.")
        beach.connect("north", self.door)
        beach.connect("east", cave)
        self.stairs.connect("up", self.top)
        super().__init__(beach)

    def do_open(self, thing):
        if self.place is not self.door or thing != "door":
            return "There's nothing to open."
        if "north" in self.door.exits:
            return "It's open already."
        if "key" not in self.bag:
            return "It's locked, and you have no key."
        self.door.connect("north", self.stairs)
        self.door.text = "A heavy wooden door. It's open."
        return "The key turns, with a lot of noise. You can go north now."

    def do_light(self, thing):
        if self.place is not self.top or thing != "lamp":
            return "There's nothing to light here."
        if "matches" not in self.bag:
            return "With what? You need fire."
        self.over = True
        return "The light goes round over the sea. The ship turns away from the rocks. You did it!"


game = Lighthouse()
print(game.place.describe())
while not game.over:
    print(game.do(input("> ")))
```
```output
The beach
Grey sand, and a lighthouse on the rocks. Far away, there's a ship.
You can go east, north. You see: matches.
> take the matches
You take the matches.
> n
The door
A heavy wooden door in a stone wall. It's locked.
You can go south.
> open the door
It's locked, and you have no key.
> s
The beach
Grey sand, and a lighthouse on the rocks. Far away, there's a ship.
You can go east, north.
> e
The cave
It's wet here, and it smells of seaweed.
You can go west. You see: key, shell.
> grab key
You take the key.
> w
The beach
Grey sand, and a lighthouse on the rocks. Far away, there's a ship.
You can go east, north.
> north
The door
A heavy wooden door in a stone wall. It's locked.
You can go south.
> open door
The key turns, with a lot of noise. You can go north now.
> n
The stairs
Two hundred steps, round and round.
You can go south, up.
> up
The top
Wind, windows, and a great lamp. It isn't burning.
You can go down.
> light the lamp
The light goes round over the sea. The ship turns away from the rocks. You did it!
```
```input
take the matches
n
open the door
s
e
grab key
w
north
open door
n
up
light the lamp
```

The world is only checked where it matters. For a second story, you write a new class of about thirty lines, and the class `Game` stays exactly as it is.

## Go further

- Make the cave dark: you only see what's there if you've lit something first.
- Let the ship come closer with every step. After 20 steps, it's too late.
- Add a person you can talk to: `do_talk`.
- Save the game with `pickle` ([[how-to/save-objects-to-a-file|how to]]), so that you can go on tomorrow.
- Write the shortest way to the end as a test. With [[8.11|a graph]], the computer can even find it by itself.
