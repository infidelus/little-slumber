"""The napkins. Somebody folds them for every supper, and won't tell anybody how it's done.

A napkin is a square, four across and four down, red on the front and cream on the back. Every fold goes along a line of the squares, or corner to
corner across them, and everything on one side of it is turned over on top of the rest. That means a napkin can be kept as small triangles, four to a
square, with a pile of cloth on each one, and a fold never cuts a triangle in half. The browser does the same sums (see web/napkins.js), so that it can
show you a fold before you've made it, and this checks them.

A line is a letter and a number: x3 is upright, y3 is level, s3 is every point where across and down add up to 3, and d3 is every point where across is
3 more than down. The + or - says which side of it gets folded over. Positions are counted in sixths of a square, so that they're all whole numbers.
"""
import random

SIZE, MOST = 4, 9                                   # squares across, and as many folds as anybody would want
STAR = 12                                           # as many of these as get a gold star

# What it's called, how to do it in as few folds as there can be, and what somebody says about it. Only add to the end.
SHAPES = {
    "corner": ("The corner turned down", "s2-", "So that you know which page you’d got up to."),
    "halfpint": ("The half pint", "s2+ x0+", "It’s either half full or half empty, and we’ve had words about that."),
    "bowtie": ("The bow tie", "s2- s6+", "I’ve worn it. Nobody noticed until the soup."),
    "doorstep": ("The doorstep", "x1- y1-", "It’s named after the sandwiches."),
    "staircase": ("The staircase", "s1+ s0- s1-", "It goes up on the left, or down on the right. It depends where you’re sitting."),
    "pincushion": ("The pincushion", "s1- s7+ d-3-", "There’s one corner that doesn’t match. That’s where you hold it."),
    "sash": ("The sash", "s1- s3- s4-", "It makes the table look as if it’s won something."),
    "kite": ("The kite", "s2+ d-2+ s-2-", "It won’t fly. People have tried, and it was during the speeches."),
    "pocket": ("The pocket", "s2+ d0+ y0+", "You can put a bread roll in it, for later."),
    "bunting": ("The bunting", "s3- d-1- x3-", "You want about forty of those, and some string."),
    "bowl": ("The soup bowl", "x1+ s-1- d-5+", "It won’t hold soup. That’s been settled."),
    "cracker": ("The cracker", "s1- s5+ s3-", "It doesn’t bang, so I shout."),
    "swallow": ("The swallow", "d-3+ d-6- x0- y4-", "They come back every year. So does this one."),
    "bookmark": ("The bookmark", "s4- x3- d0- s6+", "It’s still in the hymn book, and it’s got gravy on it."),
    "pencil": ("The pencil", "s6+ x2- d-1+ y4-", "Somebody tried to sharpen it."),
    "lighthouse": ("The lighthouse", "s5- y3- d-2+ x2-", "It’s so that you can find your way back from the bar."),
    "window": ("The window", "d3- d4+ x4+ y0-", "Four panes. One of them always wants cleaning."),
    "flag": ("The flag of nowhere", "s1+ y0- d-1- y0+", "We looked it up, and nobody’s using it."),
    "windmill": ("The windmill", "d-2+ s2- s6- d-6+", "It goes round if you blow on it. Not at the table, though."),
    "bun": ("The hot cross bun", "s1- s7+ d-3- d3+", "For Good Friday. We had them out all year, because nobody could undo them."),
    "envelope": ("The envelope", "s1- d3+ y1- y3+", "I put a stamp on one once, and it got there."),
    "wasp": ("The wasp", "s3+ d-1+ y3+ y1+", "That’s for the jam table. It keeps people away."),
    "plate": ("The spare plate", "s1- s7+ d-3- d3-", "It’s for when there are more people than plates."),
    "lantern": ("The lantern", "s2- d-2- d1- s5+", "It looks very well by candlelight, and you mustn’t put it anywhere near one."),
}
# What somebody thinks you've made, if it isn't any of those. It depends on what they're always thinking about.
LOOKS_LIKE = {
    "vegetables": ("a marrow, after a slug’s been at it", "a cold frame"),
    "fishing": ("a perch. Seen from the front", "the one that got away"),
    "birdwatching": ("a lapwing, facing the other way", "a nest box, from a wren’s point of view"),
    "bell-ringing": ("a bell that somebody has sat on", "the tower, in a wind"),
    "darts": ("a flight. Off a very big dart", "double top, folded over"),
    "painting": ("one of my early ones", "the pond. It’s the light on it"),
    "knitting": ("the start of a sleeve", "a mitten for somebody with corners"),
    "baking": ("a turnover. You could fill that", "a sponge that has sunk on one side"),
    "model trains": ("a signal box, from above", "the roof at Paddington"),
    "metal detecting": ("a bit of a plough", "a brooch. Saxon. Or a ring-pull"),
    "poetry": ("the feeling of a Sunday", "a sonnet, with the last two lines tucked under"),
    "cribbage": ("a fifteen-two", "somebody’s hand. I’m not supposed to have seen it"),
}


def flat():
    """A napkin that nobody has touched. It's a pile of cloth for each triangle, with the top one last, and 0 is the front."""
    return {(6 * i + 3 + a, 6 * j + 3 + b): (0,) for i in range(SIZE) for j in range(SIZE) for a, b in ((2, 0), (-2, 0), (0, 2), (0, -2))}


