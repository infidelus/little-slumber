"""
Puddles, and what comes after them.

The village keeps no record of how wet it is. That is worked out from the weather: the puddles fill
while it rains, and dry up afterwards, and the children come out to jump in them.

A rainbow needs the rain to have just gone and the sun to be low. When the sun is more than 42 degrees
up, there is no rainbow to be seen from the ground, which is why there is never one at noon in June:
it comes in the late afternoon instead, when the sun has come down far enough.

You can go to the end of it. It moves, as they do, but not for ever.
"""
import math
import random

from . import almanac, heavens, resident

DAY = 1440
WET = {"drizzle": .55, "rain": .9, "storm": 1}
DRY = ("clear", "cloud", "wind")
FILLS, DRIES = 90, 300         # minutes
HIGHEST = 42                   # degrees: any higher, and there is no rainbow
LASTS = 120
LUCK = .6                      # not every time, or nobody would look up
MOVES = 3                      # how often the end of it gets up and goes
JUMPING = "jumping in puddles"
ENDS = ["green", "wood", "churchyard", "allotments", "field", "pond"]

AWAY = ["It was here. The grass is still slightly orange.", "It has moved. They do that.", "You were nearly standing in it, and then you weren’t.", "It is over there now. It was definitely over here.",
        "Somebody else is looking at you, and from where they are, you’re in it.", "Gone. There is a bit of violet on your sleeve, which will brush off."]
POT = ["fourteen pence, a button and a note that says “IOU one crock of gold”", "a crock. The gold has been collected already, and there is a receipt", "the other glove", "a teaspoon, which the village hall has been looking for since 1987",
       "a sheep, looking pleased", "a pot of gold paint, and a brush that somebody has not washed", "a very small sign, saying “You are here”", "a leprechaun’s hat, size nought", "half a sandwich, still good", "a pot. There is a geranium in it"]
SEEN = ["There was a rainbow over {place}. {name} said that it was a good one, and compared it with others.", "There was a rainbow, and it came down by {place}. {name} went to look, and came back with wet feet.",
        "{name} was the first to see the rainbow over {place}, and would like that written down.", "There was a rainbow over {place}. {name} counted the colours, and there was one missing."]


def _halves(village):
    """What the sky was doing yesterday evening, this morning, and this afternoon."""
    log = village.almanac_log
    return (log[-1]["pm"] if log else "clear"), village.weather["am"], village.weather["pm"]


def wetness(village):
    """How full the puddles are: from 0, when there aren’t any, to 1, when the ducks have noticed."""
    if village.weather["frozen"] or village.weather["snow"]:
        return 0
    level, now = 0, village.minute % DAY
    for sky, length in zip(_halves(village), (11 * 60, min(now, 13 * 60), max(0, now - 13 * 60))):
        full = WET.get(sky, 0)
        level = min(max(full, level), level + length / FILLS) if full else max(0, level - length / DRIES)
    return round(level, 2)


def puddles(village):
    """Where they are, and how big, as [x, y, size]. They are always in the same places, as everybody who lives here knows."""
    wet = wetness(village)
    if wet < .08:
        return []
    return [[x, y, round(size * wet, 2)] for x, y, size in _hollows(village) if size * wet > .12]


def _hollows(village):
    rows, dice, found = village.map.rows(), random.Random(f"hollows {village.seed}"), []
    paths = [(x, y) for y, row in enumerate(rows) for x, tile in enumerate(row) if tile in "#," and 2 < x < len(row) - 3]
    green = village.map.places["green"]
    grass = [(x, y) for y, row in enumerate(rows) for x, tile in enumerate(row) if tile == "g" and abs(x - green["x"]) + abs(y - green["y"]) < 11]
    dice.shuffle(paths)
    dice.shuffle(grass)
    for spots, most in ((grass, 7), (paths, 16)):
        count = 0
        for x, y in spots:
            if count < most and all(abs(x - a) + abs(y - b) > 3 for a, b, _ in found):
                found.append((x, y, round(.55 + dice.random() * .45, 2)))
                count += 1
    return found


# -- jumping in them --------------------------------------------------------------------------
def tempting(village, p):
    """Another thing that somebody with nothing to do could do."""
    age, sky = p.age(village.today()), village.sky()
    if sky not in DRY + ("drizzle",) or village.is_dark() or wetness(village) < .3 or village.weather["temp"] < 4:
        return []
    return [(11 if age < 12 else 3 if age < 16 else .9 if set(p.traits) & {"daring", "dreamy"} else 0, "green", JUMPING)] if age >= 4 else []


