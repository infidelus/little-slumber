"""Hide and seek, with the village children, on foot.

You count to ten on the green, and they go and hide. All of the looking is done in web/onfoot.js. This decides who's
playing and where they've got to, and remembers who's been found and your best time.
"""

import random

from . import onfoot

PLAYERS = 5
TOO_FAR = 28                         # how many steps from the green anybody will go, to hide
OPEN, CLOSE = 8, 19                  # nobody starts a game before breakfast, or after tea
SILLY = ("daring", "dreamy", "chatty")
FOUND = ["You only found me because I sneezed.", "I wasn’t hiding. I was resting.", "I’ve been here since last week.", "That’s not fair. You looked.",
         "I could see you the whole time. You’ve got a leaf on your head.", "Have you found the others? They’re all behind you.", "I was being a bush. Did I look like a bush?",
         "I counted as well, and you missed out seven.", "Can I come out now? There’s something in here with legs."]
GROWN_UP = ["I was only looking for a glove.", "Don’t tell anybody that you saw me doing this.", "My knees have gone. You’ll have to pull.", "I’ve not been found since 1974."]
IN_PLAIN_SIGHT = ["But I had my eyes shut!", "How did you see me? I couldn’t see you."]


def players(village):
    """Whoever's up for it: all of the children who aren't in bed or at school, and then grown-ups who ought to know better."""
    def free(p):
        return p.place and p.activity != "asleep" and p.place != "school" and not (p.you or p.guest or p.visiting)

    now = village.today()
    children = [p for p in village.living() if 4 <= p.age(now) < 14 and free(p)]
    grown = [p for p in village.living() if 18 <= p.age(now) < 75 and free(p) and any(t in SILLY for t in p.traits)]
    return children, grown


def _why_not(village):
    hour = village.minute % 1440 // 60
    if not OPEN <= hour < CLOSE:
        return "it’s too early, and nobody’s found their shoes" if 4 <= hour < OPEN else "it’s too late, and they’ve all been called in"
    children, grown = players(village)
    if len(children) + len(grown) < 3:
        return "there’s hardly anybody about to play with"
    if children:
        return ""
    return "the children are all at school" if any(p.place == "school" and p.age(village.today()) < 14 for p in village.living()) else "all the children are busy"


def _spots(village):
    """Every good place to hide that isn't too far from the green, by what sort of place it is."""
    if not hasattr(village.map, "hiding"):
        seen, rows = onfoot._reach(village)
        near = {spot for spot, steps in seen.items() if steps <= TOO_FAR}
        trees = [dict(x=x, y=y, how="tree", clue="behind a tree") for y, row in enumerate(rows) for x, what in enumerate(row)
                 if what == "T" and any((x + dx, y + dy) in near for dx, dy in onfoot.NEXT_TO)]
        backs = [dict(x=place["x"] + place["w"] // 2, y=place["y"] - 1, how="back", clue=f"round the back of {place['name']}")
                 for place in village.map.places.values() if not place.get("outdoors")]
        village.map.hiding = trees, [spot for spot in backs if (spot["x"], spot["y"]) in near]
    return village.map.hiding


def page(village):
    had = village.seek or {}
    return dict(why=_why_not(village), games=had.get("games", 0), best=had.get("best"), playing=PLAYERS)


def start(village):
    why = _why_not(village)
    if why:
        raise ValueError(why)
    had = village.seek or dict(begun=0, games=0, best=None)
    dice = random.Random(f"hide {village.seed} {had['begun']}")
    children, grown = players(village)
    dice.shuffle(children)
    dice.shuffle(grown)
    trees, backs = _spots(village)
    hid = []
    for person in (children + grown)[:PLAYERS]:
        if person.age(village.today()) < 6 and dice.random() < 0.5 and not any(h["how"] == "open" for h in hid):
            green = village.map.places["green"]
            spot = dict(x=green["x"] + 4, y=green["y"] - 1, how="open", clue="standing on the green with their eyes shut")
        else:
            sort = trees if dice.random() < 0.5 else backs
            free = [s for s in sort if all(abs(s["x"] - h["x"]) + abs(s["y"] - h["y"]) > 5 for h in hid)]
            spot = dice.choice(free or sort)
        hid.append(dict(spot, id=person.id, first=person.first))
    village.seek = dict(had, begun=had["begun"] + 1, hid=hid, found=[])
    return dict(hid=hid)


def find(village, who, took):
    """You've found one. The time is only worth having from the last of them, and it's in real seconds."""
    had = village.seek or {}
    if type(who) is not str or who not in [h["id"] for h in had.get("hid", [])] or who in had["found"]:
        raise ValueError("there’s nobody hiding there")
    if type(took) is not int or not 1 <= took <= 86400:
        raise ValueError("that isn’t how long it took")
    hid = next(h for h in had["hid"] if h["id"] == who)
    had["found"].append(who)
    person, left = village.people.get(who), len(had["hid"]) - len(had["found"])
    dice = random.Random(f"found {village.seed} {had['begun']} {who}")
    lines = IN_PLAIN_SIGHT if hid["how"] == "open" else GROWN_UP if person and person.age(village.today()) > 17 else FOUND
    record = False
    if not left:
        had["games"] += 1
        record = had["best"] is None or took < had["best"]
        had["best"] = took if record else had["best"]
        if had["games"] == 1:
            village.tell(f"There was a game of hide and seek all over the village. {person.first if person else hid['first']} was the last to be found, and hasn’t stopped talking about it.", "village", 3, [person] if person else [])
    return dict(says=dice.choice(lines), left=left, best=had["best"], record=record, games=had["games"])
