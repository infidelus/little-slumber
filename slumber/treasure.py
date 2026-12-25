"""
The treasure map, which was behind a picture in the museum.

It has been torn into five strips. Put them in order, and it tells you which door to
start from, and how many paces to go. One pace is one square of the map. Then you dig.
Whoever drew it was no good at finding north, but always knew where the sun was. From
the second map onwards, their legs are not the same length as yours either.

What is buried ends up in the museum. It uses dice of its own, so that nothing else
depends on it.
"""
import math
import random

from . import museum, words

DAY = 1440
FOUND_AT = 11 * 60
FIRST, AGAIN = 2, 45           # days before the first map turns up, and between one and the next
STRIPS, HOLES, SHOWN = 5, 4, 12        # pieces of map, holes that your back will stand in a day, and how many of them show
NEAREST, FURTHEST = 6, 40
WAYS = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}
SAID = {"north": ("north", "with the midday sun warm on my back"), "south": ("south", "with the midday sun in my eyes"),
        "east": ("east", "to where the sun gets up"), "west": ("west", "to where the sun goes to bed")}
DOORS = {"church": "the door where everybody starts to whisper", "pub": "the door I was always asked to leave by", "shop": "the door that goes ting",
         "bakery": "the door that smells best before breakfast", "school": "the door behind which I was taught to count, twice", "hall": "the door that nobody ever has the key to",
         "surgery": "the door you only knock at if something hurts", "farm": "the only front door on the far side of the river"}
LEGS = {"same": "", "short": " I was only small. It took two of my paces to make one of a grown-up’s.", "long": " I have uncommonly long legs. One pace of mine is two of anybody else’s."}
AUTHORS = ["Captain Tull, who went to sea once, for an afternoon", "Admiral Pym, aged seven", "Black-Hearted Beryl, of the Lower Second", "Commodore Fitch, retired from the ferry",
           "One-Eyed Osbert, who had two", "Bosun Mabel Crake, who was never seasick on land", "the Dread Pirate Norris, by permission of Mrs Norris"]
BURIED = [("tin", "A tin with “Treasure” on the lid", "There was a smaller tin inside it. The curator has decided to stop there."),
          ("penny", "A pirate’s fortune", "This is all of it."),
          ("envelope", "A letter in a bottle, without the bottle", "It says: “Whoever finds this owes me sixpence for the map.”"),
          ("telescope", "A brass telescope", "You could see the sea with this, it was said, if somebody would only bring it nearer."),
          ("book", "A ship’s log", "Monday: got into the boat. Monday, later: got out of the boat."),
          ("biscuit", "A ship’s biscuit", "The curator has tried it. The biscuit won."),
          ("teapot", "The silver teapot of legend", "It isn’t silver. It still pours."),
          ("boot", "A left boot, buried with great care", "Nobody knows why. The right one is said to be on another map.")]
RUBBISH = ["Half a brick. You put it back.", "Somebody’s fork, with initials on it that nobody will own up to.", "A worm, which was busy.", "A very old turnip, or a very old hat.", "Clay, and then more clay.",
           "A tent peg.", "A spoon, probably from the hall.", "A marble. It’s a good one, but it isn’t treasure.", "A root, which won.", "The hole that somebody else dug last time."]
WARMTH = [(1.5, "“You’re so close that I can’t look.”"), (3.7, "“Hot,” said {first}. “Very hot. I had better hold your coat.”"), (7.5, "“Warm,” said {first}, over the fence."),
          (15, "“Cold,” said {first}, who was only passing."), (999, "“They’ll be needing that spade at the other end of the village,” said {first}.")]
REFUSED = {"#": "that is the road. There would be a letter", "=": "that is the bridge. People are using it", ",": "that is somebody’s path", "~": "that is water. It fills in again", "g": "nobody digs up the green. There have been wars about less",
           "T": "it is all roots", "f": "the farmer has already dug that", "a": "that is somebody’s vegetables", "^": "those are somebody’s flowers", "B": "that is a building, and there are people in it"}


def _record(village):
    return village.treasure or dict(n=0, due=FIRST, now=None, past=[])


def current(village):
    return village.treasure["now"] if village.treasure else None


def _land(village, x, y):
    """Somewhere that you could dig without anybody minding, and away from the edge of the map."""
    here = village.map
    return 3 <= x < len(here.grid[0]) - 3 and 3 <= y < len(here.grid) - 3 and here.get(x, y) == "." and all(here.get(x + dx, y + dy) != "B" for dx in (-1, 0, 1) for dy in (-1, 0, 1))


def _route(village, dice, legs):
    """A door, four turns, and somewhere to dig at the end of them."""
    here, doors = village.map, [d for d in DOORS if d in village.map.places]
    reach = here.directions_to(here.places["pub"]["door"])
    while True:
        start = dice.choice(doors)
        across, down = dice.choice(("east", "west")), dice.choice(("north", "south"))
        ways = [across, down, across, down] if dice.random() < 0.5 else [down, across, down, across]
        steps = [dict(way=w, n=dice.randint(1, 4) * 2 if legs == "long" else dice.randint(2, 9)) for w in ways]
        x, y = here.places[start]["door"]
        for s in steps:
            x, y = x + WAYS[s["way"]][0] * s["n"], y + WAYS[s["way"]][1] * s["n"]
        if _land(village, x, y) and (x, y) in reach and NEAREST <= math.dist((x, y), here.places[start]["door"]) <= FURTHEST:
            return start, steps, [x, y]