def _past(line, k, x, y):
    return dict(x=x, y=y, s=x + y, d=x - y)[line] - 6 * k


def _over(line, k, x, y):
    return dict(x=(12 * k - x, y), y=(x, 12 * k - y), s=(6 * k - y, 6 * k - x), d=(y + 6 * k, x - 6 * k))[line]


def fold(cloth, line, k, side):
    """Turn one side of it over on top of the other, or None if it's all on the same side to start with."""
    moving = {at: pile for at, pile in cloth.items() if _past(line, k, *at) * side > 0}
    if not moving or len(moving) == len(cloth):
        return None
    after = {at: pile for at, pile in cloth.items() if at not in moving}
    for at, pile in moving.items():
        there = _over(line, k, *at)
        after[there] = after.get(there, ()) + tuple(1 - face for face in reversed(pile))
    return after


def _tidy(cells):
    left, top = min(x for x, _, _ in cells) // 6 * 6, min(y for _, y, _ in cells) // 6 * 6
    return sorted([x - left, y - top, face] for x, y, face in cells)


def picture(cloth):
    """What it looks like from above, which is the same whichever way round you put it on the table."""
    cells, ways = [(x, y, pile[-1]) for (x, y), pile in cloth.items()], []
    for _ in range(4):
        ways.append(_tidy(cells))
        cells = [(-y, x, face) for x, y, face in cells]
    return min(ways)


def steps(text):
    return [[step[0], int(step[1:-1]), 1 if step[-1] == "+" else -1] for step in text.split()]


def folded(folds):
    cloth = flat()
    for line, k, side in folds:
        cloth = fold(cloth, line, k, side)
        if cloth is None:
            raise ValueError("there’s nothing there to fold")
    return cloth


PICTURES = {key: picture(folded(steps(how))) for key, (_, how, _) in SHAPES.items()}


def _asked(folds):
    if type(folds) is not list or len(folds) > MOST:
        raise ValueError("that’s too many folds")
    for one in folds:
        if type(one) is not list or len(one) != 3 or one[0] not in ("x", "y", "s", "d") or type(one[1]) is not int or abs(one[1]) > 99 or type(one[2]) is not int or one[2] not in (1, -1):
            raise ValueError("it doesn’t fold like that")
    return folded(folds)


def _book(village):
    book = dict(dict(done={}, told=False), **(village.napkins or {}))
    return dict(book, done=dict(book["done"]))


def _grown(village):
    return [p for p in sorted(village.living(), key=lambda p: int(p.id[1:])) if village.is_adult(p) and not (p.you or p.guest or p.visiting)]


def folder(village):
    """Whoever does them for the suppers. It's somebody tidy, if there is anybody."""
    folk = _grown(village)
    return next((p for p in folk if "tidy" in p.traits), folk[0] if folk else None)


def _which(which):
    if type(which) is not str or which not in SHAPES:
        raise ValueError("nobody knows that one")
    return SHAPES[which]


def finish(village, which, folds):
    name, how, says = _which(which)
    if picture(_asked(folds)) != PICTURES[which]:
        raise ValueError("that isn’t quite it")
    book, first = _book(village), not _book(village)["done"].get(which)
    book["done"][which] = min(len(folds), book["done"].get(which, MOST))
    everything = len(book["done"]) == len(SHAPES) and not book["told"]
    who = folder(village)
    if everything:
        book["told"] = True
        if village.you and who:
            from . import resident
            me = resident.you(village)
            village.tell(f"{me.name} can fold a napkin {len(SHAPES)} different ways, and {who.name} would like to know who’s been talking.", "village", 3, [me, who])
    village.napkins = book
    return dict(says=says, who=random.Random(f"napkin {village.seed} {which}").choice(_grown(village)).id if _grown(village) else "", first=first)


def show(which, n):
    """The first few folds of it, for anybody who's stuck."""
    how = steps(_which(which)[1])
    if type(n) is not int or not 1 <= n <= len(how):
        raise ValueError("that’s all of them")
    return dict(folds=how[:n])


def look(village, folds):
    """Hold up one of your own, and somebody will tell you what it is."""
    seen, folk = picture(_asked(folds)), _grown(village)
    if not folds:
        raise ValueError("you haven’t folded it yet")
    if not folk:
        raise ValueError("there’s nobody here to ask")
    dice = random.Random(f"held up {village.seed} {seen}")
    who = dice.choice([p for p in folk if p.hobby in LOOKS_LIKE] or folk)
    known = next((key for key in SHAPES if PICTURES[key] == seen), "")
    if known:
        says = f"That’s {SHAPES[known][0][0].lower()}{SHAPES[known][0][1:]}."
    elif len(seen) <= 6:
        says = "Is there a napkin in there?"
    else:
        says = f"It’s {dice.choice(LOOKS_LIKE.get(who.hobby, ('a napkin',)))}."
    return dict(says=says, who=who.id, known=known)


def page(village):
    book, who = _book(village), folder(village)
    return dict(who=who.id if who else "", star=len(book["done"]) >= STAR, need=STAR, most=MOST,
                shapes=[dict(key=key, name=name, best=len(how.split()), done=book["done"].get(key, 0), picture=PICTURES[key]) for key, (name, how, _) in SHAPES.items()])


def tally(village):
    done = len(_book(village)["done"])
    return done, done >= STAR
