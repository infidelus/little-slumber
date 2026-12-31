"""
The walk across the marsh, which is the short way to the pub.

There is a different way through every day. Each piece of ground tells you, by how much
it squelches, how many of the eight pieces around it are bog. You lead, some people come
along behind, and each mistake costs one of them a wellington.

Every day there is something odd sticking out of a dry bit, usually not on the way to anywhere,
and it is yours if you go and get it. The people behind you talk the whole time.

On New Year's Day everybody comes. It uses dice of its own, so that nothing else
depends on it.
"""
import random

from . import almanac, words

DAY = 1440
SIZE = 7                       # pieces of ground across, and down
START, GOAL = SIZE * (SIZE - 1), SIZE - 1      # the stile is at the bottom left, and the pub at the top right
SNIFFS = 2                     # how often the dog can be persuaded to go first

# What the marsh gives back. Only add new ones at the end.
FINDS = {
    "boot": ("A wellington", "It has got 1974 written inside it, and a frog. The frog would like it back."),
    "bell": ("A handbell", "It still rings. Something on the other side of the marsh has just rung back."),
    "bicycle": ("Half a bicycle", "It is the front half. Somebody has gone home on the other one."),
    "gate": ("A gate", "It has no fence, and no field. You go through it anyway, and shut it after you."),
    "teapot": ("A teapot", "It is full. It is not tea. It was tea once."),
    "trombone": ("A trombone", "It has been out here since the band took a short cut. When you blow it, a newt comes out."),
    "sign": ("A signpost", "It says “This way”, and it is pointing straight down."),
    "deckchair": ("A deckchair", "There is a folded newspaper on it, and a hat. Whoever it was only popped away for a minute."),
    "clock": ("A grandfather clock", "It is up to its waist. It has stopped at twenty to nine, and so would you."),
    "crown": ("A crown", "It is either very old and very valuable, or it is from the school play. It says “Made in Kettering”."),
}
# What the people behind you say, depending on how many bogs there are next to you. {a} says it.
BEHIND = {
    0: ["“This is nice,” says {a}. “I don’t know what all the fuss is about.”", "“My gran used to do this in the dark,” says {a}, “with a pig.”", "{a} has started to whistle.", "“Has anybody brought any sandwiches?” says {a}. Everybody has.", "“You can see my house from here,” says {a}. You can’t."],
    1: ["“It moved,” says {a}. “It did. It moved.”", "“Go where the grass is greener,” says {a}. “No. Browner. One of them.”", "“I’m only standing on one leg to be on the safe side,” says {a}.", "“I’m right behind you,” says {a}, from quite a long way back."],
    3: ["“I’ve written a note for the milkman,” says {a}, “in case.”", "“I can hear gurgling,” says {a}. “Is that me?”", "“I’d just like to say,” says {a}, “that it’s been lovely knowing you all.”", "“These aren’t even my wellingtons,” says {a}, very quietly."],
}


def around(cell, corners=True):
    """The pieces of ground next to this one, with or without the corners."""
    x, y = cell % SIZE, cell // SIZE
    return [(y + b) * SIZE + x + a for b in (-1, 0, 1) for a in (-1, 0, 1)
            if (a or b) and (corners or not (a and b)) and 0 <= x + a < SIZE and 0 <= y + b < SIZE]


def _passable(bogs):
    seen, edge = {START}, [START]
    while edge:
        for cell in around(edge.pop(), corners=False):
            if cell not in seen and cell not in bogs:
                seen.add(cell)
                edge.append(cell)
    return GOAL in seen


def _lay(village, day):
    """Where the bogs are today. Rain makes more of them, and a hard frost makes fewer."""
    dice = random.Random(f"marsh {village.seed} {day}")
    weather = village.weather
    many = 8 if weather["frozen"] else 13 if weather["am"] in almanac.WET else 11
    dry = {START, GOAL, *around(START)}
    ground = [cell for cell in range(SIZE * SIZE) if cell not in dry]
    while True:
        bogs = sorted(dice.sample(ground, many))
        if _passable(set(bogs)):
            return bogs


def _reached(bogs):
    """How many steps away everywhere is that you can walk to."""
    far, edge = {START: 0}, [START]
    while edge:
        here = edge.pop(0)
        for cell in around(here, corners=False):
            if cell not in far and cell not in bogs:
                far[cell] = far[here] + 1
                edge.append(cell)
    return far


def _leave(village, day, bogs, got):
    """Today's odd thing, and where it is. It is always on dry ground, and it is never right beside the stile, or the pub."""
    left, far, dice = [key for key in FINDS if key not in got], _reached(set(bogs)), random.Random(f"left in the marsh {village.seed} {day}")
    ground = [cell for cell in sorted(far) if far[cell] >= 4 and cell != GOAL and cell not in around(GOAL)]
    return [dice.choice(ground), dice.choice(left)] if left and ground else None


def _new_year(village):
    return any(e["key"] == "newyear" for e in village.events)


def _why_not(village):
    rise, down = almanac.sun_times(village.today())
    if village.minute % DAY < max(rise, 7 * 60):
        return "it is too dark to see the ground, which is the main thing you need to see"
    if village.minute % DAY >= down:
        return "it is getting dark, and that is how people end up in the marsh for good"
    return ""


