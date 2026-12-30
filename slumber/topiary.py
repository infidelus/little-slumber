"""The hedge outside the village hall.

It was square, and nobody could remember why, so somebody has been given the shears. You can cut bits off, and you can't
put them back, although if you water it then it grows a little all over. Any bit that isn't joined to the ground falls off.

Then you ask whoever's going past what it is. They compare it with everything in SHAPES, by making both of them the same
size and laying one on top of the other, either way round. If two people out of three say the same thing, then that's
what it is, and it goes in the book.

The hedge is HIGH rows of WIDE squares. Each row is kept as a number in base sixteen, with the left-hand end first.
"""

import random

from . import benches

DAY = 1440
WIDE, HIGH = 44, 40
DIGITS = WIDE // 4
FULL = [f"{(1 << WIDE) - 1:0{DIGITS}x}"] * HIGH
SAME = 32                            # how many squares across they are when they're laid on top of each other
SURE, NEARLY = .75, .63              # how alike they've got to be
ASKED = 3
STAR = 6
QUIET = 4                            # days, before another one gets into the news
STEPS = 12                           # how many times you can say that you didn't mean to
_SPOT = {}                           # worked out once for each map

# What people know the shape of. Each is built up from ovals (middle, half-width, half-height), boxes (corner, width, height)
# and shapes with corners, and anything with a 0 in front of it is taken away again.
SHAPES = {
    "peacock": ("a peacock", [(1, "corners", 20, 30, 2, 8, 4, 3, 12, 2, 24, 18), (1, "oval", 9, 9, 8, 8), (1, "oval", 22, 25, 10, 8), (1, "corners", 25, 24, 30, 8, 35, 8, 32, 28), (1, "oval", 33, 8, 4, 4), (1, "corners", 35, 6, 42, 9, 35, 10),
                              (1, "box", 32, 1, 1.5, 5), (1, "box", 35, 2, 1.5, 4), (1, "box", 20, 30, 5, 10), (1, "box", 12, 37, 21, 3)]),
    "cat": ("a cat", [(1, "oval", 21, 28, 11, 13), (1, "oval", 24, 12, 8.5, 7.5), (1, "corners", 16, 10, 17, 1, 23, 7), (1, "corners", 26, 7, 32, 1, 32.5, 10), (1, "box", 11, 36, 22, 4), (1, "oval", 36, 30, 7, 9), (0, "oval", 36, 28, 3.6, 6),
                      (0, "box", 33, 16, 11, 9), (1, "box", 30, 36, 8, 4)]),
    "teapot": ("a teapot", [(1, "corners", 10, 22, 1, 12, 5, 10, 14, 18), (1, "corners", 10, 30, 1, 12, 5, 10, 16, 20), (1, "oval", 36, 23, 7.5, 8), (0, "oval", 37, 23, 4, 4.6), (1, "oval", 22, 25, 13, 12), (1, "box", 15, 10, 14, 4),
                            (1, "oval", 22, 8, 3.5, 3.5), (1, "box", 14, 36, 16, 4)]),
    "chicken": ("a chicken", [(1, "oval", 20, 24, 14, 10), (1, "corners", 2, 8, 14, 16, 12, 30, 4, 24), (1, "corners", 24, 24, 28, 9, 36, 9, 34, 26), (1, "oval", 32, 10, 5, 5), (1, "corners", 36, 8, 43, 11, 36, 13), (1, "oval", 28.5, 5, 1.7, 3),
                              (1, "oval", 32.5, 4, 1.7, 3), (1, "oval", 36.3, 6, 1.7, 3), (1, "oval", 36, 16, 1.8, 3), (1, "box", 17, 32, 3, 8), (1, "box", 23, 32, 3, 8), (1, "box", 13, 38, 18, 2)]),
    "rabbit": ("a rabbit", [(1, "oval", 19, 28, 13, 11), (1, "oval", 31, 19, 8, 7), (1, "oval", 27, 8, 2.3, 7.5), (1, "oval", 33.5, 8, 2.3, 7.5), (1, "oval", 5, 28, 4, 4), (1, "box", 10, 36, 26, 4), (1, "box", 28, 24, 6, 14)]),
    "ship": ("a ship", [(1, "corners", 3, 29, 41, 29, 35, 40, 10, 40), (1, "box", 21, 1, 2, 30), (1, "corners", 23, 3, 40, 26, 23, 26), (1, "corners", 21, 6, 21, 26, 7, 26)]),
    "mushroom": ("a mushroom", [(1, "oval", 22, 17, 19, 15), (0, "box", 0, 19, 44, 21), (1, "corners", 17, 18, 27, 18, 30, 40, 14, 40)]),
    "snail": ("a snail", [(1, "oval", 18, 20, 14, 14), (1, "corners", 1, 40, 4, 32, 34, 32, 36, 18, 42, 18, 42, 34, 37, 40), (1, "box", 36, 9, 1.6, 10), (1, "box", 40.4, 9, 1.6, 10), (1, "oval", 36.8, 8.5, 1.8, 1.8), (1, "oval", 41.2, 8.5, 1.8, 1.8)]),
    "elephant": ("an elephant", [(1, "oval", 19, 18, 15, 12), (1, "oval", 33, 14, 8.5, 9), (1, "corners", 36, 16, 42, 14, 43, 36, 38, 36), (1, "box", 6, 24, 7, 16), (1, "box", 24, 24, 7, 16), (1, "corners", 5, 14, 1, 28, 3, 28, 7, 18)]),
    "pawn": ("something from a chess set", [(1, "oval", 22, 9, 7.5, 8), (1, "box", 13, 16, 18, 3.5), (1, "corners", 18, 18, 26, 18, 29, 33, 15, 33), (1, "box", 11, 32, 22, 4), (1, "box", 8, 36, 28, 4)]),
    "house": ("a house", [(1, "box", 7, 18, 30, 22), (1, "corners", 2, 19, 22, 3, 42, 19), (1, "box", 30, 2, 5, 12)]),
    "crown": ("a crown", [(1, "corners", 5, 34, 2, 10, 13, 22, 22, 5, 31, 22, 42, 10, 39, 34), (1, "oval", 2.8, 9, 2.6, 2.6), (1, "oval", 22, 4, 2.8, 2.8), (1, "oval", 41.2, 9, 2.6, 2.6), (1, "box", 5, 33, 34, 7)]),
    "swan": ("a swan", [(1, "oval", 19, 30, 17, 9), (1, "corners", 2, 18, 12, 24, 8, 32, 2, 28), (1, "corners", 28, 30, 34, 14, 34, 8, 39, 8, 40, 16, 36, 32), (1, "oval", 35, 6, 5, 5), (1, "corners", 30, 4, 24, 8, 31, 9), (1, "box", 4, 36, 32, 4)]),
    "heart": ("a heart", [(1, "oval", 13, 13, 11, 11), (1, "oval", 31, 13, 11, 11), (1, "corners", 3, 18, 41, 18, 24, 40, 20, 40), (1, "box", 18, 36, 8, 4)]),
    "dinosaur": ("a dinosaur", [(1, "oval", 20, 26, 13, 9), (1, "corners", 26, 26, 31, 6, 37, 6, 34, 30), (1, "oval", 36, 6, 6.5, 4.5), (1, "corners", 10, 22, 0, 37, 4, 38, 18, 34), (1, "box", 13, 30, 6, 10), (1, "box", 24, 30, 6, 10)]),
    "cactus": ("a cactus", [(1, "box", 17, 5, 10, 35), (1, "oval", 22, 6, 5, 5), (1, "box", 6, 14, 5.5, 14), (1, "oval", 8.8, 14, 2.8, 3), (1, "box", 6, 23, 14, 5.5), (1, "box", 32.5, 9, 5.5, 15), (1, "oval", 35.2, 9, 2.8, 3), (1, "box", 25, 19, 13, 5.5)]),
}
CERTAIN = ["“Oh, it’s {it}!” says {a}. “Isn’t it good?”", "“That’s {it},” says {a}, without even slowing down.", "“{It},” says {a}. “I had an aunt with one of those.”", "{a} says “hello” to it. {a} thinks that it’s {it}.", "“{It}!” says {a}. “What’s it doing outside the hall?”", "“I’d know {it} anywhere,” says {a}."]
PERHAPS = ["“Is it {it}?” says {a}, with their head on one side.", "“I want to say that it’s {it},” says {a}, “but I don’t want to be rude.”", "{a} walks all the way round it, and says that it might be {it}.", "“It’s {it},” says {a}, “or else it’s somebody I know.”"]
SQUARE = ["“It’s a hedge,” says {a}.", "“Have you started?” says {a}.", "{a} says that they’ve always liked it, just as it is.", "“Very square,” says {a}. “Well done.”"]
NO_IDEA = ["“It’s lovely,” says {a}. “What is it?”", "{a} looks at it for some time, and asks how you are.", "“Is it finished?” says {a}. “Oh. Yes, I can see that now.”", "“It’s a potato,” says {a}. “Is it a potato?”", "{a} says that it’s very modern.", "“I expect that it’ll grow back,” says {a}, kindly.", "“It’s the vicar,” says {a}. “It isn’t? I shan’t say anything.”"]
NOTHING = "There’s nothing there. {a} has asked where the hedge has gone."
NEWS = ["The hedge outside the hall is now {it}. {a} knew what it was straight away.", "The hedge outside the hall has been cut into the shape of {it}. {a} has had a photograph taken with it.", "There’s {it} outside the hall. {a} says that it’s a hedge, if you get close enough."]
_DRAWN = {}