def _words(start, steps, legs, author, dice):
    many = {"same": 1, "short": 2, "long": 0.5}[legs]
    said = []
    for s in steps:
        n = int(s["n"] * many)
        said.append(f"{words.NUMBERS[n] if n <= 12 else n} {'pace' if n == 1 else 'paces'} {dice.choice(SAID[s['way']])}")
    return f"Start at {DOORS[start]}. Go {said[0]}, then {said[1]}, then {said[2]}, and then {said[3]}. Dig.{LEGS[legs]}"


def _find(village):
    record = _record(village)
    n = record["n"]
    dice = random.Random(f"treasure {village.seed} {n}")
    order = random.Random(f"treasure {village.seed}")
    authors, buried = AUTHORS[:], list(range(len(BURIED)))
    order.shuffle(authors)
    order.shuffle(buried)
    legs = "same" if not n else dice.choice(("short", "long"))
    start, steps, spot = _route(village, dice, legs)
    strips = [[i, dice.random() < 0.4] for i in range(STRIPS)]
    while [s[0] for s in strips] == list(range(STRIPS)):
        dice.shuffle(strips)
    author = authors[n % len(authors)]
    village.treasure = dict(record, n=n + 1, now=dict(n=n, day=village.minute // DAY, start=start, spot=spot, author=author, text=_words(start, steps, legs, author, dice), strips=strips, mended=False,
                                                       item=buried[n % len(buried)], holes=[], dug=[0, 0]))
    village.tell("A picture has fallen off the wall of the museum, and there was a map behind it. It is in five pieces, and it has “Dig” written on it.", "village", 5)


def watch(village):
    """Called every ten minutes."""
    record = _record(village)
    if not record["now"] and village.minute % DAY == FOUND_AT and village.minute // DAY >= record["due"]:
        _find(village)


def _map(village):
    now = current(village)
    if not now:
        raise ValueError("there is no map at the moment")
    return now


def mend(village, strips):
    now = _map(village)
    if type(strips) is not list or len(strips) != STRIPS or any(type(s) is not list or len(s) != 2 or type(s[0]) is not int or type(s[1]) is not bool for s in strips):
        raise ValueError("some of the map is missing")
    if strips != [[i, False] for i in range(STRIPS)]:
        raise ValueError("it doesn’t join up yet")
    now["mended"] = True


def _left(village, now):
    return HOLES - (now["dug"][1] if now["dug"][0] == village.minute // DAY else 0)


def dig(village, x, y):
    """One hole. Says what was in it, and whether that was the treasure."""
    now = _map(village)
    if type(x) is not int or type(y) is not int or village.map.get(x, y) is None:
        raise ValueError("that is off the edge of the map")
    if not now["mended"]:
        raise ValueError("nobody can read the map yet")
    ground = village.map.get(x, y)
    if ground != ".":
        raise ValueError(REFUSED[ground])
    if [x, y] in now["holes"]:
        raise ValueError("you have dug there already. That is why there is a hole")
    if _left(village, now) <= 0:
        raise ValueError("your back has had enough for today. The spade will still be there in the morning")
    today = village.minute // DAY
    now["dug"] = [today, HOLES - _left(village, now) + 1]
    now["holes"].append([x, y])
    if [x, y] == now["spot"]:
        return True, _dug_up(village, now)
    dice = random.Random(f"hole {village.seed} {now['n']} {x} {y}")
    able = [p for p in village.living() if village.is_adult(p) and not (p.guest or p.visiting or p.you)]
    away = math.dist((x, y), now["spot"])
    says = next(text for far, text in WARMTH if away <= far)
    if "{first}" in says:
        says = says.format(first=dice.choice(able).first) if able else ""
    return False, f"{dice.choice(RUBBISH)} {says}".strip()


def _dug_up(village, now):
    drawing, name, label = BURIED[now["item"]]
    record, holes, today = village.treasure, len(now["holes"]), village.today()
    record["past"] = (record["past"] + [dict(drawing=drawing, name=name, label=label, author=now["author"], text=now["text"], holes=holes, spot=now["spot"], date=f"{today.day} {today:%B %Y}")])[-12:]
    record["now"], record["due"] = None, village.minute // DAY + AGAIN
    you = village.people[village.you["id"]] if village.you else None
    who = you.name if you else "Somebody with a spade"
    village.tell(f"{who} has dug up what {now['author'].split(',')[0]} buried. It was {name[0].lower() + name[1:]}.", "village", 7, [you] if you else [])
    if village.museum:
        museum._announce(village, drawing, name, label)
    many = "You only had to dig one hole" if holes == 1 else f"It took you {words.NUMBERS[holes] if holes <= 12 else holes} holes"
    return f"The spade hit something, and it went clonk. {many}."


def on_the_map(village):
    """What shows on the grass."""
    now, past = current(village), (village.treasure or {"past": []})["past"]
    return dict(on=bool(now), mended=bool(now and now["mended"]), holes=now["holes"][-SHOWN:] if now else [], done=[p["spot"] for p in past[-3:]])


def page(village):
    now, record = current(village), _record(village)
    past = [dict(p, spot=None) for p in reversed(record["past"])]
    if not now:
        return dict(on=False, past=past)
    return dict(on=True, n=now["n"], mended=now["mended"], strips=now["strips"], text=now["text"], author=now["author"], left=_left(village, now), dug=len(now["holes"]), past=past,
                doors=[dict(key=d, name=village.map.places[d]["name"]) for d in DOORS if d in village.map.places])