def current(village):
    day, old = village.minute // DAY, village.marsh
    if old and old["day"] == day:
        return old
    if _why_not(village):
        return None
    dice = random.Random(f"walkers {village.seed} {day}")
    able = [p for p in village.living() if 7 <= p.age(village.today()) <= 80 and not p.you and not p.guest]
    party = dice.sample(able, min(9 if _new_year(village) else 4, len(able)))
    bogs, got = _lay(village, day), (old or {}).get("got", [])
    village.marsh = dict(day=day, bogs=bogs, find=_leave(village, day, bogs, got), got=got, trod=[START], at=START, sunk=[], sniffed=[], party=[p.id for p in party], done=False,
                         walks=(old or {}).get("walks", 0), dry=(old or {}).get("dry", 0), boots=(old or {}).get("boots", 0))
    return village.marsh


def _ready(village):
    why = _why_not(village)
    if why:
        raise ValueError(why)
    walk = current(village)
    if walk["done"]:
        raise ValueError("you are at the pub. Nobody is going back to do it again")
    return walk


def step(village, cell):
    """Go to a piece of ground, which must be next to somewhere that you have already stood."""
    walk = _ready(village)
    if type(cell) is not int or not 0 <= cell < SIZE * SIZE:
        raise ValueError("that is not part of the marsh")
    if cell not in walk["trod"] and not any(n in walk["trod"] for n in around(cell, corners=False)):
        raise ValueError("nobody can jump that far")
    if cell in walk["sunk"]:
        raise ValueError("somebody has already been in that one")
    if cell in walk["bogs"]:
        dice = random.Random(f"boot {village.seed} {walk['day']} {len(walk['sunk'])}")
        person = village.people[walk["party"][len(walk["sunk"]) % len(walk["party"])]] if walk["party"] else None
        walk["sunk"].append(cell)
        walk["boots"] += 1
        return dict(bog=True, done=False, said=dice.choice(words.MARSH_SUNK).format(a=person.first if person else "Somebody"))
    new, find, said = cell not in walk["trod"], walk.get("find"), ""
    if new:
        walk["trod"].append(cell)
        dice, squelch = random.Random(f"behind {village.seed} {walk['day']} {len(walk['trod'])}"), sum(n in walk["bogs"] for n in around(cell))
        if walk["party"] and dice.random() < .6:
            said = dice.choice(BEHIND[0 if not squelch else 1 if squelch < 3 else 3]).format(a=village.people[dice.choice(walk["party"])].first)
    if find and cell == find[0]:
        walk["find"], walk["got"] = None, [*walk.get("got", []), find[1]]
        name, line = FINDS[find[1]]
        said = f"{name}! {line}"
    walk["at"] = cell
    if cell == GOAL:
        walk["done"] = True
        walk["walks"] += 1
        walk["dry"] += not walk["sunk"]
        return dict(bog=False, done=True, said=words.MARSH_ARRIVED[min(len(walk["sunk"]), len(words.MARSH_ARRIVED) - 1)])
    return dict(bog=False, done=False, said=said)


def sniff(village):
    """Ask the dog. It will not set foot in a bog, and looks at one of them to make the point."""
    walk = _ready(village)
    if len(walk["sniffed"]) >= SNIFFS:
        raise ValueError("the dog has found a stick, and is no longer available")
    near = [c for c in walk["bogs"] if c not in walk["sunk"] and c not in walk["sniffed"] and any(n in walk["trod"] for n in around(c, corners=False))]
    if not near:
        return dict(said="The dog looks at you, and then at the way ahead, and wags. There is nothing wrong with any of it, from here.")
    here = [c for c in near if c in around(walk["at"])]
    found = random.Random(f"dog {village.seed} {walk['day']} {len(walk['trod'])}").choice(here or near)
    walk["sniffed"].append(found)
    return dict(said="The dog has sat down, and is refusing to go near one of them.")


def result(village):
    """What the news has to say about you on New Year's Day, if you led. Otherwise nothing."""
    walk = village.marsh
    if not walk or walk["day"] != village.minute // DAY or not walk["done"]:
        return ""
    who, lost = village.people[village.you["id"]].name if village.you else "A visitor", len(walk["sunk"])
    if not lost:
        return f"{who} led everybody across the marsh on New Year's Day without the loss of a single wellington. People are calling it an omen."
    return f"{who} led everybody across the marsh on New Year's Day, and only {lost} wellington{'s were' if lost > 1 else ' was'} lost. The marsh has kept {'them' if lost > 1 else 'it'}."


def _kept(walk):
    got = walk.get("got", [])
    return dict(got=[[key, *FINDS[key]] for key in got if key in FINDS], all=len(FINDS))


def page(village):
    why, walk = _why_not(village), current(village)
    if not walk:
        old = village.marsh or {}
        return dict(why=why, on=False, **_kept(old), walks=old.get("walks", 0), dry=old.get("dry", 0), boots=old.get("boots", 0))
    bogs = set(walk["bogs"])
    squelch = {cell: sum(n in bogs for n in around(cell)) for cell in walk["trod"]}
    return dict(why="" if walk["done"] else why, on=True, size=SIZE, start=START, goal=GOAL, at=walk["at"], trod=squelch, sunk=walk["sunk"], sniffed=walk["sniffed"], sniffs=SNIFFS - len(walk["sniffed"]),
                find=walk.get("find"), **_kept(walk), done=walk["done"], bogs=walk["bogs"] if walk["done"] else [], many=len(walk["bogs"]), newyear=_new_year(village), walks=walk["walks"], dry=walk["dry"], boots=walk["boots"],
                frozen=village.weather["frozen"], party=[dict(id=i, name=village.people[i].name, first=village.people[i].first) for i in walk["party"]])
