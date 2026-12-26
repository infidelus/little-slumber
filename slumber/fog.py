"""
Fog, and the people who are lost in it.

On a foggy day there are three strangers about, each of whom has come to see somebody, and has
walked past the right door twice. You go and find them, and take them there.

You can see about two steps in any direction, and you don't know where you are. You do have the
map, and you do have ears: the pond quacks, the river runs, and somebody at the pub is always
playing the piano. You can also knock at any door and ask where it is, which works, but people
will remember that you had to.

The walking is done in web/fog.js. This chooses who is lost, where they are and where they
want to be, and counts the wrong doors. It uses dice of its own.
"""
import math
import random

from . import resident, words
from .mapmaker import NEIGHBOURS, WALK_COST

DAY = 1440
LOST = 3                                # how many of them there are in a day
NEAR, FAR = 20, 40                      # how many steps it ought to take
NOISY = {"pond": 11, "church": 17, "pub": 10, "school": 9, "field": 12, "farm": 13, "wood": 12, "allotments": 8, "hall": 8}      # what you can hear, and from how far off, as in fog.js
WHO = [                                 # who they are, what they are like to look at, and what they say while you walk
    ("a piano tuner", "grey", "a flat cap", ["I can hear one, but it isn’t the one that I’ve come about.", "That’s a B flat. Or it’s a goose."]),
    ("somebody’s cousin from Swindon", "mustard", "no hat at all", ["They said that I couldn’t miss it.", "Is it always like this? It’s very quiet for Swindon."]),
    ("a man with a cello", "blue", "no hat at all", ["I’ve been leaning it against things. One of them moved.", "It’s heavier when it’s damp. So am I."]),
    ("a census taker", "green", "a flat cap", ["I have already counted that tree.", "I’ve got you down as a household of two."]),
    ("two walkers who are pretending that they aren’t lost", "red", "a bobble hat", ["We’re not lost. We’re being thorough.", "We’ve been past that before, on purpose."]),
    ("a chimney sweep", "grey", "a flat cap", ["It’s cleaner than what I’m used to.", "I navigate by chimneys. You see the difficulty."]),
    ("a bride’s uncle", "plum", "no hat at all", ["Is there a wedding today? There was one somewhere.", "I’ve got the cake knife. I’ve had some funny looks."]),
    ("a delivery driver with one small parcel", "mustard", "no hat at all", ["The van’s safe. It’s in a hedge.", "It says “leave in a visible place”."]),
    ("a retired sea captain", "blue", "a flat cap", ["In my day you’d have fired a gun.", "Steady as she goes. That’s a gatepost."]),
]
ARRIVED = ["“You’re late,” says {who}, “but then I couldn’t see the clock.”", "“Oh,” says {who}. “I thought that you were the fog.”", "{who} has put the kettle on, and is looking about two feet to the left of you.", "“You found it!” says {who}. “I didn’t, this morning.”"]
PUBLIC = ["It’s the right door. You can tell by the notice, which says so.", "This is it. {lost} has shaken your hand, and then the gatepost’s."]
WRONG = ["“No,” says {who}. “This is {place}.”", "“You want {want}? This is {place},” says {who}. “I think. Let me look at the front.”", "“This is {place},” says {who}, “and I’ve only got the one chair.”"]
EMPTY = ["Nobody comes, but there’s a sign on the door. This is {place}.", "You feel for the letters on the gate. This is {place}."]
TOLD = ["{me} took {lost} through the fog to {place}, by ear.", "{me} has been out in the fog finding people. {place} got {lost}, and was pleased.", "In thick fog, {me} brought {lost} safely to {place}. Neither of them saw it until they were inside."]


def _why_not(village):
    if village.sky() != "fog":
        return "there isn’t any fog. Everybody can see where they are, and some of them aren’t pleased"
    if village.is_dark():
        return "it is dark as well as foggy, and anybody who was lost has sat down until the morning"
    return ""


def _steps_from(village, start):
    """How many steps it is from here to everywhere that you can walk to."""
    ground, far, edge = village.map, {tuple(start): 0}, [tuple(start)]
    while edge:
        after = []
        for x, y in edge:
            for dx, dy in NEIGHBOURS:
                there = (x + dx, y + dy)
                if there not in far and ground.get(*there) in WALK_COST:
                    far[there] = far[x, y] + 1
                    after.append(there)
        edge = after
    return far


def _live_there(village, place):
    """Whoever might come to the door: the people whose house it is, or who work there."""
    grown = [p for p in sorted(village.living(), key=lambda p: p.id) if village.is_adult(p) and not p.you and not p.guest]
    return [p for p in grown if p.home == place] or [p for p in grown if p.job and village.workplace(p) == place]


