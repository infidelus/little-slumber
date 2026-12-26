"""
What goes past.

There is one road through the village, and it has a timetable. This works out, from nothing but the
date, the time and the weather, which things are on the road at the moment and how far along they
have got. It never changes anything, so it is the same however often anybody looks.
"""
import random

from . import almanac, flood, words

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
