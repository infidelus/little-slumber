"""
Packed lunches, for the school trip.

Everything has to go in, and there's no room to spare. That would be easy enough, but there's
somebody who has to eat it, and they've got opinions: the banana mustn't touch the egg, and
the pickled onion has to be in a corner, where it can be watched.

The box is packed here first, at random, and then the child only asks for things that are
true of it, so it can always be done. They go on asking until hardly any of the other
ways that it might have been packed would do.
Any way that suits them will do. It doesn't have to be the one that was thought of here.
"""
import functools
import random

from . import resident

STAR = 5
AGES = (4, 12)
HAD = 6
# How wide and how high the box is, how many out of sixty ways of packing it can still be left, and the most that somebody can ask for.
BOXES = [(4, 4, 5, 3), (5, 4, 2, 4), (6, 4, 1, 6)]
LOTS = 60
# What goes in. Which squares it takes up, and what it's called.
FOODS = {
    "egg": (((0, 0), (1, 0), (0, 1), (1, 1)), "the egg sandwiches"), "pie": (((0, 0), (1, 0), (0, 1), (1, 1)), "the pork pie"), "sausage": (((0, 0), (1, 0), (2, 0)), "the sausage roll"), "banana": (((0, 0), (0, 1), (0, 2), (1, 2)), "the banana"),
    "carrots": (((0, 0), (1, 0), (2, 0), (3, 0)), "the carrot sticks"), "grapes": (((1, 0), (2, 0), (0, 1), (1, 1)), "the grapes"), "ginger": (((1, 0), (0, 1), (1, 1), (2, 1)), "the gingerbread man"), "crisps": (((0, 0), (0, 1)), "the crisps"),
    "juice": (((0, 0), (0, 1)), "the blackcurrant juice"), "apple": (((0, 0),), "the apple"), "onion": (((0, 0),), "the pickled onion"), "biscuit": (((0, 0),), "the biscuit"), "cake": (((0, 0), (0, 1), (1, 1)), "the slice of cake"), "celery": (((0, 0), (1, 0), (2, 0), (3, 0)), "the celery"),
}
SMALL = ("apple", "onion", "biscuit")
# What they ask for. {a} and {b} are things to eat.
ASKS = dict(
    apart=["{A} mustn’t touch {b}.", "{A} mustn’t touch {b}. I can always tell.", "Not {a} next to {b}. Not after last time.", "{A} can’t go beside {b}. It gets in.", "If {a} and {b} have been touching, then I’m not hungry."],
    beside=["{A} has to be next to {b}. They’re friends.", "I want {a} next to {b}, so that I can have them together.", "{A} goes beside {b}. It always does."],
    corner=["{A} has to be in a corner, where I can find it.", "{A} goes in a corner. Any corner.", "I want {a} in a corner, or it rolls about."],
)
PLURAL = ("egg", "carrots", "grapes", "crisps")
TRIPS = ["the castle. It’s mostly a wall now", "a farm, which is a mile from the one that they live next to", "the museum of string", "the seaside, and back, in the same day", "a steam engine that doesn’t go", "some caves, with a gift shop in them", "the waterworks", "a wood that’s bigger than ours"]
# And what became of it.
ATE = dict(
    chatty="{a} talked all the way through lunch, and ate it on the coach home, still talking.", nosy="{a} ate it all, having first looked in everybody else’s.", kind="{a} gave most of it to {b}, who’d dropped theirs.", grumpy="{a} ate every bit of it, and says that it was all right.",
    shy="{a} ate it behind a tree, and was very happy.", proud="{a} has told the whole class who packed it, and would like the same again tomorrow.", dreamy="{a} ate it at half past nine, by mistake, looking out of the window.", tidy="{a} ate it from left to right.",
    daring="{a} swapped the lot for a frog, and then swapped the frog back.", honest="{a} ate it all, except for one bit, and has brought that home to show you.", early="{a} had eaten it before the coach had got to the bridge.", nightowl="{a} went to sleep on it. It was still very good, but flat.",
)


@functools.lru_cache(maxsize=None)
def turned(food, turn):
    """The squares that something takes up when it's been turned round this many times, with the top left corner at nought, nought."""
    squares = FOODS[food][0]
    for _ in range(turn % 4):
        squares = tuple((-y, x) for x, y in squares)
    left, top = min(x for x, _ in squares), min(y for _, y in squares)
    return tuple(sorted(((x - left, y - top) for x, y in squares), key=lambda s: (s[1], s[0])))