# -- cutting, and falling off -----------------------------------------------------
def _cells(rows):
    return {(x, y) for y, row in enumerate(rows) for x, bit in enumerate(f"{int(row, 16):0{WIDE}b}") if bit == "1"}


def _rows(cells):
    rows = [0] * HIGH
    for x, y in cells:
        rows[y] |= 1 << (WIDE - 1 - x)
    return [f"{row:0{DIGITS}x}" for row in rows]


def standing(cells):
    """Whatever's still joined to the ground."""
    edge = [(x, HIGH - 1) for x in range(WIDE) if (x, HIGH - 1) in cells]
    held = set(edge)
    while edge:
        x, y = edge.pop()
        for near in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if near in cells and near not in held:
                held.add(near)
                edge.append(near)
    return held


# -- what it looks like -------------------------------------------------------------
def _inside(corners, x, y):
    within = False
    for (a, b), (c, d) in zip(corners, corners[1:] + corners[:1]):
        if (b > y) != (d > y) and x < (c - a) * (y - b) / (d - b) + a:
            within = not within
    return within


def drawn(key):
    """The squares that make one of the SHAPES."""
    if key not in _DRAWN:
        cells = set()
        for add, kind, *at in SHAPES[key][1]:
            if kind == "oval":
                hit = {(x, y) for y in range(HIGH) for x in range(WIDE) if ((x + .5 - at[0]) / at[2]) ** 2 + ((y + .5 - at[1]) / at[3]) ** 2 <= 1}
            elif kind == "box":
                hit = {(x, y) for y in range(HIGH) for x in range(WIDE) if at[0] <= x + .5 <= at[0] + at[2] and at[1] <= y + .5 <= at[1] + at[3]}
            else:
                corners = list(zip(at[::2], at[1::2]))
                hit = {(x, y) for y in range(HIGH) for x in range(WIDE) if _inside(corners, x + .5, y + .5)}
            cells = cells | hit if add else cells - hit
        _DRAWN[key] = cells
    return _DRAWN[key]


