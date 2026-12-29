"""
The clockmender's bench.

People bring in clocks that have stopped, because the cogs have come off. Something turns the first cog, at a speed that
it says, and there's a hand that has to go round at another. There's a box of cogs, and there are pegs to put them on.

A cog with twice as many teeth goes round half as fast, and two cogs that touch go round opposite ways. If there are two
cogs on one peg, one behind the other, they go round together. That's all that there is to it, and it's all true.

How big a cog is depends on how many teeth it's got, so whether two of them touch depends on how far apart the pegs are.
It's all worked out here, in fractions, and web/clocks.js only draws it.
"""
import collections
import random
from fractions import Fraction

from . import words

WIDE, HIGH = 130, 92                 # the size of the brass plate. A cog is as far across as it has teeth


LETTERS = "ABCDE"
MANY = {"the dancers"}
TOUCHING = 1                         # how far out two cogs can be, and still turn each other

# "name" is the clock, "pegs" is where the pegs are, "on" is what's stuck on already, and "answer" is what's missing. A space
# is (the number of the peg, 0 for the back or 1 for the front). "spare" is any other spaces, which are only there to annoy you.
# "drive" is how many times the first cog goes round in a minute, and "want" is what has to go round, how fast, and what it is.
# Anything going round backwards is less than nothing.
LEVELS = [
    dict(name="The egg timer", pegs=[(85, 28), (61, 49)], on={(0, 0): 16}, answer={(1, 0): 48}, box=[15, 28, 48],
         drive=-Fraction(1, 5), want={1: (Fraction(1, 15), "the hand")},
         tale="It’s from the pub kitchen. The hand should go round once in fifteen minutes. There hasn’t been a soft egg since Easter.",
         well="It goes round in exactly fifteen minutes, and then it rings, which nobody was ready for."),
    dict(name="The alarm clock", pegs=[(90, 57), (60, 61), (66, 21)], on={(0, 0): 10}, answer={(1, 0): 50, (2, 0): 30}, box=[30, 36, 48, 50],
         drive=Fraction(1, 20), want={2: (Fraction(1, 60), "the minute hand")},
         tale="It was thrown at a cat. The cat’s all right. This is only the part that turns the minute hand.",
         well="It’s keeping time again. The cat has been told."),
    dict(name="The clock from the bus shelter", pegs=[(109, 35), (83, 35), (39, 30), (48, 65), (96, 80)], on={(0, 0): 12}, answer={(1, 0): 40, (2, 0): 48, (3, 0): 24},
         spare=[(4, 0)], box=[18, 24, 28, 40, 40, 48], drive=-Fraction(1, 30), want={3: (Fraction(1, 60), "the minute hand")},
         tale="It stopped at ten to four, eleven years ago, and people have been running for the bus ever since.",
         well="It’s right. Now everybody can see exactly how late the bus is."),
    dict(name="The clock off the mantelpiece", pegs=[(69, 67), (58, 44), (75, 32)], on={(0, 0): 15}, answer={(1, 0): 36, (1, 1): 12, (2, 1): 30}, box=[12, 20, 24, 30, 36, 40],
         drive=Fraction(1, 10), want={2: (Fraction(1, 60), "the minute hand")},
         tale="It was a wedding present, and it’s lasted a good deal longer than the toaster. One of the pegs is long enough for two cogs.",
         well="It’s ticking, and it’s straight back on the mantelpiece, with the bills behind it."),
    dict(name="The church clock", pegs=[(51, 35), (81, 40), (74, 69)], on={(2, 1): 20}, answer={(0, 0): 45, (1, 0): 15, (1, 1): 40}, box=[15, 15, 18, 25, 40, 45],
         drive=Fraction(1, 360), want={2: (Fraction(1, 60), "the minute hand")},
         tale="The weight only turns the first peg once in six hours, so this one has to be made to go faster.",
         well="The church clock’s right, for the first time since the vicar before last. Several people have found out that they’re late."),
    dict(name="The grandfather clock", pegs=[(41, 29), (64, 33), (75, 57)], on={(0, 0): 10}, answer={(1, 0): 36, (1, 1): 12, (2, 1): 40}, box=[10, 12, 25, 28, 36, 40, 48],
         drive=Fraction(1, 60), want={2: (Fraction(1, 720), "the hour hand")},
         tale="The minute hand’s perfect. It’s the hour hand that’s gone, and it has to go round once for every twelve times that the other one does.",
         well="It’s got both of its hands again, and it struck eleven, which was about right."),
    dict(name="The barber’s clock", pegs=[(59, 64), (66, 40), (41, 28), (85, 60)], on={(0, 0): 10}, answer={(1, 0): 40, (2, 0): 15, (1, 1): 32, (3, 1): 24}, box=[15, 15, 24, 24, 30, 32, 40, 48],
         drive=-Fraction(1, 20), want={2: (-Fraction(1, 30), "the little pair of scissors"), 3: (-Fraction(1, 60), "the minute hand")},
         tale="It goes backwards. It’s meant to, so that you could tell the time in the mirror while you were having your hair cut. The scissors go round twice as fast as the minute hand does.",
         well="It’s going backwards beautifully. Do look at it in a mirror."),
    dict(name="The cuckoo clock", pegs=[(115, 63), (90, 56), (57, 60), (33, 39), (58, 24)], on={(0, 0): 12}, answer={(1, 0): 40, (1, 1): 30, (2, 1): 36, (2, 0): 16, (3, 0): 48}, spare=[(4, 0)],
         box=[10, 15, 16, 30, 36, 36, 40, 45, 48], drive=-Fraction(1, 5), want={3: (Fraction(1, 60), "the minute hand")},
         tale="It came back from a holiday, and it’s never been the same. The cuckoo is in a drawer, for its own safety.",
         well="The minute hand’s right, and the cuckoo came out, looked at everybody, and went back in."),
    dict(name="The clock with the dancers", pegs=[(91, 54), (67, 44), (34, 34), (31, 58)], on={(0, 0): 40}, answer={(1, 0): 12, (1, 1): 48, (2, 1): 20, (2, 0): 32, (3, 0): 16},
         box=[12, 16, 18, 20, 30, 32, 32, 48, 48], drive=Fraction(1, 480), want={2: (Fraction(1, 60), "the minute hand"), 3: (-Fraction(1, 30), "the dancers")},
         tale="There are two little people on the front, who go round and round, twice an hour. They go the opposite way to the minute hand, or they bump into it.",
         well="The dancers are off, and they’ve got eleven years to catch up on."),
    dict(name="The big one", pegs=[(99, 26), (97, 50), (69, 40), (38, 53)], on={(0, 0): 12}, answer={(1, 0): 36, (1, 1): 10, (2, 1): 50, (2, 0): 20, (3, 0): 48}, box=[10, 16, 18, 20, 28, 32, 36, 48, 50],
         drive=-Fraction(1, 20), want={1: (Fraction(1, 60), "the minute hand"), 3: (Fraction(1, 720), "the hour hand")},
         tale="It was the old clockmender’s own, and it’s got both hands to do at once. There’s a note inside it that says “Good luck”.",
         well="Both of the hands are right. There’s another note, behind where the last cog went, that says “I knew you would”."),
]


