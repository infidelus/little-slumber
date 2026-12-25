"""
The dry-stone wall at Far Field, which has a gap in it.

There is a heap of stones, and no cement. A stone has to sit flat on whatever is underneath
it. The heap came out of the gap in the first place, so there is always a way to get all of
it back in. The rule that every waller knows is "one on two, and two on one": the joint
between two stones ought to have a whole stone on top of it. Where the joints line up, one
above another, there is a crack running up the wall, and it is only a matter of time.

You may fill any holes with rubble. Each day's gap is another length of wall. If it was
badly made then it comes down in the night, and some sheep get out.

The heap comes from the date, so nothing is kept except for the wall. It uses dice of its
own, so that nothing else depends on it.
"""
import random

from . import almanac

DAY = 1440
WIDE, HIGH = 12, 6
CRACK = 3                      # a joint that goes up through this many courses is a crack
LENGTHS = 10                   # how much of the field there is room to wall on the map
SHAPES = [(1, 1), (2, 1), (3, 1), (4, 1), (1, 2), (2, 2), (3, 2)]          # how wide, and how high
WEDGES = 3                     # the most little ones
MOST = 26                      # stones in a heap
SOUND = 1                      # a wall will stand with this many cracks in it
LOOSE = 6                      # or this much rubble, but no more

SAID = {
    "perfect": ["Not a crack in it, and not a pebble left over. {a} walked along it twice, and then took a photograph.", "Every stone went back. {a} leaned on it, and then sat on it, and then asked what you were doing tomorrow.", "“That’ll be there when we aren’t,” said {a}, and gave it a pat."],
    "sound": ["{a} gave it a push. It didn’t move, and {a} did.", "“I’ve seen worse,” said {a}. “I’ve built worse.”", "{a} says that it will keep the sheep in, if none of them reads."],
    "poor": ["{a} looked at it for some time, and then moved the car.", "“It’s got character,” said {a}, standing well back.", "A sheep has been to look at it, and has gone to tell the others."],
}
FELL = ["The new bit of wall at Far Field came down in the night. {n} sheep have been found in the {place}, and one of them had ordered.", "There was a long rumble from Far Field in the night, and then some bleating. {n} sheep are in the churchyard, and have started on the flowers.",
        "The wall at Far Field has fallen over. {n} sheep went for a walk, and came back at breakfast time of their own accord."]
STOOD = ["The new wall at Far Field was still there this morning. The sheep are said to be disappointed.", "The wall at Far Field stood up all night. People have been out to lean on it."]


def _tiling(dice):
    """Fill the gap with stones, from the bottom up, so that no joint runs too far. Every heap is one of these, taken to pieces."""
    grid, stones, looks = [[-1] * WIDE for _ in range(HIGH)], [], 0

    def put(x, y, w, h, what):
        for j in range(y, y + h):
            for i in range(x, x + w):
                grid[j][i] = what

    def splits(x):
        """Whether the joint at one place already goes too far up."""
        run = 0
        for y in range(HIGH):
            joint = 0 < x < WIDE and grid[y][x] != grid[y][x - 1] and grid[y][x] >= 0 and grid[y][x - 1] >= 0
            run = run + 1 if joint else 0
            if run >= CRACK:
                return True
        return False

    def fill():
        """Put the next stone in, and all of the rest after it. If they won't go, take it out and try another."""
        nonlocal looks
        looks += 1
        spot = next(((x, y) for y in range(HIGH) for x in range(WIDE) if grid[y][x] < 0), None)
        if spot is None:
            return True
        if looks > 400 or len(stones) >= MOST:
            return False
        x, y = spot
        fits = [(w, h) for w, h in SHAPES if x + w <= WIDE and y + h <= HIGH and all(grid[y][x + i] < 0 for i in range(w)) and (w * h > 1 or stones.count((1, 1)) < WEDGES)]
        for w, h in sorted(fits, key=lambda s: -dice.random() ** (1 / (s[0] * s[1]))):
            put(x, y, w, h, len(stones))
            if not splits(x) and not splits(x + w):
                stones.append((w, h))
                if fill():
                    return True
                stones.pop()
            put(x, y, w, h, -1)
        return False

    while not fill():
        looks = 0                                    # that one was never going to work. Start with a different stone
    return stones


def cracks(grid):
    """Where the joints line up. Each one is [how far along, the bottom of it, how many courses]. Holes don't count as stones."""
    found = []
    for x in range(1, WIDE):
        run = 0
        for y in range(HIGH + 1):
            joint = y < HIGH and grid[y][x] != grid[y][x - 1] and grid[y][x] >= 0 and grid[y][x - 1] >= 0
            if joint:
                run += 1
            else:
                if run >= CRACK:
                    found.append([x, y - run, run])
                run = 0
    return found


