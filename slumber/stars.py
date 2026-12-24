"""
Lying on your back on the green, after dark.

On a clear night somebody takes a blanket out there, and looks up. The sky is the real
one, for the village's own date and time (heavens.py does the sums). The pictures in it
are the village's, and they are drawn on the backs of beer mats, one at a time, for you
to find. You can also make up your own, and wish on a shooting star.

The words are in constellations.py. It uses dice of its own.
"""
import functools
import random
from datetime import date
from pathlib import Path

from . import almanac, constellations as up, eclipses, heavens, telescope, wireless
from .people import JOBS

DAY = 1440
OUT, IN = 20 * 60 + 30, 23 * 60 + 40        # nobody goes out before their tea, and everybody has work in the morning
DARK = -9                      # how far down the Sun has to be before there is much to see
LOW = 5                        # anything lower than this is behind somebody's hedge
JOINS = 4                      # find this many of the stars in a figure, and the rest is obvious
MOST_LINES, MOST_OWN = 12, 12
OFFERED = 6
CLEAR = ("clear", "wind")
MILES = 92.96                  # millions of them, to the Sun


# -- the sky itself --------------------------------------------------------------
@functools.lru_cache(maxsize=1)
def catalogue():
    """Every star that you can see: where it is, how bright, what colour, and its name. The order never changes, because villages remember stars by number."""
    stars = []
    for line in (Path(__file__).parent / "web" / "stars.txt").read_text("utf-8").splitlines():
        if not line.startswith("#"):
            round_, high, bright, colour, name = (line.split(" ", 4) + [""])[:5]
            stars.append((float(round_), float(high), float(bright), colour, name))
    return stars


@functools.lru_cache(maxsize=1)
def _by_name():
    return {star[4]: number for number, star in enumerate(catalogue()) if star[4]}


@functools.lru_cache(maxsize=None)
def joined(key):
    """The lines of a figure, from star to star, by number."""
    figure = next(f for f in up.FIGURES if f["key"] == key)
    return [[_by_name()[name] for name in line.split(", ")] for line in figure["lines"]]


def days(village, minute=None):
    minute = village.minute if minute is None else minute
    day = village.date_of(minute)
    return heavens.days_since_2000(day, minute % DAY, almanac.is_summer_time(day))


def is_dark(village, minute=None):
    return heavens.sun_height(days(village, minute)) < DARK


@functools.lru_cache(maxsize=64)
def dark_from(day):
    """When it is dark enough in the evening, in minutes after midnight."""
    summer = almanac.is_summer_time(day)
    return next((m for m in range(12 * 60, DAY, 5) if heavens.sun_height(heavens.days_since_2000(day, m, summer)) < DARK), DAY - 60)


def compass(bearing):
    return ("north", "north-east", "east", "south-east", "south", "south-west", "west", "north-west")[round(bearing / 45) % 8]


def whereabouts(height, bearing):
    if height > 72:
        return "almost straight up"
    high = "just above the rooftops" if height < 12 else "low down" if height < 26 else "a third of the way up" if height < 38 else "half way up" if height < 55 else "high up"
    return f"in the {compass(bearing)}, {high}"


def _is_up(key, now):
    stars = catalogue()
    return all(heavens.above(stars[n], now)[0] > LOW for n in {n for line in joined(key) for n in line})


# -- the Moon and the planets ----------------------------------------------------
def moon_looks(lit, growing):
    if lit < .03:
        return "a new Moon, with its back to us"
    if lit < .35:
        return "a thin Moon" + (", getting fatter" if growing else ", getting thinner")
    if lit < .65:
        return "half a Moon"
    if lit < .97:
        return "most of a Moon" + (", getting fatter" if growing else ", getting thinner")
    return "a full Moon"


