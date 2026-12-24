"""
Eclipses, and who comes out to look at them.

They are the real ones, on the days when they really happen, as they look from the middle
of England. Now and then the Moon goes in front of the Sun, and takes a bite out of it.
Everybody comes out onto the green with a colander, because you must not look at the Sun,
and every hole in a colander makes a small picture of it on the ground. And now and then
the Moon goes through the shadow of the Earth, and turns the colour of a brick.

The sums are in heavens.py.
"""
import functools
import random
from datetime import date

from . import almanac, heavens

DAY = 1440
CLEAR = ("clear", "wind", "cloud")          # you can see an eclipse through a gap
WORTH = .03                                 # anything less than this, nobody would notice
EARLY, LATE = 7 * 60, 23 * 60 + 30          # nobody is getting out of bed for it
BEFORE, AFTER = 20, 20                      # how long people stand about for, in minutes
LOOKING = {"Sun": "watching the eclipse, with a colander", "Moon": "watching the Moon go dark"}

TOMORROW = {
    "Sun": "There will be an eclipse of the Sun tomorrow. The best of it is at about {at}, when {much} of the Sun will be missing. Nobody is to look at it. {who} says to bring a colander.",
    "Moon": "There will be an eclipse of the Moon tomorrow, and the best of it is at about {at}. You may look straight at this one, says {who}. It is only the Moon.",
}
SEEN = {
    "Sun": "Everybody stood on the green with their backs to the eclipse, looking at the ground. There were {holes} small Suns under {who}’s colander, and every one of them had a bite out of it.",
    "Moon": "The Moon went into the shadow of the Earth, and most of the village went out to see it off. {who} waved. The shadow is round, which settles that.",
}
MISSED = {"Sun": "There was an eclipse of the Sun behind the clouds today. It went rather dark, and {who} said that it often does.",
          "Moon": "There was an eclipse of the Moon tonight, but there was a cloud in front of it. {who} has written to somebody."}
NOW = {"Sun": "The Moon has started going across the front of the Sun. Do not look straight at it. Look at the ground, underneath a colander.",
       "Moon": "The Moon is in the shadow of the Earth. If it has gone red, that is the light of every sunrise and sunset in the world, all at once."}
NEXT = "The next eclipse that you can see from here is of the {kind}, {when}. The best of it is at about {at}{much}."