@functools.lru_cache(maxsize=None)
def _ways(food):
    """The ways round that are really different from one another."""
    found = {}
    for turn in range(4):
        found.setdefault(turned(food, turn), turn)
    return tuple((turn, squares) for squares, turn in found.items())


def packed(wide, high, foods, dice, patience=400):
    """One way of getting it all in, or nothing, if it's taking too long. It's {food: (turn, x, y)}."""
    taken, where, tries = [[None] * wide for _ in range(high)], {}, [0]

    def more():
        tries[0] += 1
        if tries[0] > patience:
            return False
        spot = next(((x, y) for y in range(high) for x in range(wide) if taken[y][x] is None), None)
        if spot is None:
            return True
        left = [f for f in foods if f not in where]
        dice.shuffle(left)
        for food in left:
            ways = list(_ways(food))
            dice.shuffle(ways)
            for turn, squares in ways:
                # Its first square has to go in the first empty one.
                x, y = spot[0] - squares[0][0], spot[1]
                cells = [(x + a, y + b) for a, b in squares]
                if all(0 <= p < wide and q < high and taken[q][p] is None for p, q in cells):
                    for p, q in cells:
                        taken[q][p] = food
                    where[food] = (turn, x, y)
                    if more():
                        return True
                    del where[food]
                    for p, q in cells:
                        taken[q][p] = None
    return where if more() else None


def _covers(where):
    return {(x + a, y + b): food for food, (turn, x, y) in where.items() for a, b in turned(food, turn)}


def facts(wide, high, where):
    """What's touching what, and what's in a corner."""
    grid = _covers(where)
    touching = {tuple(sorted((food, grid[n]))) for (x, y), food in grid.items() for n in ((x + 1, y), (x, y + 1)) if n in grid and grid[n] != food}
    return touching, {grid.get(c) for c in ((0, 0), (wide - 1, 0), (0, high - 1), (wide - 1, high - 1))} - {None}


def suits(rule, found):
    kind, a, b = rule
    touching, corners = found
    return a in corners if kind == "corner" else (tuple(sorted((a, b))) in touching) == (kind == "beside")


def _menu(dice, room):
    """Enough to fill the box exactly, and not too much of any one sort."""
    while True:
        foods, left = [], room
        for food in dice.sample(sorted(FOODS), len(FOODS)):
            size = len(FOODS[food][0])
            if size <= left and not (food in SMALL and sum(f in SMALL for f in foods) >= 2):
                foods.append(food)
                left -= size
        if not left and any(f in SMALL for f in foods) and not {"carrots", "celery"} <= set(foods):
            return foods


def _lunch(dice, box):
    wide, high, few, most = box
    while True:
        foods = _menu(dice, wide * high)
        where = packed(wide, high, foods, dice)
        if not where:
            continue
        true = facts(wide, high, where)
        left, rules = [facts(wide, high, other) for other in (packed(wide, high, foods, dice) for _ in range(LOTS)) if other], []
        pairs = [(a, b) for n, a in enumerate(foods) for b in foods[n + 1:]]
        could = [("beside" if tuple(sorted(p)) in true[0] else "apart", *p) for p in pairs] + [("corner", f, "") for f in foods if f in true[1] and len(FOODS[f][0]) < 4]
        dice.shuffle(could)
        while len(left) > few and len(rules) < most:
            # Something that makes a difference. They'd rather keep things apart than put them together.
            able = [(r, sum(suits(r, f) for f in left)) for r in could if r not in rules]
            able = [(r, much) for r, much in able if much < len(left) * .8]
            if not able:
                break
            fussy = [a for a in able if a[0][0] == "apart"]
            rule = min((fussy if fussy and dice.random() < .45 else able)[:6], key=lambda a: a[1])[0]
            rules.append(rule)
            left = [f for f in left if suits(rule, f)]
        if rules and len(left) <= few and len(rules) >= 2 and any(r[0] == "apart" for r in rules):
            return foods, rules


def _children(village):
    today = village.today()
    return sorted((p for p in village.living() if AGES[0] <= p.age(today) <= AGES[1] and not (p.you or p.guest or p.visiting)), key=lambda p: p.id)


def _book(village):
    return dict(dict(now=None, number=0, good=0, had=[]), **(village.lunchbox or {}))


