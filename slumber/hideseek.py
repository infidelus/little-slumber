"""Hide and seek, with the village children.

There are two ways of playing. On foot, you count to ten on the green, and they go and hide. All of the looking is done
in web/onfoot.js, and this decides who's playing and where they've got to, and remembers your best time.

The other way is from above, on the map, for anybody who'd sooner sit still (see web/hideseek.js). They hide behind the
buildings, and peep out. It isn't how long you take that counts, but how many times you have to look.
"""

import random

from . import onfoot, words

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
    had = dict(dict(begun=0, games=0, best=None), **(village.seek or {}))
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


# -- from above ---------------------------------------------------------------------------------
UP, DOWN = 9 * 60, 21 * 60           # the hours that you can play from the map. It's sitting down, so it can go on for longer
FAR_ENOUGH = 25                      # nobody goes as far as the farm
FLIT = 5                             # how many looks before somebody loses their nerve, and runs for it
NEAR = ((7, "Boiling hot!"), (13, "You’re warm."), (21, "Cold."), (999, "Freezing."))
NOBODY = ["There’s only a cat.", "There’s a bucket, and it isn’t hiding.", "Nobody. Somebody’s left a sandwich.", "There’s a pair of boots, but there’s nobody in them.", "There’s nobody there, and there’s a good deal of nettles.", "Only the bins.", "Nobody. You did hear something, though.",
          "A hen looked at you.", "Nobody. There’s a very good stick.", "There’s somebody’s washing, and it made you jump."]


def _above(village):
    return dict(dict(begun=0, games=0, best=None, star=False, now=None), **((village.seek or {}).get("above") or {}))


def _put_above(village, book):
    village.seek = dict(dict(begun=0, games=0, best=None), **(village.seek or {}))
    village.seek["above"] = book


def _sides(village):
    """Every building that there's room to stand beside: {which one: the sides that you could peep out of}."""
    rows, green, found = village.map.rows(), village.map.places["green"], {}
    for key, p in village.map.places.items():
        if p.get("outdoors") or max(abs(p["x"] + p["w"] / 2 - green["x"]), abs(p["y"] + p["h"] / 2 - green["y"])) > FAR_ENOUGH:
            continue
        foot = p["y"] + p["h"] - 1
        sides = [side for side, x in (("left", p["x"] - 1), ("right", p["x"] + p["w"])) if 0 < x < len(rows[0]) - 1 and rows[foot][x] in ".,g"]
        if sides:
            found[key] = sides
    return found


def _middle(village, key):
    p = village.map.places[key]
    return p["x"] + p["w"] / 2, p["y"] + p["h"] / 2


def _between(village, one, other):
    (a, b), (c, d) = _middle(village, one), _middle(village, other)
    return max(abs(a - c), abs(b - d))


def _shut(village):
    now = village.minute % 1440
    if not UP <= now < DOWN:
        return "nobody’s come out to play yet" if now < UP else "it’s too late, and they’ve all been called in"
    children, grown = players(village)
    return "" if len(children) + len(grown) > 2 else "there’s hardly anybody about to play with"


def begin_above(village):
    why = _shut(village)
    if why:
        raise ValueError(why)
    book = _above(village)
    if book["now"]:
        raise ValueError("they’re all hiding already")
    dice = random.Random(f"hide from above {village.seed} {book['begun']}")
    children, grown = players(village)
    dice.shuffle(children)
    dice.shuffle(grown)
    sides, hid = _sides(village), []
    for p in (children + grown)[:PLAYERS]:
        free = [key for key in sides if all(key != h["place"] for h in hid)]
        apart = [key for key in free if all(_between(village, key, h["place"]) > 7 for h in hid)]
        key = dice.choice(apart or free)
        hid.append(dict(id=p.id, first=p.first, place=key, side=dice.choice(sides[key]), likes=list(p.traits), grown=p.age(village.today()) > 17))
    _put_above(village, dict(book, begun=book["begun"] + 1, now=dict(hid=hid, found=[], looked=[], looks=0, flown=False)))


