"""
The hedge maze, which is behind the church, and is older than anybody who has come out of it.

You walk about between the hedges, and the map is whatever you've managed to draw on the back
of an envelope. There's something in the middle. Three people have lost something in there,
and two more have lost themselves. One of those knows the way, and the other one doesn't, and
they're equally sure of it.

The hedges are made here, and grow back differently whenever you ask. The walking about, and
the look of it, are in web/maze.js.
"""
import random

from . import resident

SIZE, DOOR, MIDDLE = 9, (4, 8), (4, 4)              # nine squares each way, where you go in, and where you're trying to get to
WAYS = [(0, -1), (1, 0), (0, 1), (-1, 0)]           # north, east, south and west
SHORTEST, GAPS = 16, 5                              # how far it has to be to the middle, and how many holes there are where the hedge has died
LOST = {
    "hat": ("a hat", "{who} has been wearing a tea towel."), "glove": ("a glove", "{who} never threw away the other one."), "umbrella": ("an umbrella", "{who} said that it would turn up, and that it would rain until it did."),
    "boot": ("a wellington", "{who} came out of there hopping, in March."), "ball": ("a ball", "{who} kicked it over the hedge, and has been brave about it."), "teapot": ("a teapot", "{who} would rather not say."),
}
MIDDLES = ["a stone duck. Nobody knows why it’s a duck.", "a stone duck, and somebody has knitted it a scarf.", "a stone duck. It’s looking at you as if you’re late.", "a stone duck, and a bench, and a very old sandwich."]


def _hedges(dice):
    """For every square, which of the four ways are open. Each is a number made out of 1, 2, 4 and 8."""
    ways = [[0] * SIZE for _ in range(SIZE)]

    def cut(x, y, way):
        dx, dy = WAYS[way]
        ways[y][x] |= 1 << way
        ways[y + dy][x + dx] |= 1 << (way + 2) % 4

    seen, path = {DOOR}, [DOOR]
    while path:
        x, y = path[-1]
        on = [way for way, (dx, dy) in enumerate(WAYS) if 0 <= x + dx < SIZE and 0 <= y + dy < SIZE and (x + dx, y + dy) not in seen]
        if not on:
            path.pop()
            continue
        way = dice.choice(on)
        cut(x, y, way)
        path.append((x + WAYS[way][0], y + WAYS[way][1]))
        seen.add(path[-1])
    for _ in range(GAPS):
        x, y, way = dice.randrange(SIZE - 1), dice.randrange(1, SIZE), dice.choice((0, 1))
        cut(x, y, way)
    return ways


def steps_from(ways, start):
    """How far it is to everywhere."""
    far, edge = {start: 0}, [start]
    for x, y in edge:
        for way, (dx, dy) in enumerate(WAYS):
            if ways[y][x] >> way & 1 and (x + dx, y + dy) not in far:
                far[x + dx, y + dy] = far[x, y] + 1
                edge.append((x + dx, y + dy))
    return far


def _maze(village, number):
    dice = random.Random(f"maze {village.seed} {number}")
    while True:
        ways = _hedges(dice)
        open_ways = {(x, y): bin(ways[y][x]).count("1") for y in range(SIZE) for x in range(SIZE)}
        ends = [at for at, many in open_ways.items() if many == 1 and at not in (DOOR, MIDDLE)]
        corners = [at for at, many in open_ways.items() if many == 3 and at not in (DOOR, MIDDLE)]
        if steps_from(ways, DOOR)[MIDDLE] >= SHORTEST and len(ends) >= 3 and len(corners) >= 2 and open_ways[MIDDLE] < 4:
            break
    kinds = dice.sample(list(LOST), 3)
    return ways, list(zip(kinds, dice.sample(ends, 3))), dice.sample(corners, 2), dice.random(), dice.choice(MIDDLES)


def _people(village, number):
    """Three who have lost something, and then two who are lost."""
    dice = random.Random(f"in the maze {village.seed} {number}")
    people = [p for p in village.living() if p.age(village.today()) >= 7 and not p.guest and not p.you and not p.visiting]
    return dice.sample(people, 5) if len(people) >= 5 else [dice.choice(people) for _ in range(5)]


def _book(village):
    return village.maze or dict(number=1, found=[], done=0, mazes=0, all=0)


def find(village, number, which):
    """You have come round a corner, and there it is."""
    book = _book(village)
    if type(number) is not int or number != book["number"]:
        raise ValueError("the hedges have moved since then")
    if type(which) is not int or not 0 <= which < 3:
        raise ValueError("there’s nothing there but hedge")
    if which in book["found"]:
        raise ValueError("you’ve picked that up already")
    kind, _ = _maze(village, number)[1][which]
    who = _people(village, number)[which]
    village.maze = dict(book, found=book["found"] + [which])
    what, more = LOST[kind]
    resident.noticed(village, who, 6, f"{{me}} went into the maze and came out with {what}")
    return f"It’s {what}, and it has {who.name} written in it. {more.format(who=who.first)}{_finished(village)}"


def middle(village, number, steps):
    """You have got there."""
    book = _book(village)
    if type(number) is not int or number != book["number"]:
        raise ValueError("the hedges have moved since then")
    if book["done"]:
        raise ValueError("you’ve been to the middle of this one")
    ways, _, _, _, there = _maze(village, number)
    least = steps_from(ways, DOOR)[MIDDLE]
    if type(steps) is not int or not least <= steps <= 99999:
        raise ValueError("nobody could have done it in that")
    village.maze = dict(book, done=steps, mazes=book["mazes"] + 1)
    how = "Nobody could have done it in fewer." if steps == least else f"It can be done in {least}, by somebody who has done it before."
    return f"You’re in the middle, and there’s {there} That was {steps} steps. {how}{_finished(village)}"


def _finished(village):
    book = village.maze
    if not book["done"] or len(book["found"]) < 3:
        return ""
    book["all"] += 1
    if book["all"] == 1:
        me = resident.you(village) if village.you else None
        village.tell(f"{me.name if me else 'Somebody'} has been all the way to the middle of the maze, and came out with everything that anybody ever lost in it.", "village", 4, [me] if me else [])
    return " And that’s everything. There’s nothing left in here but hedge."


def another(village):
    """It's a fast sort of hedge."""
    book = _book(village)
    village.maze = dict(book, number=book["number"] + 1, found=[], done=0)
    return "There has been a lot of clipping, and some shouting. It’s all different now."


def tally(village):
    book = _book(village)
    return book["mazes"], book["all"] > 0


def page(village):
    book = _book(village)
    ways, lost, corners, coin, _ = _maze(village, book["number"])
    people = _people(village, book["number"])
    today = village.today()
    looks = [dict(id=p.id, name=p.name, first=p.first, coat=p.coat, hat=p.hat, height=p.height, age=p.age(today)) for p in people]
    return dict(number=book["number"], ways=ways, door=DOOR, middle=MIDDLE, done=book["done"], mazes=book["mazes"], star=book["all"] > 0,
                lost=[dict(kind=kind, name=LOST[kind][0], at=at, who=who, found=n in book["found"]) for n, ((kind, at), who) in enumerate(zip(lost, looks))],
                people=[dict(who, at=at, knows=(n == 0) == (coin < .5)) for n, (at, who) in enumerate(zip(corners, looks[3:]))])