def _gap(a, b):
    return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** .5


def _meet(one, two, gap):
    """Whether two cogs that far apart touch properly, or not at all, or won't both go on."""
    spare = 2 * gap - one - two
    return "touch" if abs(spare) <= TOUCHING else "apart" if spare > TOUCHING else "jam"


def room(pegs, on, slot, teeth):
    """What stops a cog going there, if anything does: another cog, or a peg."""
    here = pegs[slot[0]]
    for k, other in enumerate(pegs):
        if k != slot[0]:
            gap = _gap(here, other)
            if gap < teeth / 2 + 2:
                return "peg"
            there = on.get((k, slot[1]))
            if there and _meet(teeth, there, gap) == "jam":
                return "cog"
    return ""


def turn(pegs, on, drive):
    """How fast every peg goes round: {peg: turns in a minute, and it's less than nothing if it's going backwards}. None if it's stuck."""
    speeds, todo = {0: drive}, [0]
    while todo:
        k = todo.pop()
        for (at, layer), teeth in on.items():
            if at != k:
                continue
            for (other, level), theirs in on.items():
                if other == k or level != layer or _meet(teeth, theirs, _gap(pegs[k], pegs[other])) != "touch":
                    continue
                speed = -speeds[k] * teeth / theirs
                if other not in speeds:
                    speeds[other] = speed
                    todo.append(other)
                elif speeds[other] != speed:
                    return None
    return speeds