def _flit(village, now, dice):
    """Somebody loses their nerve, and runs to somewhere else. It might well be somewhere that you've looked."""
    left = [h for h in now["hid"] if h["id"] not in now["found"]]
    who = next((h for h in left if set(h["likes"]) & {"daring", "nosy", "chatty"}), left[-1])
    sides = _sides(village)
    taken = {h["place"] for h in now["hid"]}
    free = [key for key in sides if key not in taken and 6 < _between(village, key, who["place"]) < 24] or [key for key in sides if key not in taken]
    key = dice.choice(free)
    was = [who["place"], who["side"]]
    who.update(place=key, side=dice.choice(sides[key]))
    now["flown"], now["looked"] = True, [k for k in now["looked"] if k != key]
    return dict(id=who["id"], was=was)


def look(village, place):
    """Look round the back of somewhere."""
    book = _above(village)
    now = book["now"]
    if not now:
        raise ValueError("nobody’s hiding")
    if type(place) is not str or place not in _sides(village):
        raise ValueError("there’s nowhere to hide there")
    now = dict(now, hid=[dict(h) for h in now["hid"]], found=list(now["found"]), looked=list(now["looked"]), looks=now["looks"] + 1)
    dice = random.Random(f"look {village.seed} {book['begun']} {now['looks']}")
    here = next((h for h in now["hid"] if h["place"] == place and h["id"] not in now["found"]), None)
    if place not in now["looked"]:
        now["looked"].append(place)
    n = len(now["hid"])
    if here:
        now["found"].append(here["id"])
        said = f"Found you, {here['first']}! “{dice.choice(GROWN_UP if here['grown'] else FOUND)}”"
    else:
        far = min(_between(village, place, h["place"]) for h in now["hid"] if h["id"] not in now["found"])
        said = f"{dice.choice(NOBODY)} {next(shout for near, shout in NEAR if far < near)}"
    ran, over = None, len(now["found"]) == n
    if over:
        record = book["best"] is None or now["looks"] < book["best"]
        few = 2 * n + 2
        said += f" That’s everybody, in {words.NUMBERS[now['looks']] if now['looks'] < len(words.NUMBERS) else now['looks']} looks." + (" You must have been peeping." if now["looks"] <= n + 1 else "")
        book.update(games=book["games"] + 1, best=now["looks"] if record else book["best"], star=book["star"] or now["looks"] <= few)
        for h in now["hid"]:
            if h["id"] in village.people:
                village.people[h["id"]].mood += 4
        if book["games"] == 1:
            last = village.people.get(now["found"][-1])
            village.tell(f"There was a game of hide and seek all over the village. {now['hid'][0]['first'] if not last else last.first} was the last to be found, and says that it was on purpose.", "village", 3, [last] if last else [])
    elif now["looks"] >= FLIT and not now["flown"] and n - len(now["found"]) > 1:
        ran = _flit(village, now, dice)
        said += f" And there goes {next(h['first'] for h in now['hid'] if h['id'] == ran['id'])}, off to somewhere else!"
    _put_above(village, dict(book, now=None if over else now))
    return dict(said=said, found=here["id"] if here else "", over=over, ran=ran)


def call_in(village):
    """Olly olly in come free."""
    book = _above(village)
    if not book["now"]:
        raise ValueError("nobody’s hiding")
    left = [h["first"] for h in book["now"]["hid"] if h["id"] not in book["now"]["found"]]
    _put_above(village, dict(book, now=None))
    return f"You’ve called them all in. {left[0]} says that you’d walked straight past."


def above(village):
    book, places = _above(village), village.map.places
    sides = sorted(_sides(village), key=lambda key: (places[key]["kind"] == "home", places[key]["name"].replace("the ", "")))
    now = book["now"] and dict(book["now"], hid=[{k: w for k, w in h.items() if k != "grown"} for h in book["now"]["hid"]])
    return dict(why="" if now else _shut(village), now=now, places=[[key, places[key]["name"]] for key in sides], games=book["games"], best=book["best"], star=book["star"], few=2 * PLAYERS + 2)


def tally(village):
    book = _above(village)
    return book["games"], book["star"]
