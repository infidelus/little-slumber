"""
What goes past.

There is one road through the village, and it has a timetable. This works out, from nothing but the
date, the time and the weather, which things are on the road at the moment and how far along they
have got. The second half is about the people who use it: some of them go to town
on the bus, and anybody might want an ice cream.
"""
import math
import random
from collections import deque

from . import flood
from .people import JOBS

DAY = 1440
EAST, WEST = 1, -1
STOP_AT = .46                  # how far along the road the bus stop is: beside the green
MON_SAT, ANY = (0, 1, 2, 3, 4, 5), (0, 1, 2, 3, 4, 5, 6)

# What it is called; the days that it comes (Monday is 0) and the times; which way it goes; how many
# minutes it takes to get through the village; how long it stops for; and what there is to be said about it.
THINGS = {
    "milk": dict(name="The milk float", days=MON_SAT, times=[(5 * 60 + 35, EAST)], takes=60, stops=4,
                 about="It has a top speed of twelve miles an hour, and nobody has ever dared to find out whether that is true."),
    "bus": dict(name="The bus", days=MON_SAT, times=[(8 * 60 + 10, EAST), (12 * 60 + 40, WEST), (17 * 60 + 20, EAST)], takes=30, stops=5, late=17,
                about="Three times a day, and not on a Sunday. The times are what it hopes."),
    "bins": dict(name="The bin lorry", days=(3,), times=[(7 * 60 + 15, WEST)], takes=45, stops=6,
                 about="On a Thursday. Everybody puts the bin out on Wednesday night, looks at what next door has put out, and changes it."),
    "library": dict(name="The mobile library", days=(2,), times=[(10 * 60 + 30, EAST)], takes=34, stops=75,
                    about="On a Wednesday, beside the green, for an hour and a quarter. It has two hundred books, and one of them is always out."),
    "ices": dict(name="The ice-cream van", days=ANY, times=[(14 * 60 + 45, WEST)], takes=34, stops=60,
                 about="In June, July and August, when it is warm and dry. It has been asked not to play the tune, because the dogs join in."),
    "tractor": dict(name="The tractor", days=(1, 4), times=[(9 * 60 + 40, EAST), (15 * 60 + 30, WEST)], takes=80, stops=0,
                    about="In the spring, and at harvest. The car behind it is going to be late, and has been behind it since Great Huffing."),
    "gritter": dict(name="The gritter", days=ANY, when="Whenever it snows", times=[(18 * 60 + 30, EAST)], takes=26, stops=0,
                    about="When there is snow. It is called Gritney, and there was a vote."),
}


def _comes(village, kind):
    """Whether it is the time of year for it, and the weather. The timetable sees to the day of the week."""
    month, sky = village.today().month, village.sky()
    if kind == "ices":
        return month in (6, 7, 8) and village.weather["temp"] >= 17 and sky in ("clear", "cloud", "wind")
    if kind == "tractor":
        return month in (3, 4, 8, 9, 10)
    if kind == "gritter":
        return bool(village.weather["snow"])
    return True


def _holiday(day):
    return (day.month, day.day) in ((12, 25), (12, 26), (1, 1))


def _late(village, day, start, most):
    """The bus. It is on time about as often as you would think."""
    return max(0, random.Random(f"late {village.seed} {day} {start}").randrange(-3, most)) if most else 0


def _closed(village):
    """Nothing can get over the bridge while the river is."""
    return bool(flood.current(village))


