"""
Your Stars, by somebody in the village who has a gift.

Most horoscopes are written by making them up. This one isn't. The village runs on dice, but
they are dice that always fall the same way from the same place, so it is possible to take a
copy of the whole village, let a week go by in the copy, see what happens to everybody, and
then come back and say so in a mysterious voice. All of it will come true, to the minute.

Unless, that is, you do something. Nothing you do was in the copy, and even a small thing
like posting a letter makes every dice after it fall differently. So the stars are always
right about a village that is left alone, and wrong about one that has you in it. They keep
the score.
"""
import json
import random
from datetime import date

from . import heavens

DAY = 1440
WEEK = 7 * DAY
# The day on which each begins, more or less.
SIGNS = [("Aries", 3, 21), ("Taurus", 4, 20), ("Gemini", 5, 21), ("Cancer", 6, 21), ("Leo", 7, 23), ("Virgo", 8, 23), ("Libra", 9, 23), ("Scorpio", 10, 23),
         ("Sagittarius", 11, 22), ("Capricorn", 12, 22), ("Aquarius", 1, 20), ("Pisces", 2, 19)]
# Where the Sun really is. The signs were handed out more than two thousand years ago, and the sky has slid along since.
REALLY = [("Capricorn", 1, 19), ("Aquarius", 2, 16), ("Pisces", 3, 12), ("Aries", 4, 19), ("Taurus", 5, 14), ("Gemini", 6, 20), ("Cancer", 7, 21), ("Leo", 8, 10), ("Virgo", 9, 16),
          ("Libra", 10, 31), ("Scorpio", 11, 23), ("Ophiuchus", 11, 30), ("Sagittarius", 12, 18)]
PLANETS = ["Mercury", "Venus", "Mars", "Jupiter", "Saturn"]
NOT_SAID = ("farewell", "departure", "mystery", "stranger", "resident", "gossip", "paper", "birthday", "birth")       # some things are better as a surprise

# {a} is whoever it is about, {b} is somebody else, {day} is a day and {at} is a time. None of it says too much.
SAYINGS = {
    "incident": ["Something will happen to {a} on {day}, at {at}. It is not serious. It will be seen.", "{a} should be careful on {day}, at {at}, although it won’t make any difference.", "At {at} on {day}, {a} will do something that gets talked about. The stars have gone quite pink."],
    "bad": ["On {day}, at {at}, {a} will be annoyed by {b}, and will remember it.", "Beware of {b} on {day}, at {at}. This is for {a} in particular."],
    "good": ["On {day}, at {at}, {a} will be glad of {b}.", "{b} will rise in the opinion of {a} on {day}, at {at}. It has been low in the west."],
    "news": ["People will be talking about {a} on {day}, from {at} onwards.", "At {at} on {day}, {a} will be news."],
    "place": ["At {at} on {day}, {a} will be {what}. There is no getting out of it.", "The stars see {a} on {day}, at {at}, {what}. They wish that it was more exciting.", "At {at} on {day}, wherever else {a} means to be, it will be {what}."],
}
NOBODY = "Nobody in the village was born under this one, and so nothing will happen to them."
ONLY_YOU = "This one is yours. The stars can’t see what you are going to do, and have asked you not to do it."
WRONG = ["It did not happen. The stars say that it did, and that nobody noticed.", "It did not happen. Somebody has been meddling.", "It did not happen. {a} has been told to apologise to Saturn.", "It did not happen. The stars were right, and the village was wrong."]
OVER = [
    (1.0, "{by} was right about everything in Your Stars this week, all {of} times. People have started to cross the road."),
    (.6, "{by} was right {right} times out of {of} in Your Stars this week, and is blaming the rest on somebody meddling."),
    (.01, "{by} got {right} out of {of} in Your Stars this week, which is about usual for a horoscope. Something keeps changing the future."),
    (0, "Not one thing in Your Stars came true this week. {by} says that the future was perfectly all right until somebody touched it."),
]


def _under(table, day):
    """Which one a birthday comes under. The list has to be in the order of the year."""
    before = [name for name, month, first in table if (month, first) <= (day.month, day.day)]
    return before[-1] if before else table[-1][0]


def sign(day):
    return _under(sorted(SIGNS, key=lambda s: s[1:]), day)