def start(village):
    book, children = _book(village), _children(village)
    if not children:
        raise ValueError("there’s nobody at the school, and the coach has been sent back")
    dice = random.Random(f"lunch {village.seed} {book['number']}")
    recent = book["had"][-min(HAD, len(children) - 1):] if len(children) > 1 else []
    p = dice.choice([c for c in children if c.id not in recent] or children)
    box = BOXES[min(len(BOXES) - 1, (book["good"] + 1) // 2)]
    foods, rules = _lunch(dice, box)
    grown = [village.people[i] for i in p.parents if i in village.people and village.people[i].alive and village.people[i].home == p.home]
    asks = dice.choice(grown) if grown else None
    others = [c for c in children if c is not p]
    said = {kind: dice.sample(lines, len(lines)) for kind, lines in ASKS.items()}
    told = []
    for n, (kind, a, b) in enumerate(rules):
        line = said[kind][n % len(said[kind])]
        name, other = FOODS[a][1], FOODS[b][1] if b else ""
        if a in PLURAL:
            line = line.replace("{A} has to be", "{A} have to be").replace("{A} goes", "{A} go").replace("It gets in", "They get in").replace("It always does", "They always do").replace("find it", "find them").replace("it rolls", "they roll")
        told.append(dict(kind=kind, a=a, b=b, text=line.format(a=name, A=name[0].upper() + name[1:], b=other)))
    village.lunchbox = dict(book, number=book["number"] + 1, had=[*book["had"], p.id][-HAD:],
                            now=dict(number=book["number"], id=p.id, first=p.first, name=p.name, trait=dice.choice(p.traits), friend=dice.choice(others).first if others else "the driver", asks=asks.id if asks else None, by=asks.first if asks else "",
                                     trip=dice.choice(TRIPS), wide=box[0], high=box[1], foods=foods, rules=told, packed=None, said=""))


def shut(village, number, inside):
    """Put the lid on. "inside" is a list of what's where: the food, how many times it's been turned, and how far across and down it is."""
    book = _book(village)
    now = book["now"]
    if not now or type(number) is not int or number != now["number"] or now["packed"]:
        raise ValueError("the coach has gone")
    if type(inside) is not list or len(inside) != len(now["foods"]):
        raise ValueError("there’s something still to go in")
    where = {}
    for one in inside:
        if type(one) is not list or len(one) != 4 or type(one[0]) is not str or one[0] not in now["foods"] or one[0] in where or any(type(n) is not int for n in one[1:]) or not 0 <= one[1] < 4:
            raise ValueError("that isn’t what was on the kitchen table")
        where[one[0]] = (one[1], one[2], one[3])
    grid = _covers(where)
    if len(grid) != now["wide"] * now["high"] or any(not (0 <= x < now["wide"] and 0 <= y < now["high"]) for x, y in grid):
        raise ValueError("the lid won’t shut")
    found = facts(now["wide"], now["high"], where)
    if not all(suits((r["kind"], r["a"], r["b"]), found) for r in now["rules"]):
        raise ValueError(f"{now['first']} has looked in it, and has shut it again")
    now = dict(now, packed=[[food, *at] for food, at in where.items()], said=ATE[now["trait"]].format(a=now["first"], b=now["friend"]))
    book["good"] += 1
    child, asks = village.people.get(now["id"]), village.people.get(now["asks"])
    if child and child.alive:
        resident.noticed(village, child, 6, f"{{me}} packed {now['first']}’s lunch, and nothing was touching that shouldn’t have been")
    if asks and asks.alive:
        resident.noticed(village, asks, 3, f"{{me}} packed {now['first']}’s lunch for the school trip")
    if book["good"] == STAR:
        village.tell("Five lunches have gone on school trips, and all of them have come back empty. The school has asked who’s doing it, and whether they’d do the teachers’.", "village", 3, [])
    village.lunchbox = dict(book, now=now)


def tally(village):
    book = _book(village)
    return book["good"], book["good"] >= STAR


def page(village):
    book = _book(village)
    good, star = tally(village)
    shown = {k: v for k, v in book["now"].items() if k not in ("trait", "friend")} if book["now"] else None
    return dict(now=shown, good=good, star=star, need=STAR, any=bool(_children(village)), foods={k: dict(squares=v[0], name=v[1]) for k, v in FOODS.items()})