def on_the_road(village):
    """Everything that is going past: what, which way, how far along (from 0 to 1) and how fast, as a share of the road each minute."""
    today, now, found = village.today(), village.minute % DAY, []
    if _closed(village) or _holiday(today):
        return found
    for kind, thing in THINGS.items():
        if today.weekday() not in thing["days"]:
            continue
        for start, way in thing["times"]:
            late = _late(village, village.minute // DAY, start, thing.get("late", 0))
            gone, halfway = now - start - late, thing["takes"] * (STOP_AT if way == EAST else 1 - STOP_AT)
            if not 0 <= gone < thing["takes"] + thing["stops"] or not _comes(village, kind):
                continue
            stopped = halfway <= gone < halfway + thing["stops"]
            along = halfway if stopped else gone if gone < halfway else gone - thing["stops"]
            found.append(dict(kind=kind, way=way, along=round(along / thing["takes"], 4), pace=0 if stopped else round(1 / thing["takes"], 5), late=late))
    return found


def bins(village):
    """The bins that are out by the gates, from Wednesday night until the lorry has been, and which colour each of them is."""
    now, today = village.minute % DAY, village.today()
    if not (today.weekday() == 2 and now >= 18 * 60 or today.weekday() == 3 and now < 7 * 60 + 50) or _closed(village):
        return {}
    day = village.minute // DAY + (today.weekday() == 2)
    right, found = ("green", "grey")[day // 7 % 2], {}
    for home in sorted({p.home for p in village.living() if p.home and p.home.startswith("home")}):
        dice = random.Random(f"bin {village.seed} {day} {home}")
        out = 18 * 60 + dice.randrange(240)
        if today.weekday() == 3 or out <= now:
            found[home] = right if dice.random() > .12 else ("grey" if right == "green" else "green")
    return found


def _clock(minute):
    return f"{(minute // 60 - 1) % 12 + 1}.{minute % 60:02d}{'am' if minute < 720 else 'pm'}"


def _days(days):
    names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    return "Monday to Saturday" if days == MON_SAT else "Every day" if days == ANY else " and ".join(f"{names[d]}s" for d in days)


def page(village):
    """The timetable, which is on the bus stop, behind some glass that somebody has written on."""
    today, passing, day = village.today(), {t["kind"]: t for t in on_the_road(village)}, village.minute // DAY
    rows = []
    for kind, thing in THINGS.items():
        there = passing.get(kind)
        due = not _closed(village) and not _holiday(today) and today.weekday() in thing["days"] and _comes(village, kind)
        left = [start for start, _ in thing["times"] if start + _late(village, day, start, thing.get("late", 0)) > village.minute % DAY]
        note = ("It is beside the green now." if there and not there["pace"] else "It is going past now." if there else f"Due at {_clock(left[0])}." if due and left else "It has been, today." if due else "")
        if kind == "bus" and due and left and not there and village.minute % DAY > left[0]:
            note = f"It was due at {_clock(left[0])}. There is no sign of it."
        rows.append(dict(kind=kind, name=thing["name"], days=thing.get("when") or _days(thing["days"]), times=[_clock(start) for start, _ in thing["times"]], about=thing["about"], note=note, here=bool(there)))
    return dict(rows=rows, closed="The river is over the bridge, and nothing can get through." if _closed(village) else "Nothing runs today. It is a holiday, and the drivers are asleep in front of the television." if _holiday(today) else "")


# -- the people who use it ---------------------------------------------------------------------
WAITING, IN_TOWN, HOMEWARD = "waiting for the bus", "in town, on the bus", "carrying the shopping home"
MISSED = "watching the bus go"
QUEUES = {"ices": "queueing for an ice cream", "library": "choosing a library book"}
CONE = "eating an ice cream"
WANTED = ["a new kettle", "some light bulbs", "a pair of sensible shoes", "a birthday card", "a mop", "some curtain hooks", "a hat", "a hot-water bottle", "some batteries", "a new plug"]
BOUGHT = ["a trifle bowl", "a garden gnome, reduced", "eleven tea towels", "a set of fish knives", "an umbrella stand, but no umbrella", "a very large cheese", "two left slippers", "a lampshade", "a cactus", "a jigsaw with one piece missing",
          "somebody else's umbrella", "half a dozen buns, now four", "a tin of paint in the wrong green", "a book about owls", "a barometer that says ‘Change’", "a rug, with some difficulty", "a clock that only goes in the evenings", "a hatstand"]
# {a} is whoever went, {x} is what they wanted, and {y} is what they came back with.
SHOPPING = ["{a} went to town on the bus for {x}, and came back with {y}.", "{a} went all the way to town for {x}, and is now the owner of {y}.", "{a} says that {y} will do just as well as {x}.", "The bus has brought back {a}, and {y}. The idea had been {x}.",
            "It was going to be {x}. {a} got off the bus with {y}, and walked home quickly.", "{a} has been to town for {x}, and would rather not talk about {y}.", "{a} went to town for {x}, saw {y}, and says that these things are meant to be.",
            "Everybody on the bus moved up, to make room for {a} and {y}. Nobody mentioned {x}.", "{a} only went to town for {x}. The person in the shop was very persuasive about {y}."]
# {a} was nearly on it.
MISSING_IT = ["{a} ran for the bus. The driver waved.", "{a} missed the bus, and has told the timetable what they think of it.", "{a} got to the stop in time to be splashed by the bus.", "{a} ran after the bus as far as the bridge, and then pretended to be out for a run.",
              "The bus was on time, for once, so {a} missed it.", "{a} missed the bus by one sandwich.", "{a} missed the bus. The driver says that there was a lot of waving, and that it seemed rude not to wave back.",
              "{a} was tying a shoelace when the bus went.", "{a} went back for an umbrella, and missed the bus. It didn’t rain.", "{a} missed the bus, stood there for a bit, and went home as if that had been the plan.",
              "{a} put out a hand for the bus. It was the wrong side of the road.", "{a} missed the bus, and got a lift with a tractor as far as the next gate."]


def _stops(village, kind, turn):
    """When it pulls up beside the green today, and when it goes again."""
    thing = THINGS[kind]
    start, way = thing["times"][turn]
    late = _late(village, village.minute // DAY, start, thing.get("late", 0))
    there = start + late + math.ceil(thing["takes"] * (STOP_AT if way == EAST else 1 - STOP_AT))
    return there, there + thing["stops"]


def _runs(village, kind):
    today = village.today()
    return today.weekday() in THINGS[kind]["days"] and not _closed(village) and not _holiday(today) and _comes(village, kind)


def bus_stop(village):
    """Where the bus stop is, as a square of the map. It is found in the same way as the road is in traffic.js, so that they agree."""
    rows = village.map.rows()
    wide = len(rows[0])
    starts = [(0, y) for y in range(len(rows)) if rows[y][0] in "#="]
    before, queue, end = {s: None for s in starts}, deque(starts), None
    while queue:
        x, y = queue.popleft()
        if x == wide - 1:
            end = (x, y)
            break
        for a, b in ((1, 0), (0, 1), (0, -1), (-1, 0)):
            there = (x + a, y + b)
            if 0 <= there[0] < wide and 0 <= there[1] < len(rows) and rows[there[1]][there[0]] in "#=" and there not in before:
                before[there] = (x, y)
                queue.append(there)
    way = []
    while end:
        way.append(end)
        end = before[end]
    if not way:
        return None
    way.reverse()
    return way[max(0, min(len(way) - 1, round(STOP_AT * (len(way) + 7)) - 4))]       # there are four squares of road off each edge


def _stand(village, p, doing, side):
    """Give somebody a place in the queue, rather than anywhere on the green."""
    if p.place == "green":
        p.place, p.going = "", "green"
    stop = bus_stop(village)
    if not stop:
        return
    reachable = village.map.directions_to(village.map.places["pub"]["door"])
    taken = {tuple(q.spot) for q in village.living() if q is not p and q.activity == doing}
    x, y = stop
    places = [(x + n, y + side) for n in (range(2, 9) if not side else range(-1, 8))]
    free = [s for s in places if s in reachable and s not in taken] or [s for s in places if s in reachable]
    if free:
        p.spot = list(free[0])


def shoppers(village):
    """Who is going to town today, and which bus each of them will come home on. It is the same all day, unless something else turns up."""
    if not _runs(village, "bus"):
        return {}
    today, day = village.today(), village.minute // DAY
    dice, found = random.Random(f"shoppers {village.seed} {day}"), {}
    busy = {i: e["start"] for e in village.events for i in e["going"]}
    for p in sorted(village.living(), key=lambda p: int(p.id[1:])):
        roll, back = dice.random(), 1 if dice.random() < .5 else 2
        works = p.job and today.weekday() in JOBS[p.job][2]
        if roll > .28 or p.age(today) < 18 or works or p.you or p.guest or p.visiting or p.wake > 7.5 or p.bed < 19:
            continue
        if p.id in busy and busy[p.id] < _stops(village, "bus", back)[1] + 45:
            continue
        found[p.id] = back
        if len(found) == 4:
            break
    return found


def _sets_off(village, p):
    """How many minutes they allow. Most people allow plenty, and there is always somebody who can't find a glove."""
    return 30 if random.Random(f"glove {village.seed} {village.minute // DAY} {p.id}").random() > .12 else 2


def in_town(village):
    """Everybody who went on the bus, and has not come back yet."""
    return frozenset(p.id for p in village.living() if p.activity == IN_TOWN)


def going(village, p):
    """The bus comes before most things: where to stand, doing what, and for how long."""
    if p.activity == IN_TOWN:
        return p.home, HOMEWARD, 10
    now = village.minute % DAY
    if not 7 * 60 <= now < 9 * 60 or p.id not in shoppers(village):
        return None
    there, leaves = _stops(village, "bus", 0)
    if not there - _sets_off(village, p) <= now < leaves:
        return None
    return "green", WAITING, leaves - now + 1


def tempting(village, p):
    """What there is on the road that somebody with nothing to do might like, as choices for them to weigh up."""
    if p.activity == QUEUES["ices"] and p.place == "green":
        return [(60, "green", CONE)]                                 # they have got to the front
    now, age, found = village.minute % DAY, p.age(village.today()), []
    for kind, doing in QUEUES.items():
        if _runs(village, kind):
            there, leaves = _stops(village, kind, 0)
            if there - 5 <= now < leaves - 12 and p.activity not in (doing, CONE):
                found.append(((14 if age < 16 else 5) if kind == "ices" else 9 if p.hobby == "poetry" or "shy" in p.traits else 6, "green", doing))
    return found


def join(village, p, doing):
    """Somebody has made up their mind. If it is to queue, find them a place in it."""
    if doing in (*QUEUES.values(), WAITING):
        _stand(village, p, doing, 0 if doing == WAITING else 1)
    if doing in QUEUES.values():
        kind = next(k for k in QUEUES if QUEUES[k] == doing)
        p.until = min(p.until, village.minute + (28 if kind == "ices" else 40), village.minute // DAY * DAY + _stops(village, kind, 0)[1])
    elif doing == CONE:
        p.until = min(p.until, village.minute + 25)


def watch(village):
    """Get people out to the bus, on to it, and off it again."""
    now = village.minute % DAY
    if not 7 * 60 <= now < 9 * 60 or not _runs(village, "bus"):
        return
    there, leaves = _stops(village, "bus", 0)
    if now in (there - 30, there - 2):
        for i in shoppers(village):
            if village.people[i].place and village.people[i].activity != WAITING and now == there - _sets_off(village, village.people[i]):
                village.people[i].until = village.minute
    if now != leaves:
        return
    going_out, midnight, missed = shoppers(village), village.minute - now, []
    for i, back in going_out.items():
        p = village.people[i]
        if p.activity != WAITING:
            continue
        if p.place != "green":
            p.activity = MISSED
            missed.append(p)
            continue
        p.activity, p.until = IN_TOWN, midnight + _stops(village, "bus", back)[0]
    if missed:
        # It happens most weeks, so it isn't always news, and they take turns with the ways of putting it.
        day = village.minute // DAY
        if random.Random(f"nearly {village.seed} {day}").random() < .6:
            village.tell(_turn(village, MISSING_IT, day).format(a=missed[0].name), "village", 2, missed[:1])


def _turn(village, ways, day):
    """One way of putting something. The same one doesn't come round again for as many days as there are ways."""
    order = ways[:]
    random.Random(f"ways {village.seed} {len(ways)}").shuffle(order)
    return order[day % len(order)]


def home_again(village, p):
    """What somebody went for, and what they came back with, which is not always worth mentioning."""
    dice = random.Random(f"shopping {village.seed} {village.minute // DAY} {p.id}")
    if dice.random() < .2:
        said = _turn(village, SHOPPING, village.minute // DAY + int(p.id[1:])).format(a=p.name, x=dice.choice(WANTED), y=dice.choice(BOUGHT))
        village.tell(said[0].upper() + said[1:], "village", 2, [p])
