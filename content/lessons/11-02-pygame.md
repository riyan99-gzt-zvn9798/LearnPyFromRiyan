---
id: 11.2
title: Games with Pygame
summary: Make something move on the screen, react to keys, and turn it into a game.
before: loops (module 2), lists (module 3), and classes (lessons 5.1 and 5.2) for the last example
related: 2.6, 5.2, 8.5, 11.1, 12.11
source: GE069 | Making Games with Python & Pygame | Al Sweigart | Chapter 2: Pygame Basics, and chapter 6: Wormy | https://inventwithpython.com/pygame/chapter2.html
---

## What it is and when to use it

**Pygame** gives you a window to draw in, 60 times per second, and tells you which keys are down. That's all you need for games such as Snake, Tetris or a jumping hero. You can also use it for a simulation that moves, or for something with a gamepad.

It's not for 3D worlds: there are engines such as Godot for that. But you learn more from Pygame, because you make everything yourself.

## Set it up

There are two versions. Take **pygame-ce**, the "community edition": it's the one that's updated often. In your program, you still write `import pygame`.

```still "In your virtual environment"
python -m pip install pygame-ce
```

If you had the old `pygame`, remove it first with `python -m pip uninstall pygame`. Run the examples on your own computer. The exercises run here.

## How it works

A game is a loop that never stands still. In each round, a **frame**, it does three things:

1. Look at what happened: keys, the mouse, the cross to close the window.
2. Change the world: move everything a little.
3. Draw everything again, from scratch.

Because that happens 60 times per second, it looks like movement.

The point (0, 0) is at the top left. `x` goes to the right, and `y` goes **down**. That takes some getting used to.

| Code | What it does |
|---|---|
| `pygame.Rect(x, y, w, h)` | a rectangle, for places and for bumping into each other |
| `rect.colliderect(other)` | do they touch? |
| `screen.fill("white")` | paint everything white |
| `pygame.draw.rect(screen, "red", rect)` | draw a rectangle |
| `pygame.draw.circle(screen, "red", (x, y), 10)` | draw a circle |
| `pygame.image.load("cat.png")` | load a picture |
| `screen.blit(picture, rect)` | put a picture on the screen |

## Examples

### Something that moves

```window move.py pg-move.png "Walk with the arrow keys"
import pygame

pygame.init()
screen = pygame.display.set_mode((480, 270))
pygame.display.set_caption("Walk")
clock = pygame.time.Clock()

player = pygame.Rect(40, 110, 50, 50)
running = True

while running:
    # 1. what happened?
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # 2. change the world
    keys = pygame.key.get_pressed()
    player.x += (keys[pygame.K_RIGHT] - keys[pygame.K_LEFT]) * 4
    player.y += (keys[pygame.K_DOWN] - keys[pygame.K_UP]) * 4
    player.clamp_ip(screen.get_rect())

    # 3. draw
    screen.fill("azure")
    pygame.draw.rect(screen, "seagreen", player, border_radius=8)
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
---
hold(pygame.K_RIGHT); yield 40
let_go(pygame.K_RIGHT); hold(pygame.K_DOWN); yield 10; let_go(pygame.K_DOWN); yield
assert (player.x, player.y) == (200, 150), player
shot()
hold(pygame.K_LEFT); yield 200
assert player.x == 0
---
A light window with one green square with round corners, somewhat left of the middle.
```

- `keys[pygame.K_RIGHT] - keys[pygame.K_LEFT]` is 1, -1 or 0, because `True` counts as 1.
- `clamp_ip` keeps the player inside the window.
- You draw on a hidden sheet. `flip()` shows it, all at once, so you never see half a picture.
- `clock.tick(60)` waits just long enough for 60 frames per second. Without it, the game would run as fast as the computer can, so on each computer differently.

### Bouncing, with speed

```window bounce.py pg-bounce.png "Balls with a speed of their own"
import random

import pygame

pygame.init()
screen = pygame.display.set_mode((480, 270))
clock = pygame.time.Clock()
random.seed(4)

balls = []
for color in ["tomato", "gold", "seagreen", "royalblue", "orchid"]:
    place = pygame.Vector2(random.randint(30, 450), random.randint(30, 240))
    speed = pygame.Vector2(random.uniform(120, 260), 0).rotate(random.randint(0, 359))
    balls.append((color, place, speed))

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    seconds = clock.tick(60) / 1000
    for color, place, speed in balls:
        place += speed * seconds
        if place.x < 20 or place.x > 460:
            speed.x = abs(speed.x) if place.x < 20 else -abs(speed.x)
        if place.y < 20 or place.y > 250:
            speed.y = abs(speed.y) if place.y < 20 else -abs(speed.y)

    screen.fill("white")
    for color, place, speed in balls:
        pygame.draw.circle(screen, color, place, 20)
    pygame.display.flip()

pygame.quit()
---
for _ in range(400):
    yield
    assert all(10 < p.x < 470 and 10 < p.y < 260 for _, p, _ in balls), balls
---
A white window with five balls in different colours: red, yellow, green, blue and purple.
```