# ---- the bench -------------------------------------------------------------------------------------------------------------------

def _book(village):
    return dict(dict(done=[], at=None, boards={}), **(village.clocks or {}))


def _level(book):
    if book["at"] is None:
        raise ValueError("you’ll have to choose a clock first")
    return book["at"]


def _open(book, n):
    """They're done in order, but there are always three on the bench, in case one of them is annoying you."""
    return n in book["done"] or n in [k for k in range(len(LEVELS)) if k not in book["done"]][:3]


def _owner(village, n):
    """Whose clock it is. It's always the same person, for as long as they live here."""
    people = [p for p in village.living() if village.is_adult(p) and not (p.guest or p.visiting or p.you)]
    return min(people, key=lambda p: random.Random(f"clocks {village.seed} {n} {p.id}").random()) if people else None


def spaces(n):
    """Where you're allowed to put a cog, on that clock."""
    return sorted([*LEVELS[n]["answer"], *LEVELS[n].get("spare", ())])


def _key(slot):
    return f"{slot[0]}.{slot[1]}"


def _mine(book, n):
    """What you've put on it: {space: teeth}."""
    saved = book["boards"].get(str(n), {})
    return {slot: saved[_key(slot)] for slot in spaces(n) if _key(slot) in saved}


def _save(village, book, n, mine):
    village.clocks = dict(book, boards=dict(book["boards"], **{str(n): {_key(slot): teeth for slot, teeth in sorted(mine.items())}}))


def choose(village, n):
    book = _book(village)
    if type(n) is not int or not 0 <= n < len(LEVELS):
        raise ValueError("there isn’t a clock of that number")
    if not _open(book, n):
        raise ValueError("nobody’s brought that one in yet")
    village.clocks = dict(book, at=n)
    return ""


def put(village, board):
    """This is what's on it now. All of it is sent every time, because there isn't much."""
    book = _book(village)
    n = _level(book)
    level, slots = LEVELS[n], {_key(slot): slot for slot in spaces(n)}
    if type(board) is not dict or not all(key in slots and type(teeth) is int for key, teeth in board.items()):
        raise ValueError("that isn’t how the pegs go")
    if collections.Counter(board.values()) - collections.Counter(level["box"]):
        raise ValueError("there isn’t another one of those in the box")
    mine = {slots[key]: teeth for key, teeth in board.items()}
    everything = {**level["on"], **mine}
    for slot, teeth in mine.items():
        why = room(level["pegs"], everything, slot, teeth)
        if why:
            raise ValueError("it’s too big to go there. " + ("It won’t go past the peg next to it" if why == "peg" else "It won’t fit in beside the next cog"))
    _save(village, book, n, mine)
    return ""


def every(speed):
    """How long it takes to go round, in words."""
    minutes = 1 / abs(speed)
    if minutes < 2:
        seconds = minutes * 60
        return "once a minute" if minutes == 1 else f"once in {'' if seconds.denominator == 1 else 'about '}{round(seconds)} seconds"
    if minutes == 60:
        return "once an hour"
    if minutes > 60 and (minutes / 60).denominator == 1:
        hours = round(minutes / 60)
        return f"once in {words.NUMBERS[hours] if hours < len(words.NUMBERS) else hours} hours"
    return f"once in {'' if minutes.denominator == 1 else 'about '}{round(minutes)} minutes"


def _which_way(speed):
    return "clockwise" if speed > 0 else "anticlockwise"