def _stretched(cells):
    """The same thing, made to fit a square, and how much wider than it's high it was before."""
    left, top = min(x for x, _ in cells), min(y for _, y in cells)
    wide, high = max(x for x, _ in cells) + 1 - left, max(y for _, y in cells) + 1 - top
    return {(i, j) for j in range(SAME) for i in range(SAME) if (left + int((i + .5) * wide / SAME), top + int((j + .5) * high / SAME)) in cells}, wide / high


def alike(cells):
    """How much it looks like each of the SHAPES, from 0 to 1."""
    mine, ratio = _stretched(cells)
    other = {(SAME - 1 - i, j) for i, j in mine}
    found = {}
    for key in SHAPES:
        theirs, theirs_ratio = _stretched(drawn(key))
        found[key] = max(len(way & theirs) / len(way | theirs) for way in (mine, other)) * min(ratio / theirs_ratio, theirs_ratio / ratio) ** .5
    return found


# -- the hedge ------------------------------------------------------------------------
def _book(village):
    return dict(dict(rows=FULL, done={}, said=[], number=0, told=-99, before=[]), **(village.topiary or {}))


def _now(village, book, rows):
    """What it's like now, keeping hold of what it was like before."""
    if rows != book["rows"]:
        book.update(rows=rows, said=[], before=(book["before"] + [book["rows"]])[-STEPS:])
    village.topiary = book
    return dict(rows=rows, said=book["said"], back=bool(book["before"]))


def undo(village):
    book = _book(village)
    if not book["before"]:
        raise ValueError("there’s nothing to undo")
    book.update(rows=book["before"][-1], before=book["before"][:-1], said=[])
    village.topiary = book
    return dict(rows=book["rows"], said=[], back=bool(book["before"]))