@functools.lru_cache(maxsize=32)
def _wanderers(day, block):
    """What the Moon and the planets are doing, worked out afresh every ten minutes."""
    def at(minute):
        that = date.fromordinal(day.toordinal() + minute // DAY)
        return heavens.days_since_2000(that, minute % DAY, almanac.is_summer_time(that))
    start, found = block * 10, []
    now = at(start)
    steps = [(m, at(m)) for m in range(start, start + DAY, 20)]
    lit, growing = heavens.moon_lit(now)
    shows = [(m, heavens.moon_above(t)[0]) for m, t in steps] if lit >= .03 else []
    place = heavens.moon(now)
    height, bearing = heavens.moon_above(now)
    rises = next((m for (_, before), (m, after) in zip(shows, shows[1:]) if before <= 1 < after), None)
    found.append(dict(name="The Moon", at=place[:2], bright=-12, up=height > 1 and lit >= .03, rises=rises, height=height, bearing=bearing,
                      far=f"{round(place[2] / 1.609344, -3):,.0f} miles", looks=moon_looks(lit, growing), lit=round(lit, 3)))
    for name in heavens.PLANETS:
        *place, bright, lit, away = heavens.planet(name, now)
        height, bearing = heavens.above(place, now)
        visible = [heavens.above(place, t)[0] > 3 and heavens.sun_height(t) < DARK + 2 for m, t in steps]
        found.append(dict(name=name, at=place, bright=bright, up=visible[0], rises=next((m for (m, _), seen in zip(steps, visible) if seen), None),
                          height=height, bearing=bearing, far=f"{round(away * MILES):,} million miles", looks="", lit=lit))
    return [dict(w, asked=start, night=heavens.sun_height(now) < DARK) for w in found]


def wanderers(village, minute=None):
    minute = village.minute if minute is None else minute
    return _wanderers(village.date_of(minute), minute % DAY // 10)


def _line_about(village, w):
    gone = w["rises"] is not None and w["rises"] - w["asked"] > 12 * 60 and w["night"]
    if w["name"] == "The Moon":
        if w["up"]:
            return f"There is {w['looks']}, {whereabouts(w['height'], w['bearing'])}."
        return f"There is {w['looks']}." if w["lit"] < .03 else "The Moon has set." if gone else f"The Moon has not come up yet. Look at about {village.clock(w['rises'])}." if w["rises"] is not None else "The Moon is not up."
    if w["up"]:
        return f"{w['name']} is {whereabouts(w['height'], w['bearing'])}."
    if gone:
        return f"{w['name']} has been and gone tonight."
    return f"You can see {w['name']} from about {village.clock(w['rises'])}." if w["rises"] is not None else f"{w['name']} is too near the Sun to be seen."


def shower(day):
    """The best of the shooting stars at the moment, and how many an hour there would be if everything were perfect."""
    def many(s):
        gap = min(abs((day - date(year, s["month"], s["day"])).days) for year in (day.year - 1, day.year, day.year + 1))
        return s["many"] * 2.718 ** (-gap / s["wide"])
    best = max(up.SHOWERS, key=many)
    return (best, round(many(best), 1)) if many(best) > 5 else (None, 0)


def best_night(day):
    """Whether it is the very night for one of the showers that are worth sitting up for."""
    return next((s for s in up.SHOWERS if (s["month"], s["day"]) == (day.month, day.day) and s["many"] >= 18), None)


# -- who is out there ------------------------------------------------------------
def _dice(village, *what):
    return random.Random(f"stars {village.seed} {' '.join(map(str, what))}")


def _night(minute):
    """Nights are counted from noon, so that one does not turn into another at midnight."""
    return (minute - 12 * 60) // DAY


def _state(village):
    if not village.stars:
        village.stars = dict(who="", found=[], yours=[], named=0, wish=None, coming=[], looked=-1, told=-1)
    return village.stars


def _ordinary(p):
    return p.alive and not (p.guest or p.visiting or p.you)


def _free(p):
    """Somebody has to stay behind the bar."""
    return _ordinary(p) and not (p.job and JOBS[p.job][4] * 60 > OUT)


def stargazer(village):
    """Whoever it is that knows about these things. They are the same person for as long as they will do it."""
    state = _state(village)
    now = village.people.get(state["who"])
    if now and now.alive and _free(now):
        return now
    able = [p for p in village.living() if _free(p) and village.is_adult(p)]
    able.sort(key=lambda p: (-len({"dreamy", "nightowl"} & set(p.traits)), "early" in p.traits, p.born, p.id))
    state["who"] = able[0].id if able else ""
    return able[0] if able else None


def tonight(village):
    """Who will be lying on the green, if it is clear. Sometimes there is company, and on the best nights of the year there is a crowd."""
    first = stargazer(village)
    if not first:
        return []
    night = _night(village.minute)
    dice, others = _dice(village, "company", night), [p for p in village.living() if _free(p) and p is not first and p.age(village.today()) >= 12]
    if best_night(village.date_of(night * DAY + 12 * 60)):
        keen = [p for p in others if {"dreamy", "nightowl", "daring", "nosy"} & set(p.traits)]
        return [first.id] + [p.id for p in dice.sample(keen, min(6, len(keen)))]
    friends = sorted((p for p in others if first.relations.get(p.id, 0) > 30), key=lambda p: (-first.relations[p.id], p.id))[:4]
    return [first.id] + ([dice.choice(friends).id] if friends and dice.random() < .4 else [])


def out_from(day):
    return max(OUT, dark_from(day))


def lying_down(village, p):
    """Where somebody would rather be than in bed, on a night like this: where, doing what, and for how long."""
    now = village.minute % DAY
    if now < OUT - 30 or now > IN - 15 or village.sky() not in CLEAR or p.id not in tonight(village):
        return None
    begins = out_from(village.today())
    if begins > IN - 15:
        return None
    if now < begins:
        return (p.home, "waiting for it to get dark", begins - now) if now >= p.bed * 60 else None
    return "green", "looking at the stars", IN - now


def out_there(village):
    return [p for p in village.living() if p.activity == "looking at the stars" and p.place == "green"]


def watch(village):
    """Called every ten minutes."""
    now, today, state = village.minute % DAY, village.today(), _state(village)
    for wish in [w for w in state["coming"] if village.minute >= w["due"]]:
        state["coming"].remove(wish)
        who = [village.people[i] for i in wish["who"] if i in village.people]
        if wish["key"] in up.WISH_CAME and all(p.alive for p in who):
            names = dict(zip("ab", (p.name for p in who)))
            village.tell(up.WISH_CAME[wish["key"]].format(**names), "village", 4, who=who)
    begins = out_from(today)
    if begins <= now < begins + 10 and village.sky() in CLEAR:
        for i in tonight(village):                     # it is dark at last, so whatever they were doing can wait
            if village.people[i].place:
                village.people[i].until = village.minute
    first = stargazer(village)
    if not first:
        return
    if now == 17 * 60 and best_night(today) and village.weather["pm"] in CLEAR:
        village.tell(up.SHOWER_TONIGHT.format(first=first.name), "nature", 5, who=[first])
    if now == IN - 10 and best_night(today) and first in out_there(village):
        state["told"] = village.minute // DAY
    if now == 8 * 60 + 30 and state["told"] == village.minute // DAY - 1:
        state["told"] = -1
        best = best_night(village.date_of(village.minute - DAY))
        if best:
            village.tell(up.SHOWER_AFTER.format(first=first.name, n=_dice(village, "count", village.minute // DAY).randint(best["many"] // 3, best["many"] * 2 // 3)), "nature", 4, who=[first])


# -- what you can do about it ----------------------------------------------------
def look(village):
    _state(village)["looked"] = _night(village.minute)
    return {}


def looked_tonight(village):
    return (village.stars or {}).get("looked", -1) == _night(village.minute)


def _nothing_to_see(village):
    return village.sky() in up.SOLID or not is_dark(village)


def found(village, key, stars):
    """You have pointed at enough of the stars in a figure for somebody to say what it is."""
    state = _state(village)
    figure = next((f for f in up.FIGURES if f["key"] == key), None)
    if not figure or not isinstance(stars, list) or any(type(n) is not int for n in stars):
        raise ValueError("that is not one of them")
    if key in state["found"]:
        raise ValueError("you have found that one already")
    if _nothing_to_see(village):
        raise ValueError("there is nothing to see at the moment")
    wanted = {n for line in joined(key) for n in line}
    if not set(stars) <= wanted or len(set(stars)) < needed(figure):
        raise ValueError("it does not look much like that")
    state["found"].append(key)
    first = stargazer(village)
    if len(state["found"]) == len(up.FIGURES) and first:
        village.tell(f"{first.name} has run out of beer mats. Every figure in the sky has been found, and the pub would like the rest back.", "village", 5, who=[first])
    if len(state["found"]) == telescope.FIRST and first:
        village.tell(f"{first.name} has carried a telescope out to the green, and is letting other people have a go.", "village", 4, who=[first])
        return dict(told=_about(village, figure), lent=telescope.LENT.format(first=first.first))
    return dict(told=_about(village, figure))


def needed(figure):
    return 1 if figure.get("gather") else min(JOINS, len({n for line in joined(figure["key"]) for n in line}))


def offered(village, turn):
    """Half a dozen things that it might be."""
    state = _state(village)
    crowd = sorted((p for p in village.living() if _ordinary(p)), key=lambda p: p.id)
    dogs = [p.dog for p in crowd if p.dog]
    dice = _dice(village, "names", state["named"], turn)
    names = []
    for pattern in dice.sample(up.OWN_NAMES, len(up.OWN_NAMES)):
        if "{dog}" in pattern and not dogs or "{" in pattern and not crowd:
            continue
        name = pattern.format(dog=dice.choice(dogs) if dogs else "", one=dice.choice(crowd).first, two=dice.choice(crowd).first)
        if name not in [y["name"] for y in state["yours"]]:
            names.append(name)
    return names[:OFFERED]


def make_up(village, lines, name, turn):
    """A constellation of your own."""
    state, many = _state(village), len(catalogue())
    if len(state["yours"]) >= MOST_OWN:
        raise ValueError("the sky is getting rather full. You could rub one out")
    if not isinstance(lines, list) or not 1 <= len(lines) <= MOST_LINES or any(not isinstance(l, list) or len(l) != 2 or any(type(n) is not int or not 0 <= n < many for n in l) or l[0] == l[1] for l in lines):
        raise ValueError(f"it wants at least one line, and not more than {MOST_LINES}")
    if type(turn) is not int or not 0 <= turn < 1000 or name not in offered(village, turn):
        raise ValueError("nobody would call it that")
    state["named"] += 1
    state["yours"].append(dict(id=state["named"], name=name, lines=[list(l) for l in lines], t=village.minute))
    dice, first = _dice(village, "verdict", state["named"]), stargazer(village)
    others = [p for p in village.living() if _ordinary(p) and p is not first]
    if others:
        other = dice.choice(others)
        village.tell(up.OWN_NEWS.format(village=village.names["village"], name=name, other=other.name), "village", 3, who=[other])
    return dict(said=dice.choice(up.OWN_VERDICTS).format(first=first.first if first else "The bench"))


def rub_out(village, number):
    state = _state(village)
    kept = [y for y in state["yours"] if y["id"] != number]
    if type(number) is not int or len(kept) == len(state["yours"]):
        raise ValueError("there is nothing there to rub out")
    state["yours"] = kept
    return dict(said="It has been rubbed out. The stars have been left where they were.")


def _wishes(village):
    """What there is to wish for tonight, and who it is about."""
    crowd = [p for p in village.living() if _ordinary(p) and village.is_adult(p)]
    month, choices = village.today().month, [("fine", [])]
    if month in (12, 1, 2):
        choices.append(("snow", []))
    pairs = [(a.relations.get(b.id, 0) + b.relations.get(a.id, 0), a, b) for i, a in enumerate(crowd) for b in crowd[i + 1:]]
    if pairs:
        _, a, b = min(pairs, key=lambda x: (x[0], x[1].id, x[2].id))
        choices.append(("friends", [a, b]))
    if crowd:
        choices.append(("luck", [min(crowd, key=lambda p: (p.mood, p.id))]))
    return choices + [("secret", [])]


def may_wish(village):
    return not _nothing_to_see(village) and _state(village)["wish"] != _night(village.minute)


def make_a_wish(village, key):
    state = _state(village)
    if not may_wish(village):
        raise ValueError("it is one wish a night, and you need a shooting star")
    chosen = next((who for k, who in _wishes(village) if k == key), None)
    if chosen is None:
        raise ValueError("that is not a thing that you can wish for")
    if key == "fine":
        village.tomorrow.update(am="clear", pm="clear")
    elif key == "snow":
        cold = min(1, village.tomorrow["temp"])
        village.tomorrow.update(am="snow", pm="snow", temp=cold, frozen=cold <= 0, snow=max(village.tomorrow["snow"], min(14, village.weather["snow"] + 8)))
    elif key == "friends":
        village.adjust(chosen[0], chosen[1], 30)
        village.adjust(chosen[1], chosen[0], 30)
    elif key == "luck":
        chosen[0].mood += 25
    state["wish"] = _night(village.minute)
    state["coming"].append(dict(key=key, who=[p.id for p in chosen], due=(village.minute // DAY + 1) * DAY + 9 * 60))
    return dict(said=up.WISHED)


# -- the telescope ---------------------------------------------------------------
def _things(village):
    now = days(village)
    return telescope.places(village, now, wanderers(village), heavens.sun_height(now) > -4, village.sky() in up.SOLID)


def point(village, key):
    """You have looked at something through the telescope."""
    first = stargazer(village)
    if telescope.see(village, _state(village), key, _things(village)) and first:
        village.tell(f"{first.name} has shown you everything that there is to see through a telescope, and has gone in to put the kettle on.", "village", 4, who=[first])
    return {}


def draw(village):
    telescope.draw(village, _state(village), _night(village.minute), days(village), _things(village))
    return {}


# -- the page --------------------------------------------------------------------
def _about(village, figure):
    first = stargazer(village)
    names = dict(first=first.first if first else "somebody", over=wireless.neighbour(village))
    return dict(key=figure["key"], name=figure["name"], story=figure["story"].format(**names), proper=figure["proper"], fact=figure["fact"].format(**names))


def _shape(figure):
    return dict(key=figure["key"], name=figure["name"], lines=joined(figure["key"]), gather=bool(figure.get("gather")), small=bool(figure.get("small")))


def next_dark(village):
    """When it will next be dark enough, as a time on the clock."""
    return village.minute if is_dark(village) else village.minute - village.minute % DAY + dark_from(village.today())


def _greeting(village, first, there):
    if village.sky() in up.SOLID:
        return up.SOLID[village.sky()]
    if not is_dark(village):
        return up.LIGHT.format(at=village.clock(next_dark(village)))
    if not first:
        return ""
    now = village.minute % DAY
    if first in there:
        return up.LYING[first.traits[0]].format(first=first.first)
    if village.sky() in CLEAR and 12 * 60 < now < out_from(village.today()):
        return up.NOT_YET.format(first=first.first, at=village.clock(out_from(village.today())))
    return up.GONE_IN.format(first=first.first)


def page(village, turn=0):
    state, now, there, first = _state(village), days(village), out_there(village), stargazer(village)
    falling, many = shower(village.date_of(_night(village.minute) * DAY + 12 * 60))
    left = [f for f in up.FIGURES if f["key"] not in state["found"]]
    mats = [] if _nothing_to_see(village) else [dict(_shape(f), mat=f["mat"], needed=needed(f)) for f in left if _is_up(f["key"], now)]
    sun, soon = heavens.sun(now), now + 1 / 24
    return dict(t=village.minute, days=now, latitude=heavens.LATITUDE, longitude=heavens.LONGITUDE, sky=village.sky(), solid=village.sky() in up.SOLID, dark=is_dark(village), sun=sun,
                moon=list(heavens.moon(now)) + list(heavens.moon_lit(now)), soon=[heavens.sun(soon), heavens.moon(soon)], shadow=round(heavens.shadow_wide(now), 4), eclipse=eclipses.page(village),
                scope=telescope.page(village, state, _night(village.minute), now, _things(village), first.first if first else "Somebody"), wanderers=[dict(name=w["name"], at=w["at"], bright=w["bright"], up=w["up"], far=w["far"], looks=w["looks"], text=_line_about(village, w)) for w in wanderers(village)],
                greeting=_greeting(village, first, there), cloudy=up.CLOUDY if village.sky() == "cloud" else "", waits=max(0, next_dark(village) - village.minute),
                who=dict(id=first.id, name=first.name, first=first.first, there=first in there) if first else None, there=[dict(id=p.id, name=p.name, coat=p.coat) for p in there],
                mats=mats, none="" if mats else up.ALL_FOUND if not left else up.NONE_UP, total=len(up.FIGURES),
                found=[dict(_shape(f), **_about(village, f)) for key in state["found"] for f in up.FIGURES if f["key"] == key],
                yours=[dict(id=y["id"], name=y["name"], lines=y["lines"]) for y in state["yours"]], room=len(state["yours"]) < MOST_OWN, most=MOST_LINES, names=offered(village, turn),
                shower=dict(name=falling["name"], about=falling["about"], many=many, at=falling["at"]) if falling else None,
                wish=dict(may=may_wish(village), made=state["wish"] == _night(village.minute),
                          choices=[dict(key=key, label=up.WISHES[key].format(**dict(zip("ab", (p.name for p in who))))) for key, who in _wishes(village)]))


def chart(village):
    """Everything that does not change from one minute to the next, so that it only has to be asked for once."""
    return dict(craters=telescope.CRATERS, seas=telescope.SEAS, facts={str(_by_name()[name]): fact for name, fact in up.STARS.items()}, smudges=up.SMUDGES, planets=up.PLANETS, moon=up.MOON,
                people=[dict(id=p.id, name=p.name, born=int(p.born[:4])) for p in sorted(village.living(), key=lambda p: p.name) if not p.guest and not p.visiting])


# -- and on the wireless ---------------------------------------------------------
def up_there(village, start, dice):
    """What Is Up There, for the Local Service. All of it is true."""
    now, sky = days(village, start), village.weather["pm"]
    lines = [up.UP_THERE_START.format(at=village.clock(start)), up.UP_THERE_CLEAR if sky in CLEAR else up.UP_THERE_CLOUD]
    if not is_dark(village, start):
        lines.append(up.UP_THERE_LIGHT)
    seen = wanderers(village, start)
    lines.append(_line_about(village, seen[0]))
    planets = [_line_about(village, w) for w in seen[1:] if w["up"]]
    lines += planets or [up.UP_THERE_NONE]
    ready = [f for f in up.FIGURES if _is_up(f["key"], now)]
    if ready:
        figure, stars = dice.choice(ready), catalogue()
        height, bearing = heavens.above(stars[joined(figure["key"])[0][0]], now)
        lines.append(up.UP_THERE_FIGURE.format(name=figure["name"].replace("The ", "the ", 1), where=whereabouts(height, bearing), proper=figure["proper"]))
    next_one = eclipses.coming(village.date_of(start))
    if next_one and (next_one - village.date_of(start)).days <= 7:
        lines.append(eclipses.page(village)["next"] or eclipses.NOW[eclipses.on(next_one)["kind"]])
    falling, _ = shower(village.date_of(start))
    if falling:
        lines.append(up.UP_THERE_SHOWER.format(shower=falling["name"], about=falling["about"]))
    return lines + [dice.choice(up.UP_THERE_END)]
