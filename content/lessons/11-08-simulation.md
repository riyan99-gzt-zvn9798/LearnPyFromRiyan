---
id: 11.8
title: Simulation and complex systems
summary: Build a small world in the computer, let time pass, and see what happens.
before: random numbers (lesson 2.6), NumPy (lesson 9.1) and charts (lesson 9.10)
related: 8.10, 9.1, 9.10, 11.2, 11.7
source: GE071 | Modeling and Simulation in Python | Allen B. Downey | Chapter 4: Sweeping Parameters, and chapter 11: Epidemiology | https://allendowney.github.io/ModSimPy/chap04.html
source: GE140 | Think Complexity | Allen B. Downey | Chapter 6: Game of Life, and chapter 9: Agent-based models | https://greenteapress.com/complexity2/html/thinkcomplexity2007.html
---

## What it is and when to use it

How many tills does a shop need, so that nobody waits longer than five minutes? You could try it out with real customers. Or you build the shop in your program, let a thousand days go by, and count.

That's a **simulation**. You'd use it when trying it out for real is too expensive, too slow or too dangerous, and when there's no simple formula. It's also good for understanding: with a few simple rules for each part, the whole sometimes does something that you'd never have expected.

## Set it up

The simplest simulations need only Python and `random`. For larger ones and for charts: `python -m pip install numpy matplotlib networkx`. All examples run here.

## How it works

Nearly every simulation has the same parts:

1. The **state**: everything that's true at this moment. How long is the queue?
2. A **step**: what changes in one minute, day or round?
3. A **measure**: what do you want to know at the end?
4. **Settings** that you can change: the number of tills.

And then two loops: one through time, and one that repeats it all often enough. After one run you only know what *can* happen. After a thousand, you know what's normal.

A simulation is a simplified world. What you leave out is just as important as what you put in. So always write down what you assume.

## Examples

### A queue in a bakery

We assume: on average, a customer comes in every 2 minutes. Helping one takes 1 to 5 minutes, and everyone waits in one queue.

```python "One morning, minute by minute"
import random

def morning(clerks, minutes=180, chance=0.5, seed=None):
    """Returns how long each customer had to wait."""
    rng = random.Random(seed)
    queue, busy_until, waits = [], [0] * clerks, []
    for now in range(minutes):
        if rng.random() < chance:
            queue.append(now)                          # remember when they came in
        for number, until in enumerate(busy_until):
            if queue and until <= now:
                waits.append(now - queue.pop(0))
                busy_until[number] = now + rng.randint(1, 5)
    return waits

for clerks in [1, 2, 3]:
    waits = morning(clerks, seed=1)
    print(f"clerks: {clerks}, customers helped: {len(waits)}, average wait {sum(waits) / len(waits):.1f} minutes, longest {max(waits)}")
```
```output
clerks: 1, customers helped: 56, average wait 26.7 minutes, longest 58
clerks: 2, customers helped: 91, average wait 1.1 minutes, longest 5
clerks: 3, customers helped: 87, average wait 0.0 minutes, longest 1
```

With one clerk, it's even worse than it looks: the people who were still in the queue at the end aren't counted.

With `random.Random(seed)`, you get chance that you can repeat. That makes looking for mistakes possible. For the real answer, you use many different seeds.

### What if? Change one setting

```python "How busy may it get?"
import random
from statistics import mean

import matplotlib.pyplot as plt

def average_wait(clerks, chance, days=60):
    total, count = 0, 0
    for day in range(days):
        rng = random.Random(day)
        queue, busy_until = [], [0] * clerks
        for now in range(180):
            if rng.random() < chance:
                queue.append(now)
            for number, until in enumerate(busy_until):
                if queue and until <= now:
                    total, count = total + now - queue.pop(0), count + 1
                    busy_until[number] = now + rng.randint(1, 5)
    return total / count

chances = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
plt.figure(figsize=(6, 3.5))
for clerks in [1, 2, 3]:
    waits = [average_wait(clerks, chance) for chance in chances]
    plt.plot([60 * c for c in chances], waits, marker="o", label=f"{clerks} at the till")
    print(clerks, [round(w, 1) for w in waits])
plt.xlabel("customers per hour")
plt.ylabel("average wait in minutes")
plt.ylim(0, 40)
plt.legend()
plt.tight_layout()
plt.show()
```
```output
1 [0.6, 1.9, 5.6, 17.8, 29.8, 39.3, 46.6, 51.7, 55.7]
2 [0.0, 0.1, 0.2, 0.5, 1.0, 2.6, 8.2, 15.9, 23.1]
3 [0.0, 0.0, 0.0, 0.0, 0.1, 0.1, 0.2, 0.4, 0.8]
```