def cut(village, rows):
    """You've been round it with the shears. Only what was there already can still be there."""
    if type(rows) is not list or len(rows) != HIGH or not all(type(row) is str and len(row) == DIGITS and set(row) <= set("0123456789abcdef") for row in rows):
        raise ValueError("that isn’t a hedge")
    book = _book(village)
    if any(int(new, 16) & ~int(old, 16) for new, old in zip(rows, book["rows"])):
        raise ValueError("you can’t put bits back on")
    return _now(village, book, _rows(standing(_cells(rows))))


def water(village):
    """It grows by one leaf, all the way round."""
    book = _book(village)
    cells = _cells(book["rows"])
    if not cells:
        raise ValueError("there’s nothing left to water")
    more = cells | {(x + a, y + b) for x, y in cells for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= x + a < WIDE and 0 <= y + b < HIGH}
    return _now(village, book, _rows(more))


def start_again(village):
    return _now(village, _book(village), FULL)


def _guess(person, likes, dice):
    """What somebody thinks it is, and whether they're certain. Dreamy people aren't very reliable."""
    wobble = .06 if "dreamy" in person.traits else .02
    seen = {key: how + dice.uniform(-wobble, wobble) for key, how in likes.items()}
    best = max(seen, key=seen.get)
    return (best, 2) if seen[best] >= SURE else (best, 1) if seen[best] >= NEARLY else (None, 0)


def ask(village):
    """Three people who happen to be going past."""
    book, cells = _book(village), _cells(_book(village)["rows"])
    book["number"] += 1
    dice = random.Random(f"topiary {village.seed} {book['number']}")
    people = sorted((p for p in village.living() if p.age(village.today()) >= 5 and not (p.you or p.guest or p.visiting)), key=lambda p: p.id)
    asked = dice.sample(people, min(ASKED, len(people)))
    square = len(cells) > WIDE * HIGH * .93
    likes = alike(cells) if cells and not square else {}
    said, votes, used = [], {}, set()
    for person in asked:
        key, sure = _guess(person, likes, dice) if likes else (None, 0)
        lines = [NOTHING] if not cells else SQUARE if square else (NO_IDEA, PERHAPS, CERTAIN)[sure]
        line = dice.choice([one for one in lines if one not in used] or lines)
        used.add(line)
        it = SHAPES[key][0] if key else ""
        said.append(dict(id=person.id, name=person.name, text=line.format(a=person.first, it=it, It=it[:1].upper() + it[1:])))
        if key:
            votes[key] = votes.get(key, 0) + 1
    book["said"] = said
    winner = next((key for key, n in votes.items() if n >= 2), None)
    new = bool(winner and winner not in book["done"])
    if winner:
        book["done"] = {**book["done"], winner: book["rows"]}
        today = village.minute // DAY
        if new and today - book["told"] >= QUIET:
            book["told"] = today
            knew = next(person for person, one in zip(asked, said) if SHAPES[winner][0].lower() in one["text"].lower())
            village.tell(dice.choice(NEWS).format(it=SHAPES[winner][0], a=knew.first), "village", 4, [knew])
    village.topiary = book
    return dict(is_it=winner, new=new, said=said)


# -- for everybody else ----------------------------------------------------------------
def spot(village):
    """Which bit of grass it's growing on: the nearest to the front door of the hall that has got enough room."""
    world = village.map
    if village.seed not in _SPOT:
        x0, y0 = world.places["hall"]["door"]
        taken = list(benches._spots(village).values())
        room = [(x, y) for x in range(3, len(world.grid[0]) - 3) for y in range(4, len(world.grid) - 2)
                if all(world.get(x + a, y + b) == "." for a in range(-1, 2) for b in range(-1, 1)) and all(abs(x - a) + abs(y - b) > 3 for a, b in taken)]
        _SPOT.clear()
        _SPOT[village.seed] = min(room, key=lambda c: (c[1] < y0 + 2, (c[0] - x0) ** 2 + (c[1] - y0 - 2) ** 2, c)) if room else (x0 + 3, y0 + 2)
    return _SPOT[village.seed]


def on_the_map(village):
    """Only once you've touched it. Until then nobody has noticed that it's there."""
    return dict(at=spot(village), rows=village.topiary["rows"]) if village.topiary else None


def tally(village):
    done = _book(village)["done"]
    return len(done), len(done) >= STAR


def page(village):
    book = _book(village)
    return dict(rows=book["rows"], wide=WIDE, high=HIGH, said=[one for one in book["said"] if one["id"] in village.people], star=STAR, back=bool(book["before"]),
                shapes=[dict(key=key, name=name, rows=_rows(drawn(key)), mine=book["done"].get(key)) for key, (name, _) in SHAPES.items()])