def heap(village, day=None):
    """Today's stones, as [how wide, how high]. The biggest are first, because they are easier to see."""
    day = village.minute // DAY if day is None else day
    return [list(s) for s in sorted(_tiling(random.Random(f"wall {village.seed} {day}")), key=lambda s: (-s[0] * s[1], -s[0]))]


def _why_not(village):
    rise, down = almanac.sun_times(village.today())
    if not max(rise, 7 * 60) <= village.minute % DAY < down:
        return "it is too dark to be handling stones, and the sheep are asleep"
    return ""


def _book(village):
    return village.walling or dict(day=-1, layers=[], result=None, standing=0, built=0, perfect=0, fell=0)


def done(village):
    return _book(village)["day"] == village.minute // DAY


def is_open(village):
    return not done(village) and not _why_not(village)


def _judge(village):
    """Somebody comes to look. It is the farmer, if there is one."""
    grown = sorted((p for p in village.living() if village.is_adult(p) and not (p.you or p.guest or p.visiting)), key=lambda p: p.id)
    farmers = [p for p in grown if p.job in ("farmer", "farmhand")]
    return random.Random(f"wall judge {village.seed} {village.minute // DAY}").choice(farmers or grown) if grown else None


def lay(stones, layers):
    """Put the stones down in order. Returns the finished wall, or raises ValueError if it can't be done."""
    if type(layers) is not list or not layers:
        raise ValueError("there isn’t a wall there yet")
    grid, tops, used = [[-1] * WIDE for _ in range(HIGH)], [0] * WIDE, set()
    for layer in layers:
        if type(layer) is not list or len(layer) != 2 or any(type(n) is not int for n in layer):
            raise ValueError("that is not a stone")
        which, x = layer
        if not 0 <= which < len(stones) or which in used:
            raise ValueError("that stone isn’t in the heap")
        w, h = stones[which]
        if not 0 <= x <= WIDE - w or len(set(tops[x:x + w])) > 1 or tops[x] + h > HIGH:
            raise ValueError("a stone has to sit flat, and that one doesn’t")
        used.add(which)
        for i in range(x, x + w):
            for y in range(tops[i], tops[i] + h):
                grid[y][i] = which
            tops[i] += h
    return grid


def build(village, layers):
    """Stand back. Any holes are filled with rubble, and somebody comes and looks at it."""
    why = _why_not(village)
    if done(village):
        raise ValueError("you have done today’s, and your hands hurt")
    if why:
        raise ValueError(why)
    stones = heap(village)
    grid = lay(stones, layers)
    rubble = sum(row.count(-1) for row in grid)
    if rubble > WIDE * HIGH // 2:
        raise ValueError("that is mostly a gap. Put some more of it back first")
    split = len(cracks(grid))
    how = "perfect" if not split and not rubble else "sound" if split <= SOUND and rubble <= LOOSE else "poor"
    judge = _judge(village)
    said = random.Random(f"wall said {village.seed} {village.minute // DAY}").choice(SAID[how]).format(a=judge.first if judge else "Somebody")
    book = _book(village)
    village.walling = dict(book, day=village.minute // DAY, layers=layers, result=dict(how=how, cracks=split, rubble=rubble, said=said, judge=judge.id if judge else ""),
                           standing=book["standing"] + 1, built=book["built"] + 1, perfect=book["perfect"] + (how == "perfect"))
    return dict(said=said)


def new_day(village):
    """The morning after. A wall that was badly made is not there any more."""
    book = village.walling
    if not book or book["day"] != village.minute // DAY - 1 or not book["result"]:
        return
    dice = random.Random(f"wall night {village.seed} {book['day']}")
    if book["result"]["how"] == "poor":
        book["standing"] -= 1
        book["fell"] += 1
        village.tell(dice.choice(FELL).format(n=dice.choice(["Three", "Four", "Seven", "Eleven"]), place="pub"), "village", 5)
    elif book["built"] - book["fell"] in (1, 5, 10) or dice.random() < 0.2:
        village.tell(dice.choice(STOOD), "village", 3)


def on_the_map(village):
    """How many lengths of it are standing."""
    return min(LENGTHS, _book(village)["standing"])


def page(village):
    book, stones, over = _book(village), heap(village), done(village)
    found = dict(wide=WIDE, high=HIGH, crack=CRACK, stones=stones, done=over, why="" if over else _why_not(village), sound=SOUND, loose=LOOSE, **{k: book[k] for k in ("standing", "built", "perfect", "fell")})
    if over:
        judge = village.people.get(book["result"]["judge"])
        found.update(layers=book["layers"], result={k: book["result"][k] for k in ("how", "cracks", "rubble", "said")}, judge=dict(id=judge.id, name=judge.name) if judge else None)
    return found