def join(village, p, doing):
    """Find them a puddle that nobody else is in."""
    if doing != JUMPING:
        return
    reachable = village.map.directions_to(village.map.places["pub"]["door"])
    taken = {tuple(q.spot) for q in village.living() if q is not p and q.activity == JUMPING}
    green = village.map.places["green"]
    near = sorted((abs(x - green["x"]) + abs(y - green["y"]), x, y) for x, y, _ in puddles(village) if (x, y) in reachable)[:9]
    free = [(x, y) for _, x, y in near if (x, y) not in taken]
    if not free:
        return
    if p.place == "green":
        p.place, p.going = "", "green"
    p.spot = list(free[int(p.id[1:]) % len(free)])
    p.until = min(p.until, village.minute + 40)


# -- the rainbow ------------------------------------------------------------------------------
def _height(village, minute):
    """How high the sun is, near enough, in degrees."""
    today = village.today()
    rise, down = almanac.sun_times(today)
    lean = math.radians(-23.44 * math.cos(2 * math.pi * (today.timetuple().tm_yday + 10) / 365))
    turn, north = math.radians((minute - (rise + down) / 2) / 4), math.radians(heavens.LATITUDE)
    return math.degrees(math.asin(math.sin(north) * math.sin(lean) + math.cos(north) * math.cos(lean) * math.cos(turn)))


def when(village):
    """The minutes of today between which there is a rainbow, or None."""
    before, am, pm = _halves(village)
    rise, down = almanac.sun_times(village.today())
    if village.weather["frozen"] or village.weather["snow"]:
        return None
    if am in WET and pm in DRY:
        start = next((m for m in range(13 * 60 + 5, int(down) - 40) if _height(village, m) < HIGHEST), None)
    elif before in WET and am in DRY:
        start = int(rise) + 45
    else:
        start = None
    if random.Random(f"luck {village.seed} {village.minute // DAY}").random() > LUCK:
        return None
    return None if start is None else (start, min(start + LASTS, int(down) - 5))


def is_out(village):
    hours = when(village)
    return bool(hours) and hours[0] <= village.minute % DAY < hours[1]


def _book(village):
    """Today’s page, without writing anything down."""
    book, day = village.rainbow or dict(day=-1, goes=0, found="", total=0), village.minute // DAY
    return book if book["day"] == day else dict(book, day=day, goes=0, found="")


def _end(village, goes):
    order = [k for k in ENDS if k in village.map.places]
    random.Random(f"rainbow {village.seed} {village.minute // DAY}").shuffle(order)
    return order[goes % len(order)]


def on_the_map(village):
    """Which square the end of it is on, and which way it goes from there."""
    if not is_out(village):
        return None
    goes = _book(village)["goes"]
    x, y = village.map.places[_end(village, goes)]["door"]
    hours, now = when(village), village.minute % DAY
    return dict(at=[x, y], way=1 if x < len(village.map.rows()[0]) / 2 else -1, goes=goes, strong=round(min(1, (now - hours[0] + 2) / 12, (hours[1] - now) / 12), 2))


def page(village):
    book, out = _book(village), is_out(village)
    return dict(out=out, goes=book["goes"], found=book["found"], total=book["total"], day=book["day"],
                where=village.place_name(_end(village, book["goes"])) if out else "", wet=wetness(village))


def look(village, day, goes):
    """Go to where the end of it is."""
    if type(day) is not int or type(goes) is not int:
        raise ValueError("that isn’t anywhere")
    book = _book(village)
    if not is_out(village) or day != book["day"]:
        raise ValueError("it has gone. There is only a wet field")
    if book["found"]:
        raise ValueError("you have been to the end of this one")
    if goes != book["goes"]:
        raise ValueError("it isn’t there any more")
    dice = random.Random(f"end {village.seed} {day} {goes}")
    if goes < MOVES:
        book["goes"] += 1
        village.rainbow = book
        return dict(page(village), said=dice.choice(AWAY))
    book["found"], book["total"] = dice.choice(POT), book["total"] + 1
    village.rainbow = book
    who = village.people[village.you["id"]] if village.you else None
    village.tell(f"{who.name if who else 'Somebody'} went to the end of the rainbow, and found {book['found']}.", "village", 5, [who] if who else [])
    if who:
        near = sorted((p for p in village.living() if p is not who and p.place == _end(village, goes)), key=lambda p: int(p.id[1:]))
        if near:
            resident.noticed(village, near[0], 2, "{me} got to the end of the rainbow")
    return dict(page(village), said="It has stopped moving. It looks tired.")


def watch(village):
    """Some of them are worth a line in the news."""
    hours = when(village)
    if not hours or not hours[0] <= village.minute % DAY < hours[0] + 10:
        return
    dice = random.Random(f"seen {village.seed} {village.minute // DAY}")
    outside = [p for p in village.living() if not p.you and p.activity != "asleep" and p.age(village.today()) > 5]
    if outside and dice.random() < .4:
        who = dice.choice(outside)
        village.tell(dice.choice(SEEN).format(place=village.place_name(_end(village, 0)), name=who.name), "nature", 3, [who])
