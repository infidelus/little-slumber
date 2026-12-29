"""
The patchwork quilt, which is on a frame in the village hall.

It is sudoku, with nine sorts of cloth in place of the numbers: every row, every column and
every block has one of each. Anybody can print the answer to one of those. The person on the
other side of the frame does something more useful, which is to look at what you've done so
far, find the next patch that can be worked out, and tell you why.

So the same reasoning does two jobs. It gives the advice, and it makes the quilts: patches
are taken out for as long as somebody using nothing but that reasoning could put them all
back. Nothing ever has to be guessed, and there is only ever one answer.

A quilt is a list of numbers, a row at a time, with 0 for a gap. What a patch could still be
is kept as a number too, with one bit for each sort of cloth. It uses dice of its own.
"""
import random
from functools import lru_cache

from . import resident

DAY = 1440
CLOTHS = ["spots", "stripes", "stars", "hearts", "leaves", "zigzags", "moons", "ducks", "buttons"]           # quilt.js draws them, in this order
# What it's called, how many each way, how wide and how tall a block is, how many patches are left in at least, and whether it takes any cunning.
SORTS = [("a cushion", 6, 3, 2, 14, False), ("a quilt for a cot", 9, 3, 3, 40, False), ("a quilt for a bed", 9, 3, 3, 30, False), ("a quilt for somebody fussy", 9, 3, 3, 24, True)]
KEPT, QUIET = 12, 5                                  # how many are remembered, and how many days before anybody mentions it again
GIVEN = ["{first} says that it’s far too good to use, and has got into it.", "{first} went very quiet, and then asked which bit was the hardest.", "{first} has found the ducks already.",
         "{first} says that nobody has ever made them anything, apart from a mistake.", "{first} has put it on the bed, stood back, and gone to fetch somebody to look at it."]
CHILD = ["{first} is a ghost in it.", "{first} has made a tent out of it, and you aren’t allowed in.", "{first} says that the ducks are called Gary. All of them."]
HOT = ["{first} says that it’ll be lovely in the winter, and is holding it at arm’s length.", "{first} is wearing it anyway. It’s the warmest day of the week."]
YOURS = ["You’ve put it where you can see it. You’ve gone out of the room twice, so that you could come back in and look at it.", "You’ve put it where you can see it. It took {n} patches, and you could tell anybody which was the last."]
NEWS = ["{me} has made {what}, and {name} has got it. No two patches in a row are the same, and people have checked.", "{name} has been given {what} by {me}, and has been seen showing it to the milk float."]