This is called **sweeping** a parameter. Look at the shape: for a long time, nothing seems to be wrong, and then suddenly the queue explodes. You'd never guess that from one morning. It's the same with motorways, hospitals and web servers.

### Simple rules, surprising patterns

The **Game of Life** is a world of cells that are alive or dead. In each round:

- A living cell with 2 or 3 living neighbours lives on. Otherwise it dies.
- A dead cell with exactly 3 living neighbours comes to life.

```python "One pattern that walks"
import matplotlib.pyplot as plt
import numpy as np

def step(world):
    neighbours = sum(np.roll(world, (dy, dx), axis=(0, 1)) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dy, dx) != (0, 0))
    return ((neighbours == 3) | (world & (neighbours == 2))).astype(int)

world = np.zeros((12, 12), dtype=int)
for row, column in [(1, 2), (2, 3), (3, 1), (3, 2), (3, 3)]:
    world[row, column] = 1

figure, axes = plt.subplots(1, 4, figsize=(7, 2))
for number in range(13):
    if number % 4 == 0:
        axes[number // 4].imshow(world, cmap="Greens", vmax=1.4)
        axes[number // 4].set(title=f"round {number}", xticks=[], yticks=[])
    world = step(world)
print("alive:", world.sum())
plt.tight_layout()
plt.show()
```
```output
alive: 5
```

Nobody wrote a rule that says "walk". But the pattern does, one cell to the lower right in every four rounds. It's called a *glider*. Such behaviour, which isn't in any single part, is called **emergent**.

`np.roll` pushes the whole world up one place. So all neighbours are counted at once, without a loop over the cells. What goes out on the right comes back in on the left.

### A realistic one: how fast does gossip travel?

Here each person is an **agent**, with friends of their own. In each round, everyone who knows the gossip tells one friend, chosen at random. In the first town, people only know their neighbours. In the second, one in twenty friendships is with someone far away.

```python "A few friends far away"
import random

import matplotlib.pyplot as plt
import networkx as nx

def spread(town, rounds, rng):
    """How many people know it, after each round."""
    know = {0}
    counts = [1]
    for _ in range(rounds):
        for person in list(know):
            know.add(rng.choice(list(town.neighbors(person))))
        counts.append(len(know))
    return counts

PEOPLE, RUNS, ROUNDS = 400, 20, 140
plt.figure(figsize=(6, 3.5))
for far, label in [(0, "only neighbours"), (0.05, "1 in 20 far away"), (1, "all at random")]:
    totals = [0] * (ROUNDS + 1)
    for run in range(RUNS):
        town = nx.connected_watts_strogatz_graph(PEOPLE, k=6, p=far, seed=run)
        for number, count in enumerate(spread(town, ROUNDS, random.Random(run))):
            totals[number] += count / RUNS
    half = next((n for n, count in enumerate(totals) if count >= PEOPLE / 2), None)
    print(f"{label:17} half the town knows it after", half, "rounds")
    plt.plot(totals, label=label)
plt.xlabel("round")
plt.ylabel("people who know it")
plt.legend()
plt.tight_layout()
plt.show()
```
```output
only neighbours   half the town knows it after 83 rounds
1 in 20 far away  half the town knows it after 19 rounds
all at random     half the town knows it after 11 rounds
```

A handful of friendships with people far away make a huge difference. It's nearly as fast as in a town where everybody knows people everywhere. Diseases, news and new ideas spread in the same way. That's what makes this kind of simulation so useful, and it's also why you must be careful: real people don't pick a friend at random.

> **Try this:** let people who have heard it three times stop telling it. Does everybody still get to know it?

## Common mistakes

### One run, one conclusion

Chance plays tricks. Repeat it with many seeds, and look at how much the results differ from each other.

### Changing the world while you're looking at it

If you change the cells one by one in the Game of Life, the next cell already sees the new neighbours. The rule is: first look at everything, then change everything. That's why `step` returns a *new* world.

### Forgetting to check it

Try a case of which you know the answer. No customers: is the wait 0? As many clerks as customers: does nobody wait? If the result surprises you, it's more often a mistake than a discovery.

## Exercises

::: exercise life-by-hand "The Game of Life, without NumPy"
Write `next_world(alive)`. `alive` is a set of `(row, column)`, with the living cells of a world without edges. Return the set of the next round. Don't change the set that you get.

```starter
def next_world(alive):
    return alive

print(sorted(next_world({(1, 0), (1, 1), (1, 2)})))
```
hint: Count for each cell how many living neighbours it has: go through the living cells, and give each of its 8 neighbours one point in a `Counter`.
hint: A cell lives if it has 3 points, or 2 points and is alive now.
```solution
from collections import Counter

def next_world(alive):
    points = Counter((row + dr, column + dc)
                     for row, column in alive
                     for dr in (-1, 0, 1) for dc in (-1, 0, 1)
                     if (dr, dc) != (0, 0))
    return {cell for cell, count in points.items() if count == 3 or count == 2 and cell in alive}

print(sorted(next_world({(1, 0), (1, 1), (1, 2)})))
```

