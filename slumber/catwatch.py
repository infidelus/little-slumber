"""What the cats are doing.

It depends on what time it is, and on the weather, and on whether they're near enough to anybody's door to have been let in.
They change their minds about once an hour. Everything that you've seen one of them do is kept, along with which cat it was.
"""
import random

HOUR = 60
NEAR = 4                       # squares from a door, which counts as being in
STAR = 10                      # of the fourteen
# What each thing is called, and what there is to say about it. Only add new ones at the end.
DOINGS = {
    "wall": ("On a wall", ["It’s sitting on the wall, with its feet tucked in, like a loaf.", "It’s on the wall. It’s been there so long that somebody’s hung a coat on the other end."]),
    "path": ("In the way", ["It’s lying in the middle of the path, as flat as it goes. People are stepping over it.", "It’s found the only warm bit of path, and it’s using all of it."]),
    "tree": ("Up a tree", ["It’s up a tree. It isn’t stuck. It would like that to be understood.", "It’s up a tree, looking as if it meant to be."]),
    "wash": ("Washing", ["It’s washing a back leg, and it’s forgotten what it was going to do with it next.", "It fell off something a minute ago. It’s washing, and nothing happened."]),
    "hunt": ("Hunting", ["It’s hunting a butterfly. The butterfly hasn’t been told.", "It’s been creeping up on that butterfly for a quarter of an hour. It’s moved about a foot."]),
    "hedge": ("Under a hedge", ["It’s under a hedge, waiting for somebody to turn the weather off.", "It’s sitting under a hedge, and it thinks that this is your fault."]),
    "chair": ("In the good chair", ["It’s asleep in the good chair. There’s somebody standing up, with a cup of tea, looking at it.", "It’s curled up in the good chair at {place}. Nobody’s sat there since March."]),
    "box": ("In a box", ["It’s in a box, at {place}. The box is a good deal smaller than the cat, and neither of them will give in.", "Something nice came in that box, and nobody can remember what. The cat’s in it now."]),
    "window": ("At the window", ["It’s on the windowsill at {place}, saying something very quietly to a sparrow.", "It’s in at {place}, looking out. In a minute it’ll be out, looking in."]),
    "paper": ("On the Gazette", ["It’s lying on the Gazette, at {place}. It’s on whichever page you wanted.", "Somebody at {place} was reading that. They’ve got as far as the cat."]),
    "curtain": ("Hiding", ["It’s behind the curtain, at {place}, and nobody could possibly know.", "It’s hiding. Everybody at {place} has agreed not to say anything."]),
    "shelf": ("Next to the best jug", ["It’s on the shelf at {place}, next to the best jug. It’s looking straight at you. It’s got one paw on the jug.", "It’s only looking at the jug. It’d just like to know what’d happen."]),
    "bed": ("On the bed", ["It’s asleep on the bed, at {place}. There’s a person in what’s left of the bed.", "It’s gone to bed, at {place}. It’s only a small cat, and it’s taken up all of the middle."]),
    "dark": ("Out", ["It’s out. Nobody knows where it goes. That’s it, there. Those are the eyes.", "It’s on a roof somewhere, with some of the others, and they’re not saying anything."]),
}
FINE, WET = ("wall", "path", "tree", "wash", "hunt"), ("rain", "storm", "drizzle", "snow")
INDOORS, WARM = ("chair", "box", "window", "paper", "curtain", "shelf"), ("clear",)


def _let_in(village, cat):
    """The nearest home that it's outside, if there's anybody living in it. They'll have let it in."""
    lived = {p.home for p in village.living() if p.home and not p.guest}
    near = [(abs(cat["x"] - x) + abs(cat["y"] - y), place) for place in sorted(lived) for x, y in [village.map.places[place]["door"]]]
    far, place = min(near) if near else (99, None)
    return place if far <= NEAR else None


def _turn(village, number, kinds):
    """They don't all do the same thing at once, if there's enough to go round."""
    kinds = list(kinds)
    random.Random(f"turns {village.seed} {village.minute // HOUR}").shuffle(kinds)
    return kinds[number % len(kinds)]


def doing(village, number):
    """What one of them is up to. It's the same for everybody who looks, for as long as the hour lasts."""
    cat, hour = village.cats[number], village.minute // HOUR
    dice, place, clock, sky = random.Random(f"doing {village.seed} {number} {hour}"), _let_in(village, cat), hour % 24, village.sky()
    abed, dark, wet = clock >= 22 or clock < 6, village.is_dark(), sky in WET
    inside = bool(place) and dice.random() < (.95 if wet else .6)
    if inside:
        # Nobody can get the paper away from it at three in the morning, because nobody's trying to.
        key = "bed" if abed else _turn(village, number, [k for k in INDOORS if not (dark and k == "window")])
    elif dark:
        key = "dark"
    elif wet:
        key = "hedge"
    else:
        key = _turn(village, number, [k for k in FINE if (k != "path" or sky in WARM) and (k != "hunt" or 3 < village.today().month < 11)])
    lines = [line for line in DOINGS[key][1] if inside or "{place}" not in line]
    return dict(key=key, name=DOINGS[key][0], text=dice.choice(lines).format(place=village.place_name(place) if place else ""), dark=dark)


def seen(village):
    """Everything that you've seen one of them do, and which of them it was."""
    found = {key: number for number, cat in reversed(list(enumerate(village.cats))) for key in cat.get("seen") or []}
    return [dict(key=key, name=name, cat=found.get(key)) for key, (name, _) in DOINGS.items()]


def look(village, number):
    """You went over to have a look at one, so that's another for the list. It only goes down once."""
    if type(number) is not int or not 0 <= number < len(village.cats):
        raise ValueError("there isn’t a cat like that")
    key, cat = doing(village, number)["key"], village.cats[number]
    if all(one["cat"] is None for one in seen(village) if one["key"] == key):
        cat["seen"] = [*(cat.get("seen") or []), key]
        return "new"
    return ""


def tally(village):
    got = sum(one["cat"] is not None for one in seen(village))
    return got, got >= STAR
