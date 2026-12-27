"""The church window.

Something has gone through it, and the coloured glass has fallen out of the lead. There are four colours, and the only
rule is the one that whoever made it kept to: no two panes that touch are the same colour. Corners don't count. Enough
of the glass is still in for there to be just one way of doing the rest.

The panes are what mathematicians call a Voronoi diagram. Points are scattered about, the same on both sides, and every
bit of the window belongs to whichever point is nearest. Four colours are always enough, for any window at all, which
took people more than a hundred and twenty years to prove.
"""

import math
import random

from . import resident

WIDE, TALL = 200, 300
GLASS = ["", "ruby", "blue", "green", "gold"]
SHORTEST = 7                         # two panes that touch along less than this would only start an argument
MOST_KEPT = 6
STAR = 3
SIZES = [(5, 3), (6, 4), (8, 4), (9, 4), (10, 5), (11, 5)]     # for the first window, and then the next: pairs of points, and points down the middle
BROKE = ["A pigeon went through it, and out of the other side, and has not said why.", "{name} was only showing somebody how to bowl.", "It was a cricket ball. Nobody has asked for it back, and nobody is going to.", "It fell out by itself, during the sermon. It isn’t thought to have been the sermon.",
         "{name} says that it was the wind. {name} was holding a ladder at the time.", "The organ found the note that it had been looking for since 1911.", "It was a pheasant. It is quite all right, and has been asked to leave."]
ABOUT = ["It is Saint Somebody, and a goose. The goose is thought to be a portrait.", "It is meant to be Jonah. The whale has been left out, because of the money.", "It is the feeding of the five thousand, seen from quite a long way off.", "It is Noah, telling two snails to hurry up.", "It was given by a Miss {last}, who asked for something without any feet in it.",
         "It is the walls of Jericho, just afterwards.", "It is Saint Swithin, and he is looking at the sky.", "Nobody knows what it is. A man came from Norwich, and he didn’t know either.", "It is Daniel in the lions’ den. The lions are all smiling, and so would you.", "It is the patron saint of lost gloves, holding up one glove."]
DONE = ["{me} has mended the church window, and the vicar has gone blue and red all down one side.", "The church window is back in, thanks to {me}. People are standing in the coloured bits.", "{me} has put the church window right. Somebody asked if it had always been that colour, and it had."]
LAST = "{me} has now mended three church windows, and has been asked, politely, about the greenhouse at the vicarage."


# -- making one -------------------------------------------------------------------
def outline():
    """A pointed arch, clockwise from the bottom left."""
    left = [(6.0, 294.0), (6.0, 130.0)]
    across, middle, top = 170.0, 130.0, 8.0     # each side is a bit of a big circle, with its middle on the line where the arch begins
    height = middle - top
    across = (94 * 94 + height * height) / (2 * 94)
    end = math.atan2(height, across - 94)
    arch = [(6 + across - across * math.cos(end * n / 9), middle - across * math.sin(end * n / 9)) for n in range(1, 10)]
    return left + arch + [(WIDE - x, y) for x, y in reversed(arch[:-1])] + [(194.0, 130.0), (194.0, 294.0)]


def _nearest(points, at):
    """The part of the window that is nearer to this point than to any of the others: [x, y, who is on the other side of the edge that starts here]."""
    shape, (x, y) = [(a, b, -1) for a, b in outline()], points[at]
    for other, (u, v) in enumerate(points):
        if other == at:
            continue
        nx, ny, new = u - x, v - y, []
        limit = (u * u + v * v - x * x - y * y) / 2
        over = [a * nx + b * ny - limit for a, b, _ in shape]
        for n, (a, b, side) in enumerate(shape):
            c, d, _ = shape[(n + 1) % len(shape)]
            here, there = over[n], over[(n + 1) % len(shape)]
            if here <= 0:
                new.append((a, b, side))
            if (here <= 0) != (there <= 0):
                t = here / (here - there)
                new.append((a + t * (c - a), b + t * (d - b), other if here <= 0 else side))
        shape = new
    return shape


def _middle(shape):
    area = x = y = 0.0
    for (a, b, _), (c, d, _) in zip(shape, shape[1:] + shape[:1]):
        bit = a * d - c * b
        area, x, y = area + bit, x + (a + c) * bit, y + (b + d) * bit
    return x / (3 * area), y / (3 * area)


def _panes(dice, pairs, centre):
    """The panes, and which of them touch, or None if any two of them only just do."""
    half = [(dice.uniform(15, 90), dice.uniform(60, 285)) for _ in range(pairs)]
    middle = [(100.0, dice.uniform(30, 285)) for _ in range(centre)]
    for _ in range(4):                           # each time, every point moves to the middle of its own pane, and they get more even
        points = half + [(WIDE - x, y) for x, y in half] + middle
        shapes = [_nearest(points, n) for n in range(len(points))]
        if any(len(shape) < 3 for shape in shapes):
            return None
        half = [_middle(shape) for shape in shapes[:pairs]]
        middle = [(100.0, _middle(shape)[1]) for shape in shapes[2 * pairs:]]
    touch = [set() for _ in shapes]
    for n, shape in enumerate(shapes):
        for (a, b, other), (c, d, _) in zip(shape, shape[1:] + shape[:1]):
            long = math.hypot(c - a, d - b)
            if other >= 0 and long > 0.01:
                if long < SHORTEST:
                    return None
                touch[n].add(other)
    order = sorted(range(len(shapes)), key=lambda n: (round(_middle(shapes[n])[1] / 30), _middle(shapes[n])[0]))
    where = {old: new for new, old in enumerate(order)}
    return [[[round(x, 1), round(y, 1)] for x, y, _ in shapes[n]] for n in order], [sorted(where[m] for m in touch[n]) for n in order]


