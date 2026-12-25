"""
The jigsaw on the corner table in the pub.

It is a picture of the village, and anybody passing puts a piece in. There are
thirty pieces, and only twenty-nine in the box. Somebody always has the last one in
their pocket, so that they can be the person who finishes it. If you can work out
who it is, you can finish it yourself.

The jigsaw uses dice of its own, so that nothing else depends on it.
"""
import random

from . import resident, words

DAY = 1440
ACROSS, DOWN = 6, 5
PIECES = ACROSS * DOWN
CHANCE = 0.045                 # that somebody at the pub finds a piece, every ten minutes
OWNS_UP = 2 * DAY              # how long anybody can bear to keep the last one to themselves
ON_SHOW = DAY                  # how long the finished picture is left out to be admired


def _dice(village, number, what):
    return random.Random(f"jigsaw {village.seed} {number} {what}")


def _open_box(village, number):
    order = _dice(village, number // len(words.JIGSAWS), "boxes").sample(words.JIGSAWS, len(words.JIGSAWS))
    village.jigsaw = dict(number=number, scene=order[number % len(order)][0], missing=_dice(village, number, "missing").randrange(PIECES),
                          by={}, began=village.minute, full=0, who="", asked=[], ended=0)


def _at_the_pub(village):
    return [p for p in village.living() if p.place == "pub" and p.activity != "at work" and not p.you and village.is_adult(p)]


def loose(village):
    """The pieces still on the table. The missing one is not mentioned."""
    puzzle = village.jigsaw
    return [n for n in range(PIECES) if n != puzzle["missing"] and str(n) not in puzzle["by"]]


def watch(village):
    """Called every ten minutes."""
    puzzle = village.jigsaw
    if not puzzle:
        return _open_box(village, 0)
    if puzzle["ended"]:
        if village.minute - puzzle["ended"] >= ON_SHOW and 11 * 60 <= village.minute % DAY < 22 * 60:
            _open_box(village, puzzle["number"] + 1)
            village.tell(words.JIGSAW_NEW[village.jigsaw["number"] % len(words.JIGSAW_NEW)].format(pub=village.map.places["pub"]["name"], title=_title(village)), "village", 3)
        return
    if puzzle["full"]:
        keeper = village.people[puzzle["who"]]
        if not keeper.alive:
            puzzle["who"] = _pocket(village, puzzle, keeper.id)
        elif village.minute - puzzle["full"] >= OWNS_UP and keeper.place == "pub":
            _finish(village, keeper.id)
        elif village.minute - puzzle["full"] >= 3 * OWNS_UP:
            _finish(village, keeper.id)          # they do not go to the pub much, and made a special journey
        return
    there = _at_the_pub(village)
    if there:
        dice = _dice(village, puzzle["number"], village.minute)
        if dice.random() < CHANCE:
            _put_in(village, dice.choice(loose(village)), dice.choice(there).id)


def _title(village):
    return next(title for key, title in words.JIGSAWS if key == village.jigsaw["scene"])


def _put_in(village, n, who):
    puzzle = village.jigsaw
    puzzle["by"][str(n)] = who
    if not loose(village):
        puzzle["full"] = village.minute
        puzzle["who"] = _pocket(village, puzzle)
        village.tell(words.JIGSAW_NEARLY[puzzle["number"] % len(words.JIGSAW_NEARLY)].format(pub=village.map.places["pub"]["name"]), "village", 4)


def _pocket(village, puzzle, not_this_one=""):
    """Decide who has had the last piece all along. It is somebody who has been helping."""
    helped = sorted({w for w in puzzle["by"].values() if w != "you" and village.people[w].alive and w != not_this_one})
    able = helped or sorted(p.id for p in village.living() if village.is_adult(p) and not p.you and not p.guest and p.id != not_this_one)
    return _dice(village, puzzle["number"], "pocket" + not_this_one).choice(able)


def suspects(village):
    """Four people, including whoever has it. Only one of them has a coat of the right colour."""
    puzzle = village.jigsaw
    if not puzzle["full"] or puzzle["ended"]:
        return []
    keeper = village.people[puzzle["who"]]
    dice = _dice(village, puzzle["number"], "suspects")
    others = [p for p in village.living() if p is not keeper and village.is_adult(p) and not p.you and not p.guest and p.coat != keeper.coat]
    dice.shuffle(others)
    others.sort(key=lambda p: p.id not in puzzle["by"].values())
    line = [keeper] + others[:3]
    dice.shuffle(line)
    return line


def _finish(village, who):
    puzzle = village.jigsaw
    keeper, pub = village.people[puzzle["who"]], village.map.places["pub"]["name"]
    puzzle["by"][str(puzzle["missing"])] = who
    puzzle["ended"] = village.minute
    if who == "you":
        village.tell(f"The jigsaw at {pub} has been finished. The last piece had been in {keeper.name}\u2019s pocket the whole time. {keeper.first} says that it must have fallen in.", "village", 5, [keeper])
    else:
        village.tell(f"{keeper.name} has finished the jigsaw at {pub}, {words.JIGSAW_ENDINGS[(puzzle['number'] + village.seed) % len(words.JIGSAW_ENDINGS)]}", "village", 5, [keeper])


# ---------------------------------------------------------------------------
# Having a go
# ---------------------------------------------------------------------------
def play(village, do, n=None, who=None):
    puzzle = village.jigsaw
    if not puzzle or puzzle["ended"]:
        raise ValueError("it is finished, and you may look but not touch")
    if do == "place":
        if type(n) is not int or n not in loose(village):
            raise ValueError("somebody else has just put that one in")
        _put_in(village, n, "you")
        return ""
    if do == "help":
        left = loose(village)
        if not left:
            raise ValueError("there are no more pieces on the table")
        dice, there = _dice(village, puzzle["number"], f"help {len(left)}"), _at_the_pub(village)
        helper = dice.choice(there) if there else None
        _put_in(village, dice.choice(left), helper.id if helper else "you")
        if not helper:
            return "There was nobody to ask, so you shut your eyes and tried one. It went in."
        return dice.choice(words.JIGSAW_HELP).format(first=helper.first)
    if do == "ask":
        line = {p.id: p for p in suspects(village)}
        if who not in line:
            raise ValueError("you will have to ask one of the people who were there")
        if who in puzzle["asked"]:
            raise ValueError(f"{line[who].first} has already turned out {line[who].their} pockets")
        resident.noticed(village, line[who], -5, f"{{me}} made {line[who].first} turn out {line[who].their} pockets over a piece of jigsaw")
        if who != puzzle["who"]:
            puzzle["asked"].append(who)
            found = words.JIGSAW_POCKETS[int(_dice(village, puzzle["number"], who).random() * len(words.JIGSAW_POCKETS))]
            return f"{line[who].first} turned out {line[who].their} pockets: {found}. No jigsaw."
        _finish(village, "you")
        return f"{line[who].first} went pink. “I was keeping it safe,” said {line[who].first}, and handed it over. You put in the last piece, and everybody saw you do it."
    raise ValueError("it is only a jigsaw")


def page(village):
    puzzle = village.jigsaw
    if not puzzle:
        return dict(on=False)
    names, counts = {}, {}
    for w in puzzle["by"].values():
        counts[w] = counts.get(w, 0) + 1
        names[w] = "You" if w == "you" else village.people[w].name
    line, keeper = suspects(village), village.people.get(puzzle["who"])
    return dict(on=True, number=puzzle["number"], title=_title(village), scene=puzzle["scene"], across=ACROSS, down=DOWN, done=[int(n) for n in puzzle["by"]], loose=loose(village),
                stage="finished" if puzzle["ended"] else "missing" if puzzle["full"] else "going",
                helpers=[dict(id=w, name=names[w], n=c) for w, c in sorted(counts.items(), key=lambda x: (-x[1], names[x[0]]))],
                here=[dict(id=p.id, name=p.name) for p in _at_the_pub(village)][:4],
                clue=f"The landlord saw it go into the pocket of a {keeper.coat} coat." if line else "",
                suspects=[dict(id=p.id, name=p.name, asked=p.id in puzzle["asked"]) for p in line])