# -- how it is laid out ----------------------------------------------------------------
@lru_cache(maxsize=None)
def lines(n, wide, tall):
    """Everything that has to have one of each: (what it is, which one, the places in it)."""
    found = [("row", y, tuple(y * n + x for x in range(n))) for y in range(n)] + [("column", x, tuple(y * n + x for y in range(n))) for x in range(n)]
    for b in range(n):
        left, top = b % (n // wide) * wide, b // (n // wide) * tall
        found.append(("block", b, tuple((top + y) * n + left + x for y in range(tall) for x in range(wide))))
    return tuple(found)


@lru_cache(maxsize=None)
def beside(n, wide, tall):
    """For each place, all of the others that it can't match."""
    every = [set() for _ in range(n * n)]
    for _, _, places in lines(n, wide, tall):
        for place in places:
            every[place].update(places)
    return tuple(tuple(sorted(others - {place})) for place, others in enumerate(every))


def _which(bits):
    return bits.bit_length()


def could_be(grid, shape):
    """What each gap could be, going by nothing except what's in line with it."""
    n, everything = shape[0], (1 << shape[0]) - 1
    left = []
    for place, others in enumerate(beside(*shape)):
        bits = 0 if grid[place] else everything
        if bits:
            for other in others:
                if grid[other]:
                    bits &= ~(1 << grid[other] - 1)
        left.append(bits)
    return left


# -- the reasoning -----------------------------------------------------------------------
def _plain(grid, left, shape):
    """Every patch that can be worked out just by looking: (place, cloth, why, which line)."""
    for number, (_, _, places) in enumerate(lines(*shape)):
        once = twice = 0
        for place in places:
            twice |= once & left[place]
            once |= left[place]
        once &= ~twice
        if once:
            for place in places:
                if left[place] & once:
                    bits = left[place] & once
                    yield place, _which(bits & -bits), "only place", number
    for place, bits in enumerate(left):
        if bits and not bits & (bits - 1):
            yield place, _which(bits), "only cloth", None


def _cunning(left, shape):
    """Things that rule something out without saying where anything goes: (why, one line, another, cloths, what is left afterwards)."""
    every, n = lines(*shape), shape[0]
    for a, (kind, _, places) in enumerate(every):
        for cloth in range(1, n + 1):
            bit = 1 << cloth - 1
            spots = [p for p in places if left[p] & bit]
            if len(spots) < 2:
                continue
            for b, (other, _, rest) in enumerate(every):
                if b != a and "block" in (kind, other) and kind != other and all(p in rest for p in spots):
                    gone = [p for p in rest if left[p] & bit and p not in spots]
                    if gone:
                        after = list(left)
                        for p in gone:
                            after[p] &= ~bit
                        yield "lined up", a, b, (cloth,), after
    for a, (_, _, places) in enumerate(every):
        pairs = [p for p in places if bin(left[p]).count("1") == 2]
        for i, p in enumerate(pairs):
            for q in pairs[i + 1:]:
                if left[p] == left[q]:
                    gone = [r for r in places if r not in (p, q) and left[r] & left[p]]
                    if gone:
                        after = list(left)
                        for r in gone:
                            after[r] &= ~left[p]
                        yield "a pair", a, a, (_which(left[p] & -left[p]), _which(left[p])), after


def next_patch(grid, shape, cunning=True):
    """The next one that can be worked out, and how: (place, cloth, why, which line, and the cunning bit, if there is one)."""
    left = could_be(grid, shape)
    for found in _plain(grid, left, shape):
        return (*found, None)
    if cunning:
        for why, a, b, cloths, after in _cunning(left, shape):
            for found in _plain(grid, after, shape):
                return (*found, (why, a, b, cloths))
    return None


def finish_off(grid, shape, cunning=True):
    """The whole of it, worked out, and how many times it took any cunning. Gives nothing if it can't be done."""
    grid, hard, others = list(grid), 0, beside(*shape)
    while 0 in grid:
        left, moved = could_be(grid, shape), False
        for place, cloth, _, _ in _plain(grid, left, shape):
            if not grid[place]:
                if any(grid[o] == cloth for o in others[place]):
                    return None
                grid[place], moved = cloth, True
        if not moved:
            found = next_patch(grid, shape, cunning)
            if not found:
                return None
            grid[found[0]], hard = found[1], hard + 1
    return grid, hard


# -- making one ----------------------------------------------------------------------------
def _whole(dice, n, wide, tall):
    """One with nothing missing. It starts off neat, and then everything that can be swapped is swapped."""
    def shuffled(size):                                                          # keeps each band of rows or columns together
        bands = [[b * size + i for i in range(size)] for b in range(n // size)]
        for band in bands:
            dice.shuffle(band)
        dice.shuffle(bands)
        return [line for band in bands for line in band]

    cloths = dice.sample(range(1, n + 1), n)
    rows, columns = shuffled(tall), shuffled(wide)
    return [cloths[(wide * (y % tall) + y // tall + x) % n] for y in rows for x in columns]


def make(dice, sort):
    """One to do: (what's there already, the answer). The same dice always make the same one."""
    _, n, wide, tall, least, cunning = SORTS[sort]
    shape, best = (n, wide, tall), None
    for _ in range(20 if cunning else 1):
        answer = _whole(dice, *shape)
        grid, places = list(answer), list(range((n * n + 1) // 2))
        dice.shuffle(places)
        for place in places:                                                     # two at a time, opposite each other, because it looks better
            two = {place, n * n - 1 - place}
            if n * n - grid.count(0) - len(two) < least:
                continue
            for p in two:
                grid[p] = 0
            if not finish_off(grid, shape, cunning):
                for p in two:
                    grid[p] = answer[p]
        hard = finish_off(grid, shape, cunning)[1]
        if not best or hard > best[0]:
            best = (hard, grid, answer)
        if hard >= 2:
            break
    return best[1], best[2]


# -- in the hall -----------------------------------------------------------------------------
def current(village):
    return village.quilts["game"] if village.quilts else None


def tally(village):
    """How many you've finished, and whether there has been one of every sort."""
    counts = village.quilts["counts"] if village.quilts else [0]
    return sum(counts), len(counts) == len(SORTS) and all(counts)


def helper(village):
    """Whoever is on the other side of the frame. It is somebody else every few days."""
    people = [p for p in village.living() if village.is_adult(p) and not p.guest and not p.you and not p.visiting]
    return random.Random(f"quilt helper {village.seed} {village.minute // DAY // 4}").choice(people) if people else None


def _shape(game):
    return SORTS[game["sort"]][1:4]


def _sewing(village):
    game = current(village)
    if not game:
        raise ValueError("there’s nothing on the frame")
    if game["done"]:
        raise ValueError("it’s finished, and somebody ought to have it")
    return game


def start(village, sort):
    if type(sort) is not int or not 0 <= sort < len(SORTS):
        raise ValueError("nobody knows how to make one of those")
    if current(village) and current(village)["done"]:
        raise ValueError("somebody ought to have the last one first")
    if not village.quilts:
        village.quilts = dict(number=0, counts=[0] * len(SORTS), made=[], told=-99, game=None)
    record = village.quilts
    record["number"] += 1
    given, answer = make(random.Random(f"quilt {village.seed} {record['number']} {sort}"), sort)
    record["game"] = dict(number=record["number"], sort=sort, given=given, now=list(given), pins=[0] * len(given), answer=answer, asked=0, done=False)
    return dict(said="")


def sew(village, number, now, pins):
    """What the browser says that it looks like. It isn't believed about the patches that were there to begin with."""
    game = _sewing(village)
    n, size = _shape(game)[0], len(game["given"])
    if type(number) is not int or number != game["number"]:
        raise ValueError("that was a different quilt")
    if not (isinstance(now, list) and isinstance(pins, list) and len(now) == len(pins) == size and all(type(c) is int and 0 <= c <= n for c in now)
            and all(type(p) is int and 0 <= p < 1 << n for p in pins)) or any(g and g != c for g, c in zip(game["given"], now)):
        raise ValueError("it has come undone")
    game["now"], game["pins"] = now, [0 if c else p for c, p in zip(now, pins)]
    if now != game["answer"]:
        return dict(said="", done=False)
    game["done"] = True
    village.quilts["counts"][game["sort"]] += 1
    who = helper(village)
    alone = "" if not who else f" {who.first} never had to say a word." if not game["asked"] else f" {who.first} is saying “we”."
    return dict(said=f"That’s the last patch. It’s {SORTS[game['sort']][0]}, and there’s nothing wrong with it.{alone}", done=True)


def _called(shape, line):
    kind, which, _ = lines(*shape)[line]
    return f"{kind} {which + 1}" if kind != "block" else "that block"


def ask(village):
    """What to do next, and why. It points at things, and doesn't put anything in."""
    game = _sewing(village)
    shape, now, who = _shape(game), game["now"], helper(village)
    if not who:
        raise ValueError("there’s nobody here to ask")
    n = shape[0]
    game["asked"] += 1
    wrong = next((p for p, (c, a) in enumerate(zip(now, game["answer"])) if c and c != a), None)
    if wrong is not None:
        return dict(said=f"{who.first} looks at it for a long time. “I think the {CLOTHS[now[wrong] - 1]} in row {wrong // n + 1}, column {wrong % n + 1} will have to come out again.”", place=wrong, cloth=0, lines=[])
    place, cloth, why, line, cunning = next_patch(now, shape)
    what, row, column = CLOTHS[cloth - 1], place // n + 1, place % n + 1
    said, shown = "", []
    if cunning:
        how, a, b, cloths = cunning
        shown = sorted({a, b})
        if how == "lined up":
            one, other, thing = _called(shape, a), _called(shape, b), CLOTHS[cloths[0] - 1]
            said = f"In {one}, the {thing} have to go somewhere that’s also in {other}. So they can’t be anywhere else in {other}. "
        else:
            said = f"Two of the gaps in {_called(shape, a)} have to be {CLOTHS[cloths[0] - 1]} and {CLOTHS[cloths[1] - 1]}, one way round or the other. So nothing else in there can be. "
    if why == "only place":
        shown.append(line)
        said += f"{'Now look' if cunning else 'Look'} at {_called(shape, line)}. There’s only one place left in it for the {what}, and that’s row {row}, column {column}."
    else:
        said += f"{'Now look' if cunning else 'Look'} at row {row}, column {column}. It can’t be anything but {what}."
    return dict(said=f"“{said}”", place=place, cloth=cloth, lines=[p for l in dict.fromkeys(shown) for p in lines(*shape)[l][2]])


def give(village, who):
    game, person = current(village), village.people.get(who) if type(who) is str else None
    if not game or not game["done"]:
        raise ValueError("it isn’t finished yet")
    if not person or not person.alive or person.guest or person.visiting:
        raise ValueError("they aren’t here to give it to")
    record, today, day = village.quilts, village.today(), village.minute // DAY
    what = SORTS[game["sort"]][0].split(" for ")[0]
    dice = random.Random(f"quilt given {village.seed} {game['number']}")
    lines_ = CHILD if person.age(today) < 11 else HOT if today.month in (6, 7, 8) and "quilt" in what else GIVEN
    if not person.you:
        resident.noticed(village, person, 9, f"{{me}} made them {what}, by hand")
    person.mood = min(100, person.mood + 8)
    record["made"].append(dict(sort=game["sort"], answer=game["answer"], who=person.id, name=person.name, on=today.isoformat()))
    del record["made"][:-KEPT]
    record["game"] = None
    if person.you:
        return dict(said=dice.choice(YOURS).format(n=len(game["given"])))
    if day - record["told"] >= QUIET:
        record["told"], me = day, resident.you(village) if village.you else None
        village.tell(dice.choice(NEWS).format(me=me.name if me else "A visitor", what=what, name=person.name), "village", 4, [p for p in (me, person) if p])
    return dict(said=dice.choice(lines_).format(first=person.first))


def on_show(village):
    """What's to be seen in whose house: the newest quilt there, and the newest cushion."""
    out = {}
    for one in village.quilts["made"][::-1] if village.quilts else []:
        person = village.people.get(one["who"])
        if person and person.alive and person.home:
            here, sort = out.setdefault(person.home, {}), "cushion" if SORTS[one["sort"]][1] == 6 else "quilt"
            here.setdefault(sort, "".join(map(str, one["answer"])))
    return out


def _house(village, who):
    """Where to look for it, if they still live here."""
    person = village.people.get(who)
    return person.home if person and person.alive and person.home else None


def put_away(village):
    """It goes back in the cupboard, half done, and that's the last that anybody sees of it."""
    _sewing(village)
    village.quilts["game"] = None
    return dict(said="It’s gone in the cupboard, with all of the others that nobody finished.")


def page(village):
    game, who = current(village), helper(village)
    many, star = tally(village)
    counts = village.quilts["counts"] if village.quilts else [0] * len(SORTS)
    shown = None
    if game:
        n, wide, tall = _shape(game)
        shown = dict(number=game["number"], what=SORTS[game["sort"]][0], n=n, wide=wide, tall=tall, given=game["given"], now=game["now"], pins=game["pins"], done=game["done"],
                     people=[dict(id=p.id, name="You could keep it" if p.you else p.name) for p in sorted(village.living(), key=lambda p: (not p.you, p.name)) if not p.guest and not p.visiting] if game["done"] else [])
    return dict(sorts=[dict(name=s[0], n=s[1], gaps=s[1] ** 2 - s[4], made=c) for s, c in zip(SORTS, counts)], cloths=CLOTHS, game=shown, many=many, star=star,
                helper=dict(id=who.id, name=who.name, first=who.first) if who else None,
                made=[dict(what=SORTS[m["sort"]][0], shape=SORTS[m["sort"]][1:4], cloth=m["answer"], who=dict(id=m["who"], name=m["name"]), house=_house(village, m["who"])) for m in (village.quilts["made"][::-1] if village.quilts else [])])
