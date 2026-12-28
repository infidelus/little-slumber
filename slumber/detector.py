"""The metal detector, for walking about with, on foot.

There are eight things in the ground every day, within reach of the green, and they're somewhere else tomorrow. Most of
what's down there is rubbish. There are twelve things worth finding, and some of those belong to somebody, who'll want
them back.

The beeping, and the digging, are in web/detector.js. This knows what's buried, and where, and what has come up so far.
"""

import random

from . import onfoot, resident

DAY = 1440
BURIED, GOOD = 8, 3                  # how many things there are each day, and how many of them are worth having
TOO_FAR = 24                         # how many steps from the green any of them can be
APART = 5
STAR = 12                            # everything
FINDS = {                            # what it's called, what whoever lent you the detector says, whose it was, and what they say
    "coin": ("A Roman coin", "Somebody dropped that eighteen hundred years ago, and I bet they looked everywhere.", "", ""),
    "ring": ("A wedding ring", "That’s gold, that is. There’s somebody’s name in it.", "old", "I lost that in the carrots in 1971. I never said. I’ve been wearing a curtain ring."),
    "car": ("A toy car", "It’s only got the two wheels, but it’s done very well otherwise.", "grown", "That’s mine! I buried it, so that nobody would find it. It worked!"),
    "key": ("A very large key", "It doesn’t fit anything. I’ve tried it in everything.", "", ""),
    "watch": ("Half of a pocket watch", "It’s right once a day. The other half does the other one.", "", ""),
    "brooch": ("A Viking brooch", "There were never any Vikings here. There was one, then.", "", ""),
    "ball": ("A cannonball", "That’s from the Civil War. Mind your foot. I said, mind your foot.", "", ""),
    "tag": ("A dog’s name tag", "It says, ‘Colonel. If found, please bring sausages.’", "old", "Colonel! He was a terrible dog. Can I keep it?"),
    "thimble": ("A silver thimble", "Or it’s a bucket, for a mouse.", "old", "That was my mother’s. She said that the cat had it. We were never fair to that cat."),
    "soldier": ("A tin soldier", "He’s been standing to attention down there for a hundred years, and nobody’s told him.", "", ""),
    "shoe": ("An enormous horseshoe", "I wouldn’t like to have met the horse.", "", ""),
    "whistle": ("A whistle", "It’s full of mud, and it still works. Sorry. I’ll stop.", "grown", "That’s the school whistle. I threw it in a hedge when I was seven, and I’d do it again."),
}
RUBBISH = ["A ring-pull.", "Another ring-pull. They live in colonies.", "A nail. It’s quite a good nail.", "A spoon. Somebody’s had their pudding with a fork ever since.", "The lid of something.",
           "A bottle top. It’s from the pub. It’s come a long way.", "A bit off a plough.", "A battery. It’s out of a metal detector.", "Some foil, folded up very small, with nothing in it.", "A tent peg. The tent isn’t with it.",
           "A door hinge, and no door, and no house.", "One half of a pair of scissors.", "A tin of peas. It’s still a tin of peas.", "A bolt. Something, somewhere, has been rattling for years."]
MORE = ["Sixpence. You could have had a night out on that once.", "A halfpenny, with a ship on it.", "A brass button, from somebody’s best coat.", "A florin. Nobody can remember how much that was."]


def lender(village):
    """Whoever lets you have a go of theirs. Somebody usually has it for a hobby, and if nobody does, it's been left in a shed."""
    keen = sorted((p for p in village.living() if p.hobby == "metal detecting" and village.is_adult(p) and not (p.you or p.guest or p.visiting)), key=lambda p: p.id)
    return keen[0] if keen else None


def _places(village):
    """Every bit of grass, or field, that's near enough and hasn't got anything on it."""
    if not hasattr(village.map, "diggable"):
        seen, rows = onfoot._reach(village)
        village.map.diggable = [(x, y) for x, y in sorted(seen) if 3 < seen[x, y] <= TOO_FAR and all(rows[y + b][x + a] in ".gf," for a in (-1, 0, 1) for b in (-1, 0, 1)) and rows[y][x] in ".g"]
    return village.map.diggable