def really(day):
    """Where the Sun was on that day, as anybody could have seen if it hadn't been so bright."""
    return _under(REALLY, day)


def _day(village, t):
    day = village.date_of(t)
    return f"{day:%A} {day.day} {day:%B}"


def _where(village, p):
    """What somebody is doing, for the kind of thing that can be said in public."""
    if p.activity.startswith("at ") and p.activity != "at work":
        return p.activity
    name = village.place_name(p.place)
    if name.split()[-1].lower() in p.activity.lower():                        # nobody leans on the bridge at the bridge
        return p.activity
    return f"{p.activity} {dict(green='on', field='in', wood='in', churchyard='in').get(p.place, 'at')} {name}"


# -- looking into the future ------------------------------------------------------
def _look_ahead(village):
    """A copy of the village, a week older, and what everybody was up to in it every ten minutes."""
    copy, seen = type(village).from_dict(json.loads(village.dumps())), {}
    copy.horoscope = None
    copy.run(-copy.minute % 10)
    for _ in range(WEEK // 10 - 1):
        copy.run(10)
        for p in copy.living():
            if p.place and not p.place.startswith("home") and 8 * 60 <= copy.minute % DAY <= 22 * 60 and p.activity != "asleep":
                seen.setdefault(p.id, {}).setdefault((p.place, p.activity), []).append(copy.minute)
    return copy, seen


def _fates(village, copy, seen, p):
    """Everything worth knowing about somebody's week: how much it is worth, and how to tell whether it came true."""
    now, found, later = village.minute, [], copy.people.get(p.id)
    for line in copy.chronicle:
        if line["t"] > now and p.id in line["who"] and line["kind"] not in NOT_SAID:
            found.append((5 if line["kind"] == "incident" else 3, dict(kind="incident" if line["kind"] == "incident" else "news", t=line["t"], key=line["text"])))
    for t, other, amount, what in later.memories if later else []:
        if t > now and amount > -20 and other in village.people:
            found.append((4, dict(kind="good" if amount > 0 else "bad", t=t, key=what, other=other)))
    for (place, activity), times in sorted(seen.get(p.id, {}).items()):
        if place in village.map.places and activity != "at school":
            # The things that somebody only does once are more interesting than the things that they do every day.
            found.append(((.4 if activity == "at work" else 2) / len(times) ** .5, dict(kind="place", t=times[len(times) // 2], key=[place, activity])))
    return found


def cast(village):
    """Have them done. It takes about as long as a week does, for a copy."""
    if is_on(village):
        raise ValueError("the stars have said all that they are going to say until this week is over")
    was, now = village.horoscope or {}, village.minute
    dice = random.Random(f"horoscope {village.seed} {now}")
    adults = [p for p in village.living() if village.is_adult(p) and not (p.guest or p.visiting or p.you)]
    if not adults:
        raise ValueError("there is nobody in the village with a gift")
    by = next((p for p in adults if p.id == was.get("by")), None) or sorted(adults, key=lambda p: ("dreamy" not in p.traits, p.born, p.id))[0]
    copy, seen = _look_ahead(village)
    used, signs, decks = {}, [], {}
    for name in dice.sample([s[0] for s in SIGNS], len(SIGNS)):
        choices = []
        for p in _born_under(village, name):
            if not p.you:
                choices += [(worth / (1 + 2 * used.get(fate["kind"], 0)), p, fate) for worth, fate in _fates(village, copy, seen, p)]
        if not choices:
            continue
        _, p, fate = dice.choices(choices, [c[0] for c in choices])[0]
        kind = fate["kind"]
        used[kind] = used.get(kind, 0) + 1
        if not decks.get(kind):
            decks[kind] = dice.sample(SAYINGS[kind], len(SAYINGS[kind]))
        other = village.people[fate["other"]].first if "other" in fate else ""
        what = _where(village, type("Then", (), dict(place=fate["key"][0], activity=fate["key"][1]))) if kind == "place" else ""
        text = decks[kind].pop().format(a=p.first, b=other, day=_day(village, fate["t"]), at=village.clock(fate["t"]), what=what)
        signs.append(dict(fate, sign=name, who=p.id, text=text[0].upper() + text[1:], true=None, after=""))
    village.horoscope = dict(by=by.id, name=f"Mystic {by.first}", cast=now, until=now + WEEK, signs=signs, right=was.get("right", 0), wrong=was.get("wrong", 0), weeks=was.get("weeks", 0) + 1)
    return {}


def is_on(village):
    return bool(village.horoscope) and village.minute < village.horoscope["until"]


# -- and waiting for it ------------------------------------------------------------
def _came_true(village, fate):
    if fate["kind"] == "place":
        p = village.people.get(fate["who"])
        return bool(p) and p.alive and [p.place, p.activity] == fate["key"]
    if fate["kind"] in ("good", "bad"):
        p = village.people.get(fate["who"])
        return bool(p) and any(m[0] == fate["t"] and m[3] == fate["key"] for m in p.memories)
    return any(line["t"] == fate["t"] and line["text"] == fate["key"] for line in village.chronicle)


def watch(village):
    """Called every ten minutes, after everything else has happened."""
    book = village.horoscope
    if not book or not book["signs"]:
        return
    for n, fate in enumerate(book["signs"]):
        if fate["true"] is None and village.minute >= fate["t"]:
            fate["true"] = _came_true(village, fate)
            book["right" if fate["true"] else "wrong"] += 1
            p = village.people.get(fate["who"])
            if not fate["true"]:
                fate["after"] = WRONG[(n + book["weeks"]) % len(WRONG)].format(a=p.first if p else "Somebody")
            elif fate["kind"] in ("good", "bad"):
                fate["after"] = f"It came true. It was {fate['key']}."
            else:
                fate["after"] = "It came true." if fate["kind"] == "place" else f"It came true. {fate['key']}"
    if village.minute >= book["until"] and not book.get("told"):
        book["told"] = True
        right, of = sum(bool(f["true"]) for f in book["signs"]), len(book["signs"])
        said = next(text for least, text in OVER if right / of >= least)
        village.tell(said.format(by=book["name"], right=right, of=of), "village", 4)


# -- the page ----------------------------------------------------------------------
def _born_under(village, name):
    return sorted((p for p in village.living() if not (p.guest or p.visiting) and sign(date.fromisoformat(p.born)) == name), key=lambda p: (p.first, p.id))


def _dates(n):
    (_, month, first), (_, next_month, last) = SIGNS[n], SIGNS[(n + 1) % 12]
    a, b = date(2023, month, first), date(2023, next_month, last - 1)
    return f"{a.day} {a:%B} to {b.day} {b:%B}"


def wheel(days):
    """How far round the Sun, the Moon and the planets have got, in degrees from the start of Aries. This part is true as well."""
    places = [("The Sun", heavens.sun), ("The Moon", lambda d: heavens.moon(d)[:2])] + [(name, lambda d, name=name: heavens.planet(name, d)[:2]) for name in PLANETS]
    found = []
    for name, place in places:
        at, soon = heavens.along(place(days), days), heavens.along(place(days + 1), days + 1)
        found.append(dict(name=name, at=round(at, 2), sign=SIGNS[int(at // 30)][0], backwards=(soon - at + 180) % 360 < 180))
    return found


def page(village):
    book, days = village.horoscope, heavens.days_since_2000(village.today(), village.minute % DAY)
    fates = {f["sign"]: f for f in book["signs"]} if book else {}
    signs = []
    for n, (name, _, _) in enumerate(SIGNS):
        born, fate = _born_under(village, name), fates.get(name)
        text = fate["text"] if fate else ONLY_YOU if any(p.you for p in born) else NOBODY
        signs.append(dict(name=name, dates=_dates(n), who=[dict(id=p.id, name=p.name) for p in born], text=text if book else "", true=fate["true"] if fate else None, after=fate["after"] if fate else "",
                          snake=[p.first for p in born if really(date.fromisoformat(p.born)) == "Ophiuchus"]))
    moved = sum(sign(date.fromisoformat(p.born)) != really(date.fromisoformat(p.born)) for p in village.living())
    return dict(on=is_on(village), by=book["name"] if book else "", cast=_day(village, book["cast"]) if book else "", until=_day(village, book["until"]) if book else "", signs=signs, wheel=wheel(days),
                right=book["right"] if book else 0, wrong=book["wrong"] if book else 0, moved=moved, people=len(village.living()))
