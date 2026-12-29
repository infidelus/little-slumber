"""
What only happens once a year, and when it comes round next.

The noticeboard has a card for each of these, with a date on it, in the order that they
are coming. Two of them keep their dates to themselves: the river, and the electricity.

It also says which of the other cards would be a wasted journey just now, and when to come back.
"""
from datetime import timedelta

from . import hideseek, firstfoot, bees, conkers, forecast, snails, spy, resolutions, exchange, lambs, hapenny, marking, mole, valentines, rainbow, sticks, sweeping, almanac, bells, bestkept, counter, crib, darts, desk, dominoes, fog, kite, leaks, marsh, sheep, stars, straw, walling

# What the page is called, and how to recognise the day in the almanac.
DAYS = {"wassail": "wassail", "pancakes": "pancake", "eggs": "eggs", "jumble": "jumble", "maypole": "mayday", "bounds": "bounds", "sportsday": "sportsday", "fete": "fete", "raft": "rafts", "seaside": "seaside",
        "bakeoff": "bakeoff", "callers": "halloween", "bonfire": "bonfire", "football": "boxing", "panto": "panto", "firstfoot": "nye"}
VAGUE = {"tune": ((3, 1), (3, 18), "One morning in March"), "beast": ((9, 24), (10, 6), "One night in the autumn"), "flood": ((11, 8), (11, 30), "One day in November"), "powercut": ((1, 8), (3, 14), "One evening in the winter")}


def _said(day, today):
    away = (day - today).days
    if away == 0:
        return "Today"
    if away == 1:
        return "Tomorrow"
    return f"{day.strftime('%A')} {day.day} {day.strftime('%B')}" if away < 300 or day.year == today.year else f"{day.day} {day.strftime('%B')} {day.year}"


def coming(village):
    """Every card, with its date, soonest first."""
    today, found, keys = village.today(), {}, {event: page for page, event in DAYS.items()}
    for n in range(400):
        day = today + timedelta(days=n)
        for event in almanac.events_on(day):
            page = keys.get(event["key"])
            # Something that finished this morning is a year away.
            if page and page not in found and not (n == 0 and village.minute % 1440 >= event["end"]):
                found[page] = (n, _said(day, today))
        if n == 0 and firstfoot.is_open(village):
            found["firstfoot"] = (0, "Now")
        if "bestkept" not in found and day == bestkept.judging(day.year):
            found["bestkept"] = (n, _said(day, today))
        if "valentines" not in found and (day.month, day.day) == (2, 14):
            found["valentines"] = (n, _said(day, today))
        if "resolutions" not in found and ((day.month, day.day) == (1, 1) or n == 0 and resolutions.is_open(village)):
            found["resolutions"] = (n, _said(day, today) if (day.month, day.day) == (1, 1) else "This week")
        if "lambs" not in found and (day == lambs.muddle(day.year) or n == 0 and lambs.is_open(village)):
            found["lambs"] = (n, _said(day, today) if day == lambs.muddle(day.year) else "This week")
        if "scarecrows" not in found and straw.is_week(day) and (day.weekday() == 0 or n == 0) and not (n == 0 and day.weekday() == 5 and village.minute % 1440 >= straw.JUDGED):
            found["scarecrows"] = (n, _said(day, today) if day.weekday() == 0 else "This week")
        for page, (first, last, text) in VAGUE.items():
            if page not in found and ((day.month, day.day) == first or n == 0 and first <= (day.month, day.day) <= last):
                found[page] = (n, text)
    return [dict(key=page, date=text, away=n) for page, (n, text) in sorted(found.items(), key=lambda item: (item[1][0], item[0]))]


def _light(shut):
    return lambda v: shut(v) and "When it is light"


def _pub(game):
    """There has to be somebody to play, unless you are in the middle of a game already."""
    return lambda v: dominoes._why_not(v) and not _going(game.current(v)) and "When somebody is in"


def _going(game):
    return bool(game and not game["done"])


def _at_home(village):
    return not village.you and "When you live here"


# Whether each card can't be done at this very moment, and when it can: a few words, or nothing if it's open.
SHUT = {
    "mole": lambda v: not mole.is_open(v) and ("When the ground is softer" if mole.season(v) else "From late January"),
    "sweeping": lambda v: not sweeping.season(v) and "In the autumn",
    "rainbow": lambda v: not rainbow.is_out(v) and "When the rain stops",
    "fog": lambda v: not fog.is_open(v) and "When it’s foggy",
    "leaks": lambda v: not leaks.is_open(v) and "When it rains",
    "kite": lambda v: not kite.is_open(v) and ("On a roof" if kite.lost(v) else "When it is dry, and light"),
    "sticks": lambda v: not sticks.is_open(v) and "When it is light, and wet",
    "stars": lambda v: not stars.is_dark(v) and "After dark",
    "desk": lambda v: not desk.is_open(v) and "Back on Thursday",
    "counter": lambda v: counter._why_not(v) and "When the shop is open",
    "hideseek": _light(hideseek._shut),
    "marsh": _light(marsh._why_not),
    "walling": _light(walling._why_not),
    "sheep": _light(lambda v: not sheep.is_open(v)),
    "bells": lambda v: bells._why_not(v) and "Not just now",
    "dominoes": _pub(dominoes),
    "crib": _pub(crib),
    "hapenny": _pub(hapenny),
    "spy": lambda v: not spy.is_open(v) and "On Monday",
    "snails": lambda v: not snails.is_open(v) and ("Tomorrow, from nine" if snails.in_season(v.today()) else "In March"),
    "conkers": lambda v: not conkers.is_open(v) and ("Tomorrow, from nine" if conkers.in_season(v.today()) else "In September"),
    "forecast": lambda v: not forecast.is_open(v) and "From six in the evening",
    "bees": lambda v: not bees.is_open(v) and "Tomorrow, from seven",
    "exchange": lambda v: not exchange.is_open(v) and "Tomorrow, from seven",
    "marking": lambda v: not marking.is_open(v) and "On Monday",
    "favours": _at_home,
    "cottage": _at_home,
    "garden": _at_home,
    "company": _at_home,
    "darts": lambda v: "Stolen" if darts._stolen(v) else _pub(darts)(v),
}


def shut(village):
    """The cards that can't be done at this very moment, and when they can."""
    found = {page: why(village) for page, why in SHUT.items()}
    return {page: when for page, when in found.items() if when}