```tests
# Three in a row turn round, and back
_line = {(1, 0), (1, 1), (1, 2)}
assert next_world(_line) == {(0, 1), (1, 1), (2, 1)}, f"Three in a row should turn round. I got {sorted(next_world(_line))}."
assert next_world(next_world(_line)) == _line
assert _line == {(1, 0), (1, 1), (1, 2)}, "The set that you get shouldn't change."
# A block stays the same
_block = {(0, 0), (0, 1), (1, 0), (1, 1)}
assert next_world(_block) == _block, "A block of four should stay as it is."
# One alone, and an empty world
assert next_world({(5, 5)}) == set() and next_world(set()) == set()
# Too crowded
_full = {(_r, _c) for _r in range(3) for _c in range(3)}
assert next_world(_full) == {(0, 0), (0, 2), (2, 0), (2, 2), (-1, 1), (1, -1), (1, 3), (3, 1)}, "In a full square of 3 by 3, only the corners stay alive, and 4 cells next to it come to life."
# The glider walks, also below zero
_g = {(1, 2), (2, 3), (3, 1), (3, 2), (3, 3)}
_w = _g
for _ in range(4): _w = next_world(_w)
assert _w == {(_r + 1, _c + 1) for _r, _c in _g}, "After four rounds, the glider should be one step further to the lower right."
```
```wrong
def next_world(alive):
    new = set()
    for row, column in alive:
        count = sum((row + dr, column + dc) in alive for dr in (-1, 0, 1) for dc in (-1, 0, 1)) - 1
        if count in (2, 3):
            new.add((row, column))
    return new
```
:::

::: exercise stock-days "When do you order again?"
Write `sold_out_days(demand, order_below)` for a small shop. It begins with 10 pies in stock. On each day: first an order that was placed two days ago arrives (10 pies). Then the customers come: `demand` says how many pies they want on each day. If there aren't enough, all pies are sold, and the day counts as sold out. At the end of the day, if there are fewer than `order_below` pies left and no order is on its way, you order 10. Return the number of days on which it was sold out.

```starter
def sold_out_days(demand, order_below):
    return 0

print(sold_out_days([4, 4, 4, 4, 4, 4, 4], order_below=5))
```
hint: Keep `stock`, and `arrives`: the day on which the order comes, or `None`.
hint: If you order at the end of day 3, it arrives at the beginning of day 5.
```solution
def sold_out_days(demand, order_below):
    stock, arrives, sold_out = 10, None, 0
    for day, wanted in enumerate(demand):
        if arrives == day:
            stock += 10
            arrives = None
        if wanted > stock:
            sold_out += 1
        stock = max(0, stock - wanted)
        if stock < order_below and arrives is None:
            arrives = day + 2
    return sold_out

print(sold_out_days([4, 4, 4, 4, 4, 4, 4], order_below=5))
```

```tests
# Quiet days
assert sold_out_days([1] * 9, 0) == 0, "With 9 customers and 10 pies, it's never sold out."
# Never ordering
assert sold_out_days([5, 5, 5, 5], 0) == 2, f"With order_below=0 you never order, so days 3 and 4 are sold out. I got {sold_out_days([5, 5, 5, 5], 0)}."
# Exactly enough isn't sold out
assert sold_out_days([10], 0) == 0, "If the last pie is sold to the last customer, nobody goes home without one."
# Ordering in time, or too late
assert sold_out_days([4] * 7, 5) == 2, f"With order_below=5 I expected 2 days, and got {sold_out_days([4] * 7, 5)}."
assert sold_out_days([4] * 7, 1) == 3, f"With order_below=1 I expected 3 days, and got {sold_out_days([4] * 7, 1)}."
# One order at a time
assert sold_out_days([10, 0, 10, 10, 0, 10], 5) == 1, "Only one order may be on its way, and it arrives two days later."
```
```wrong
def sold_out_days(demand, order_below):
    stock, sold_out = 10, 0
    for wanted in demand:
        if wanted > stock:
            sold_out += 1
        stock = max(0, stock - wanted)
        if stock < order_below:
            stock += 10
    return sold_out
```
:::

## Where to go next

- *Modeling and Simulation in Python* and *Think Complexity* are both free, and full of examples: epidemics, traffic jams, bungee jumping.
- `simpy` is a package for queues and factories, and `mesa` is for worlds with agents.
- If your simulation is too slow, read [[7.11|lesson 7.11]].