def _now(village):
    """How today is going. This changes nothing."""
    book, day = village.fog or dict(day=-1, total=0, clean=0, told=-99), village.minute // DAY
    return book if book["day"] == day else dict(book, day=day, found=0, knocks=[])


def _lost(village, found):
    """Whoever is lost now: who they are, where they are standing, and the door that they want."""
    day, places = village.minute // DAY, village.map.places
    who = random.Random(f"strangers {village.seed} {day}").sample(range(len(WHO)), LOST)[found]
    dice = random.Random(f"fog {village.seed} {day} {found}")
    doors = [k for k in sorted(places) if places[k]["w"] and not (village.you and village.people[village.you["id"]].home == k)]
    want = dice.choice([k for k in doors if places[k]["kind"] != "home" or _live_there(village, k)])
    far = _steps_from(village, places[want]["door"])
    clear = [at for at, steps in sorted(far.items()) if NEAR <= steps <= FAR and all(abs(at[0] - places[k]["door"][0]) + abs(at[1] - places[k]["door"][1]) > 4 for k in doors)]
    clear = [at for at in clear if any(math.hypot(at[0] - places[k]["door"][0], at[1] - places[k]["door"][1]) <= reach for k, reach in NOISY.items())] or clear       # there has to be something to go on
    at = dice.choice(clear or [max(far, key=far.get)])
    return dict(who=who, want=want, at=at, steps=far[at])


def is_open(village):
    return not _why_not(village) and _now(village)["found"] < LOST


def knock(village, place, steps):
    """Knock at a door, having walked this far. Either it's the right one, or they tell you which one it is."""
    why = _why_not(village)
    if why:
        raise ValueError(why)
    now = _now(village)
    if now["found"] >= LOST:
        raise ValueError("there is nobody else to find. You have been all round, calling")
    lost = _lost(village, now["found"])
    if type(place) is not str or not village.map.places.get(place, {}).get("w"):
        raise ValueError("that isn’t a door. It might be a sheep")
    if type(steps) is not int or not 0 <= steps < 100000 or place == lost["want"] and steps < lost["steps"] - 2:
        raise ValueError("you can’t have got there that quickly. Not in this")
    dice = random.Random(f"knock {village.seed} {now['day']} {place}")
    home, name = _live_there(village, place), village.place_name(place)
    if place != lost["want"]:
        lines = WRONG if home else EMPTY
        village.fog = dict(now, knocks=now["knocks"] + [place])
        return dict(said=dice.choice(lines).format(who=dice.choice(home).first if home else "", place=name, want=village.place_name(lost["want"])), right=False)
    stranger, missed, you = WHO[lost["who"]][0], len(now["knocks"]), village.people.get(village.you["id"]) if village.you else None
    said = dice.choice(ARRIVED if home else PUBLIC).format(who=dice.choice(home).first if home else "", lost="The " + stranger.split(" ", 1)[1] if stranger.startswith("a ") else stranger[0].upper() + stranger[1:])
    said += f" It took you {steps} steps, and {lost['steps']} would have done it." if steps > lost["steps"] else f" It took you {steps} steps, and you couldn’t have done it in fewer."
    said += " You didn’t have to ask anybody." if not missed else f" You asked at {words.NUMBERS[missed]} other door{'' if missed == 1 else 's'} first." if missed < len(words.NUMBERS) else " You asked everybody."
    told = now["told"]
    if now["day"] - told >= 3:
        told, text = now["day"], dice.choice(TOLD).format(me=you.name if you else "A visitor", lost=stranger, place=name)
        village.tell(text[0].upper() + text[1:], "village", 4, [you] if you else [])
    for p in home[:2]:
        resident.noticed(village, p, 4, "{me} came out of the fog with " + stranger)
    village.fog = dict(now, found=now["found"] + 1, knocks=[], total=now["total"] + 1, clean=now["clean"] + (not missed), told=told)
    return dict(said=said, right=True)


def page(village):
    why, now = _why_not(village), _now(village)
    seen = dict(why=why, found=now["found"], of=LOST, total=now["total"], clean=now["clean"])
    if why or now["found"] >= LOST:
        return seen
    lost = _lost(village, now["found"])
    who, coat, hat, says = WHO[lost["who"]]
    return dict(seen, who=who, coat=coat, hat=hat, says=says, want=lost["want"], place=village.place_name(lost["want"]), at=list(lost["at"]), knocks=now["knocks"])