def _could(touch, glass, n):
    used = {glass[m] for m in touch[n]}
    return [colour for colour in (1, 2, 3, 4) if colour not in used]


def _answers(touch, glass, most, dice=None):
    """Up to this many ways of finishing it. The pane with the least choice is always next."""
    empty = [n for n in range(len(touch)) if not glass[n]]
    if not empty:
        return [glass[:]]
    n = min(empty, key=lambda n: (len(_could(touch, glass, n)), n))
    could, found = _could(touch, glass, n), []
    if dice:
        dice.shuffle(could)
    for colour in could:
        glass[n] = colour
        found += _answers(touch, glass, most - len(found), dice)
        glass[n] = 0
        if len(found) >= most:
            break
    return found


def _plain(touch, glass):
    """Whether it can be done by only ever looking for a pane that has one colour left."""
    glass = glass[:]
    while not all(glass):
        sure = [(n, _could(touch, glass, n)) for n in range(len(touch)) if not glass[n]]
        sure = [(n, could[0]) for n, could in sure if len(could) == 1]
        if not sure:
            return False
        glass[sure[0][0]] = sure[0][1]
    return True


def make(village, number):
    dice = random.Random(f"church window {village.seed} {number}")
    pairs, centre = SIZES[min(number, len(SIZES) - 1)]
    made = None
    while not made:
        made = _panes(dice, pairs, centre)
    panes, touch = made
    answer = _answers(touch, [0] * len(panes), 1, dice)[0]
    left, order = answer[:], list(range(len(panes)))
    dice.shuffle(order)
    for n in order:
        without = left[:]
        without[n] = 0
        if _plain(touch, without) if number < 2 else len(_answers(touch, without[:], 2)) == 1:
            left = without
    names = [p for p in village.living() if not (p.you or p.guest or p.visiting)]
    who = dice.choice(names)
    return dict(number=number, panes=panes, touch=touch, answer=answer, fixed=[bool(colour) for colour in left], glass=left, helped=0, broke=dice.choice(BROKE).format(name=who.first), about=dice.choice(ABOUT).format(last=who.last), day=None)


# -- putting it right ---------------------------------------------------------------
def _today(village):
    return village.today().isoformat()


def mended(village):
    """How many, and whether that is enough for a star."""
    count = village.window["mended"] if village.window else 0
    return count, count >= STAR


def is_broken(village):
    """Whether there is one to be getting on with."""
    book = village.window
    return not book or not book["now"]["day"] or book["now"]["day"] != _today(village)


def begin(village):
    """Go and look at it. After one has been mended, it's the next day before anything goes through another."""
    book = village.window
    if book and not book["now"]["day"]:
        raise ValueError("there is one that you haven’t finished")
    if not is_broken(village):
        raise ValueError("nothing else has gone through a window yet. Give it until tomorrow")
    number = book["now"]["number"] + 1 if book else 0
    village.window = dict(mended=book["mended"] if book else 0, kept=book["kept"] if book else [], now=make(village, number))
    return ""


def _open(village):
    if not village.window or village.window["now"]["day"]:
        raise ValueError("that one has been mended")
    return village.window["now"]


def put(village, number, pane, glass):
    """Put some glass in, or take it out, which is 0."""
    now = _open(village)
    if type(number) is not int or type(pane) is not int or type(glass) is not int or number != now["number"] or not 0 <= pane < len(now["panes"]) or not 0 <= glass <= 4:
        raise ValueError("it doesn’t fit")
    if now["fixed"][pane]:
        raise ValueError("that one never fell out")
    now["glass"][pane] = glass
    return _finished(village) or ""


def help_me(village):
    """The vicar has an old photograph. It takes out one that is wrong, or puts in one that is right."""
    now = _open(village)
    now["helped"] += 1
    wrong = [n for n, colour in enumerate(now["glass"]) if colour and colour != now["answer"][n]]
    if wrong:
        now["glass"][wrong[0]] = 0
        return "The vicar has found an old photograph of it, and one of yours wasn’t right. It has been taken out."
    empty = [n for n, colour in enumerate(now["glass"]) if not colour]
    n = min(empty, key=lambda n: (len(_could(now["touch"], now["glass"], n)), n))
    now["glass"][n] = now["answer"][n]
    return _finished(village) or f"The vicar has found an old photograph of it, and one of the empty ones was {GLASS[now['answer'][n]]}."


def clear(village):
    now = _open(village)
    now["glass"] = [colour if fixed else 0 for colour, fixed in zip(now["glass"], now["fixed"])]
    return "You have taken it all out again, and nobody saw."


def _finished(village):
    book, now = village.window, village.window["now"]
    if now["glass"] != now["answer"]:
        return ""
    now["day"] = _today(village)
    book["mended"] += 1
    book["kept"] = ([dict(panes=now["panes"], glass=now["glass"], about=now["about"], day=now["day"])] + book["kept"])[:MOST_KEPT]
    me = resident.you(village) if village.you else None
    name = me.first if me else "Somebody"
    lines = DONE[now["number"] % len(DONE)] if book["mended"] != STAR else LAST
    village.tell(lines.format(me=name), "village", 6 if book["mended"] == STAR else 3, [me] if me else [])
    return "That’s the last one. The sun has come out, to have a look."


def page(village):
    book = village.window
    count, star = mended(village)
    out = dict(now=None, broken=is_broken(village), mended=count, star=star, kept=[])
    if book:
        now = book["now"]
        out["now"] = {key: now[key] for key in ("number", "panes", "touch", "fixed", "glass", "helped", "broke", "about")}
        out["now"]["done"] = bool(now["day"])
        out["kept"] = book["kept"][1:] if now["day"] else book["kept"]
    return out