A speed is in pixels per *second*. `clock.tick` says how many milliseconds the last frame took, so on a slow computer the balls make larger steps, and arrive at the same time. A `Vector2` is an x and a y together, and you can calculate with it.

### A realistic one: catch the stars

```window stars.py pg-stars.png "A complete game"
import random

import pygame

WIDTH, HEIGHT = 480, 360


class Game:
    """The rules. Nothing here draws or looks at keys, so you can test it."""

    def __init__(self, seed=None):
        self.random = random.Random(seed)
        self.basket = pygame.Rect(200, HEIGHT - 40, 80, 20)
        self.stars = []
        self.score, self.lives = 0, 3

    def step(self, direction):
        """One frame. direction is -1, 0 or 1."""
        self.basket.x += direction * 6
        self.basket.clamp_ip(pygame.Rect(0, 0, WIDTH, HEIGHT))
        if self.random.random() < 0.02 + self.score / 2000:
            self.stars.append(pygame.Rect(self.random.randint(0, WIDTH - 20), -20, 20, 20))
        for star in self.stars[:]:
            star.y += 3 + self.score // 10
            if star.colliderect(self.basket):
                self.score += 1
                self.stars.remove(star)
            elif star.top > HEIGHT:
                self.lives -= 1
                self.stars.remove(star)


def draw(screen, font, game):
    screen.fill("midnightblue")
    for star in game.stars:
        pygame.draw.circle(screen, "gold", star.center, 10)
    pygame.draw.rect(screen, "peru", game.basket, border_radius=6)
    screen.blit(font.render(f"{game.score} caught, {game.lives} lives", True, "white"), (10, 10))
    if game.lives <= 0:
        text = font.render("The end. Press space to play again.", True, "white")
        screen.blit(text, text.get_rect(center=(WIDTH / 2, HEIGHT / 2)))


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Catch the stars")
    font, clock = pygame.font.Font(None, 28), pygame.time.Clock()
    game = Game()
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE and game.lives <= 0:
                game = Game()
        if game.lives > 0:
            keys = pygame.key.get_pressed()
            game.step(keys[pygame.K_RIGHT] - keys[pygame.K_LEFT])
        draw(screen, font, game)
        pygame.display.flip()
        clock.tick(60)


if __name__ == "__main__":
    main()
---
import inspect
def current():
    frame = inspect.currentframe()
    while frame and "game" not in frame.f_locals: frame = frame.f_back
    return frame.f_locals["game"]
random.seed(1)
yield 3
g = current()
for _ in range(1500):
    if g.lives <= 0 or g.score >= 4 and len(g.stars) >= 3: break
    low = max(g.stars, key=lambda s: s.y, default=None)
    for key in (pygame.K_LEFT, pygame.K_RIGHT): let_go(key)
    if low and low.centerx < g.basket.left + 20: hold(pygame.K_LEFT)
    elif low and low.centerx > g.basket.right - 20: hold(pygame.K_RIGHT)
    yield
    g = current()
assert g.score >= 4 and g.lives > 0, (g.score, g.lives)
shot()
for key in (pygame.K_LEFT, pygame.K_RIGHT): let_go(key)
yield 3000
assert current().lives <= 0
press(pygame.K_SPACE); yield 3
assert current().lives == 3 and current().score == 0
---
A dark blue window with some yellow stars that are falling, and a brown basket at the bottom. At the top it says how many stars were caught, and how many lives are left.
```

The rules are in `Game`, the drawing is in `draw`, and `main` connects them to the keyboard. So you can test the rules without a window, and change how it looks without breaking the rules. While you go through the stars, some disappear from the list. That's why the loop goes through a copy, `self.stars[:]` ([[3.3|lesson 3.3]]).

## Common mistakes

### The window hangs, and says "not responding"

Your loop has to call `pygame.event.get()` in each round, even if you don't need any events. Otherwise Windows thinks that your program is stuck.

### Everything leaves a trail

You forgot `screen.fill(...)`. The old picture stays there until you paint over it.

### Loading pictures in the loop

`pygame.image.load` reads a file. Do that once, before the loop, and not 60 times per second.

### It only moves once per press

`KEYDOWN` comes once, when the key goes down. That's right for jumping or shooting. For walking, use `pygame.key.get_pressed()`, which says what's down *now*.