def buried(village):
    """Where today's are. The first few of them are the good ones."""
    dice, chosen = random.Random(f"buried {village.seed} {village.minute // DAY}"), []
    for x, y in dice.sample(_places(village), len(_places(village))):
        if all(abs(x - a) + abs(y - b) > APART for a, b in chosen):
            chosen.append((x, y))
            if len(chosen) == BURIED:
                break
    return [dict(n=n, x=x + .5, y=y + .5) for n, (x, y) in enumerate(chosen)]


def _dug(village):
    had = village.digs or {}
    return had["dug"] if had.get("day") == village.minute // DAY else []


def on_foot(village):
    """What the browser has to know, to do the beeping."""
    dug, runs = _dug(village), lender(village)
    return dict(day=village.minute // DAY, spots=[dict(spot, dug=spot["n"] in dug) for spot in buried(village)], many=tally(village)[0], all=len(FINDS), by=runs.first if runs else "")


def _owner(village, whose, dice):
    """It's somebody different every time, as far as possible, because nobody's that careless."""
    had = {one["back"] for one in village.digs["found"].values()}
    grown = sorted((p for p in village.living() if village.is_adult(p) and p.name not in had and not (p.you or p.guest or p.visiting)), key=lambda p: (p.age(village.today()), p.id))
    if not whose or not grown:
        return None
    return dice.choice(grown[-4:]) if whose == "old" else dice.choice(grown)


def dig(village, day, n):
    """You've dug in the right place. Says what it was."""
    today = village.minute // DAY
    if type(day) is not int or type(n) is not int or not 0 <= n < len(buried(village)):
        raise ValueError("there’s nothing there")
    if day != today:
        raise ValueError("it’s gone midnight, and it’s all somewhere else now")
    if n in _dug(village):
        raise ValueError("you’ve dug that one up already")
    had = village.digs or dict(day=today, dug=[], found={}, junk=0)
    dice = random.Random(f"dug {village.seed} {today} {n}")
    village.digs = had = dict(had, day=today, dug=_dug(village) + [n], found=dict(had["found"]))
    waiting = [key for key in random.Random(f"finds {village.seed}").sample(list(FINDS), len(FINDS)) if key not in had["found"]]
    if n >= GOOD or not waiting:
        had["junk"] += 1
        return dict(key="", name=dice.choice(RUBBISH if n >= GOOD else MORE), says="", by="", back="", thanks="", many=len(had["found"]), star=False)
    key = waiting[0]
    name, says, whose, thanks = FINDS[key]
    owner, by, date = _owner(village, whose, dice), lender(village), village.today()
    had["found"][key] = dict(on=f"{date.day} {date:%B} {date.year}", back=owner.name if owner else "")
    me = resident.you(village) if village.you else None
    if owner:
        resident.noticed(village, owner, 5, "{me} dug up something that they had lost, and gave it back")
        village.tell(f"{owner.name} has got something back that was lost years ago. {me.name if me else 'A visitor'} dug it up. It was {name[0].lower() + name[1:]}.", "village", 4, [p for p in (owner, me) if p])
    elif len(had["found"]) == 1:
        village.tell(f"{me.name if me else 'A visitor'} has been out with a metal detector, and has found {name[0].lower() + name[1:]}. There are holes.", "village", 3, [me] if me else [])
    return dict(key=key, name=name, says=says, by=by.first if by else "", back=owner.first if owner else "", thanks=thanks if owner else "", many=len(had["found"]), star=len(had["found"]) == STAR)


def tally(village):
    many = len(village.digs["found"]) if village.digs else 0
    return many, many >= STAR


def page(village):
    found, runs = (village.digs or {}).get("found", {}), lender(village)
    left = sum(not spot["dug"] for spot in on_foot(village)["spots"])
    things = [dict(key=key, name=name, says=says, on=found[key]["on"], back=found[key]["back"], thanks=thanks) if key in found else dict(key=key, name="") for key, (name, says, _, thanks) in FINDS.items()]
    return dict(things=things, many=len(found), junk=(village.digs or {}).get("junk", 0), left=left, lender=dict(id=runs.id, name=runs.name, first=runs.first) if runs else None)