def wind(village):
    """Wind it up, and see what happens."""
    book = _book(village)
    n = _level(book)
    level = LEVELS[n]
    speeds = turn(level["pegs"], {**level["on"], **_mine(book, n)}, level["drive"])
    if speeds is None:
        return dict(speeds={}, told=[], well=False, said="It won’t go round at all. There’s a cog that’s being turned both ways at once.")
    out = dict(speeds={str(k): float(speed) for k, speed in sorted(speeds.items())}, told=[f"Peg {LETTERS[k]} goes round {every(speed)}, {_which_way(speed)}." for k, speed in sorted(speeds.items())], well=False)
    for k, (wanted, what) in sorted(level["want"].items()):
        got = speeds.get(k)
        if got == wanted:
            continue
        if got is None:
            said = f"{what[0].upper() + what[1:]} {'don’t' if what in MANY else 'doesn’t'} move. Nothing’s turning peg {LETTERS[k]}."
        elif got == -wanted:
            said = f"So close! {what[0].upper() + what[1:]} {'go' if what in MANY else 'goes'} round at exactly the right speed, but the wrong way."
        else:
            wrong = " It’s the wrong way, too." if got * wanted < 0 else ""
            said = f"{what[0].upper() + what[1:]} {'go' if what in MANY else 'goes'} round {every(got)}, and it’s meant to be {every(wanted)}.{wrong}"
        return dict(out, said=said)
    said, owner = level["well"], _owner(village, n)
    if n not in book["done"]:
        village.clocks = book = dict(book, done=book["done"] + [n])
        if owner:
            owner.mood += 5
        if len(book["done"]) == len(LEVELS):
            said += " That’s all ten of them, and there’s a gold star for it."
            village.tell("Every clock in the village is going again, and they all say the same time. It’s been very hard to be late for anything.", "village", 6, [])
        else:
            what = level["name"][0].lower() + level["name"][1:]
            village.tell(f"Somebody has mended {what}. {owner.name + ' had' if owner else 'People had'} given up on it.", "village", 3, [owner] if owner else [])
    return dict(out, well=True, said=said)


def ask(village):
    """The old clockmender wrote everything down. This looks one of them up, and puts it on."""
    book = _book(village)
    n = _level(book)
    mine, answer = _mine(book, n), LEVELS[n]["answer"]
    right = {slot: teeth for slot, teeth in mine.items() if answer.get(slot) == teeth}
    missing = [slot for slot in sorted(answer) if slot not in right]
    if not missing:
        _save(village, book, n, right)
        return "You look it up in the old clockmender’s notebook. All that it says is “Wind it up”."
    slot = missing[0]
    _save(village, book, n, {**right, slot: answer[slot]})
    where = f"peg {LETTERS[slot[0]]}" + (f", at the {('back', 'front')[slot[1]]}" if deep(n) else "")
    off = " You’ve taken off the ones that were wrong." if len(right) < len(mine) else ""
    return f"The old clockmender’s notebook says that the one with {answer[slot]} teeth goes on {where}.{off}"


def deep(n):
    """Whether there's any peg on it that's long enough for two."""
    return any(slot[1] for slot in [*spaces(n), *LEVELS[n]["on"]])


def tally(village):
    done = len(_book(village)["done"])
    return done, done == len(LEVELS)


def page(village):
    book = _book(village)
    n, game = book["at"], None
    if n is not None:
        level, owner = LEVELS[n], _owner(village, n)
        game = dict(number=n, name=level["name"], tale=level["tale"], owner=dict(id=owner.id, name=owner.name) if owner else None, pegs=level["pegs"], fixed={_key(slot): teeth for slot, teeth in level["on"].items()},
                    spaces=[_key(slot) for slot in spaces(n)], box=level["box"], mine={_key(slot): teeth for slot, teeth in _mine(book, n).items()}, deep=deep(n), done=n in book["done"],
                    drive=dict(way=1 if level["drive"] > 0 else -1, said=f"Peg A goes round {every(level['drive'])}, {_which_way(level['drive'])}."),
                    want=[dict(peg=k, way=1 if speed > 0 else -1, what=what, said=f"{what[0].upper() + what[1:]}, on peg {LETTERS[k]}, should go round {every(speed)}, {_which_way(speed)}.") for k, (speed, what) in sorted(level["want"].items())])
    return dict(levels=[dict(name=level["name"], done=k in book["done"], open=_open(book, k)) for k, level in enumerate(LEVELS)], game=game, star=tally(village)[1])