## Exercises

The rules of a game are ordinary Python, so you can write and test them here.

::: exercise touch "Do they touch?"
Write `touch(a, b)` for two rectangles, each as `(x, y, width, height)`. It returns `True` if they overlap. Just touching with the sides doesn't count. It's what `colliderect` does, but now you know how.

```starter
def touch(a, b):
    return a == b

print(touch((0, 0, 10, 10), (5, 5, 10, 10)))
```
hint: They overlap from left to right if a begins before b ends, and b begins before a ends.
hint: The same must be true from top to bottom.
```solution
def touch(a, b):
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    return ax < bx + bw and bx < ax + aw and ay < by + bh and by < ay + ah

print(touch((0, 0, 10, 10), (5, 5, 10, 10)))
```

```tests
_a = (10, 10, 20, 20)
# Overlapping
assert touch(_a, (25, 25, 20, 20)) and touch((25, 25, 20, 20), _a), "These overlap at a corner."
# One inside the other
assert touch(_a, (15, 15, 2, 2)) and touch((0, 0, 100, 100), _a), "One of them is inside the other."
# Like a cross
assert touch((0, 15, 50, 5), (20, 0, 5, 50)), "These cross each other, without a corner inside."
# Next to and below each other
assert not touch(_a, (40, 10, 20, 20)) and not touch(_a, (10, 40, 20, 20)), "These are apart."
# Only the sides
assert not touch(_a, (30, 10, 20, 20)), "Just touching with the sides doesn't count."
```
```wrong
def touch(a, b):
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    corners = [(bx, by), (bx + bw, by), (bx, by + bh), (bx + bw, by + bh)]
    return any(ax < x < ax + aw and ay < y < ay + ah for x, y in corners)
```
:::

::: exercise jump "Jump, and come down again"
Write the class `Hero`. `height` is how far the hero is above the ground, and begins at 0. `jump()` gives a speed of 12 upwards, but only if the hero is on the ground. `step()` is one frame: the height changes by the speed, and then the speed goes down by 1 (that's gravity). The hero never gets below the ground: on landing, height and speed are 0.

```starter
class Hero:
    def __init__(self):
        self.height = 0

    def jump(self):
        self.height = 12

    def step(self):
        pass

hero = Hero()
hero.jump()
for _ in range(3):
    hero.step()
print(hero.height)
```
hint: In `step`: first `self.height += self.speed`, and then `self.speed -= 1`.
hint: If the height is 0 or less after moving, set both to 0. But on the ground without a jump, nothing should happen either.
```solution
class Hero:
    def __init__(self):
        self.height = 0
        self.speed = 0

    def jump(self):
        if self.height == 0:
            self.speed = 12

    def step(self):
        self.height += self.speed
        self.speed -= 1
        if self.height <= 0:
            self.height = self.speed = 0

hero = Hero()
hero.jump()
for _ in range(3):
    hero.step()
print(hero.height)
```

```tests
def _path(frames, again=()):
    _h = Hero(); _h.jump(); _seen = []
    for _n in range(frames):
        if _n in again: _h.jump()
        _h.step(); _seen.append(_h.height)
    return _seen
# Going up
assert _path(3) == [12, 23, 33], f"The first three heights are {_path(3)}."
# The top, and down again
assert max(_path(40)) == 78, f"The highest point is {max(_path(40))}, and should be 78."
assert _path(40)[-1] == 0 and min(_path(40)) >= 0, "In the end the hero should be on the ground, and never below it."
# No second jump in the air
assert _path(40, again=(5,)) == _path(40), "In the air, jump() shouldn't do anything."
# But on the ground, yes
assert max(_path(70, again=(35,))[36:]) == 78, "After landing, the hero should be able to jump again."
# Standing still
_h = Hero()
for _ in range(5): _h.step()
_h.jump(); _h.step()
assert _h.height == 12, "After standing still for a while, the first jump is different."
```
```wrong
class Hero:
    def __init__(self):
        self.height = 0
        self.speed = 0

    def jump(self):
        self.speed = 12

    def step(self):
        self.height += self.speed
        self.speed -= 1
        if self.height <= 0:
            self.height = self.speed = 0
```
:::

## Where to go next

- Change `stars.py`: faster stars that are worth more, red ones that you must avoid, a picture instead of a rectangle.
- Sounds: `pygame.mixer.Sound("pling.wav").play()`.
- `pygame.sprite` helps when you have many things that move.
- The [documentation of pygame-ce](https://pyga.me/docs/) has every function, with examples.
- *Making Games with Python & Pygame*, below, builds eleven games. Its code is somewhat older, but nearly all of it still works.