def _then(day, minute):
    that = date.fromordinal(day.toordinal() + minute // DAY)
    return heavens.days_since_2000(that, minute % DAY, almanac.is_summer_time(that))


def _height(kind, now):
    return heavens.above(heavens.sun(now), now)[0] if kind == "Sun" else heavens.moon_above(now)[0]


def _amount(kind, now):
    """How much there is to see, from 0 to 1: nothing, if it has set."""
    if _height(kind, now) < 2:
        return 0
    return heavens.sun_covered(now) if kind == "Sun" else max(0, min(1, heavens.moon_shaded(now)))


@functools.lru_cache(maxsize=None)
def on(day):
    """The eclipse on this day, if there is one that can be seen from here. The times are in minutes after midnight."""
    along, off, _ = heavens._moon(_then(day, 12 * 60))
    ahead = (along - heavens._sun_along(_then(day, 12 * 60))) % 360
    if abs(off) > 2.4 or min(ahead, abs(ahead - 180), 360 - ahead) > 8:
        return None
    kind = "Moon" if 90 < ahead < 270 else "Sun"
    much, best = max((_amount(kind, _then(day, m)), -m) for m in range(0, DAY, 5))
    if much < WORTH:
        return None
    best = -best
    if _amount(kind, _then(day, best - 5)) > much or _amount(kind, _then(day, best + 5)) > much:
        return None                                                  # the best of it is on the other side of midnight
    start = end = best
    while _amount(kind, _then(day, start - 5)) > 0:
        start -= 5
    while _amount(kind, _then(day, end + 5)) > 0:
        end += 5
    if kind == "Moon" and much == 1:                                 # it can be right inside for an hour. The best is the middle.
        inside = [m for m in range(start, end + 1, 5) if _amount(kind, _then(day, m)) == 1]
        best = max(0, min(DAY - 5, inside[len(inside) // 2]))
    return dict(kind=kind, start=start, best=best, end=end, much=round(much, 3))


@functools.lru_cache(maxsize=None)
def _in(year):
    first = date(year, 1, 1).toordinal()
    days = [date.fromordinal(n) for n in range(first, date(year + 1, 1, 1).toordinal())]
    return [d for d in days if on(d)]


def coming(day):
    """The next day with an eclipse, counting this one."""
    return next((d for year in range(day.year, day.year + 12) for d in _in(year) if d >= day), None)


def now(village):
    """The eclipse that is going on at this moment, whether or not there is a cloud in the way."""
    today, minute = village.today(), village.minute % DAY
    for day, m in ((today, minute), (date.fromordinal(today.toordinal() - 1), minute + DAY)):
        found = on(day)
        if found and found["start"] <= m <= found["end"]:
            return found
    return None


# -- in the village --------------------------------------------------------------
def _gathering(village):
    """Today's, if it is at a time when people would go out for it."""
    found = on(village.today())
    return found if found and EARLY + BEFORE <= found["best"] <= LATE - AFTER else None


def _keen(village, p, kind):
    if not p.alive or p.guest or p.visiting or p.you or p.age(village.today()) < 4:
        return False
    return kind == "Sun" or p.age(village.today()) >= 8 and bool({"dreamy", "nightowl", "nosy", "daring", "chatty", "kind"} & set(p.traits))


def going(village, p):
    """Everything else can wait: where, doing what, and for how long."""
    found, minute = _gathering(village), village.minute % DAY
    if not found or not found["best"] - BEFORE <= minute < found["best"] + AFTER or village.sky() not in CLEAR or not _keen(village, p, found["kind"]):
        return None
    return "green", LOOKING[found["kind"]], found["best"] + AFTER - minute


def _name(village):
    adults = sorted((p for p in village.living() if village.is_adult(p) and _keen(village, p, "Sun")), key=lambda p: p.id)
    return random.Random(f"eclipse {village.seed} {village.today()}").choice(adults) if adults else None


def much_of(amount):
    return "all" if amount > .99 else "nearly all" if amount > .85 else "three quarters" if amount > .7 else "more than half" if amount > .55 else "half" if amount > .45 else "nearly half" if amount > .38 else "a third" if amount > .28 else "a quarter" if amount > .2 else "a small piece"


def watch(village):
    """Called every ten minutes."""
    minute, today = village.minute % DAY, village.today()
    if minute == 17 * 60:
        tomorrow = on(date.fromordinal(today.toordinal() + 1))
        who = _name(village)
        if tomorrow and who and EARLY + BEFORE <= tomorrow["best"] <= LATE - AFTER:
            village.tell(TOMORROW[tomorrow["kind"]].format(at=village.clock(tomorrow["best"]), much=much_of(tomorrow["much"]), who=who.name), "nature", 7, who=[who])
    found = _gathering(village)
    if not found:
        return
    if 0 <= minute - (found["best"] - BEFORE) < 10 and village.sky() in CLEAR:
        for p in village.living():
            if _keen(village, p, found["kind"]) and p.place:          # whatever they were doing, they stop
                p.until = village.minute
    if 0 <= minute - (found["best"] + AFTER) < 10:
        who = _name(village)
        if who:
            words = SEEN if village.sky() in CLEAR else MISSED
            village.tell(words[found["kind"]].format(who=who.name, holes=random.Random(village.minute).randrange(90, 220)), "nature", 7, who=[who])


def page(village):
    """What is said about it on the page about the sky."""
    found, day = now(village), coming(village.today())
    if day == village.today() and not found and on(day)["end"] < village.minute % DAY:
        day = coming(date.fromordinal(day.toordinal() + 1))
    text = ""
    if day:
        that = on(day)
        when = "today" if day == village.today() else "tomorrow" if day.toordinal() == village.today().toordinal() + 1 else f"on {day.day} {day:%B %Y}"
        much = f", when {much_of(that['much'])} of the Sun will be missing" if that["kind"] == "Sun" else ", and it will go right into the shadow" if that["much"] == 1 else ", when the shadow will cover part of it"
        text = NEXT.format(kind=that["kind"], when=when, at=village.clock(that["best"]), much=much)
    return dict(now=found and dict(kind=found["kind"], text=NOW[found["kind"]], clear=village.sky() in CLEAR), next="" if found else text)
