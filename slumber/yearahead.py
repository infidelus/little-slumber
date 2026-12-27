"""
What only happens once a year, and when it comes round next.

The noticeboard has a card for each of these, with a date on it, in the order that they
are coming. Two of them keep their dates to themselves: the river, and the electricity.

It also says which of the other cards would be a wasted journey just now, and when to come back.
"""
from datetime import timedelta

from . import bees, conkers, forecast, snails, spy, resolutions, exchange, lambs, hapenny, marking, mole, valentines, rainbow, sticks, sweeping, almanac, bells, bestkept, counter, crib, darts, desk, dominoes, fog, kite, leaks, marsh, sheep, stars, straw, walling

# What the page is called, and how to recognise the day in the almanac.
DAYS = {"wassail": "wassail", "pancakes": "pancake", "eggs": "eggs", "jumble": "jumble", "maypole": "mayday", "bounds": "bounds", "sportsday": "sportsday", "fete": "fete", "raft": "rafts", "seaside": "seaside",
        "bakeoff": "bakeoff", "callers": "halloween", "bonfire": "bonfire", "football": "boxing", "panto": "panto"}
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


def shut(village):
    """The cards that can't be done at this very moment, and when they can."""
    def going(game):
        return bool(game and not game["done"])

    quiet = bool(dominoes._why_not(village))
    checks = (("mole", not mole.is_open(village), "When the ground is softer" if mole.season(village) else "From late January"), ("sweeping", not sweeping.season(village), "In the autumn"), ("rainbow", not rainbow.is_out(village), "When the rain stops"), ("fog", not fog.is_open(village), "When it’s foggy"), ("leaks", not leaks.is_open(village), "When it rains"), ("kite", not kite.is_open(village), "On a roof" if kite.lost(village) else "When it is dry, and light"), ("sticks", not sticks.is_open(village), "When it is light, and wet"), ("stars", not stars.is_dark(village), "After dark"), ("desk", not desk.is_open(village), "Back on Thursday"), ("counter", bool(counter._why_not(village)), "When the shop is open"),
              ("marsh", bool(marsh._why_not(village)), "When it is light"), ("walling", bool(walling._why_not(village)), "When it is light"), ("sheep", not sheep.is_open(village), "When it is light"),
              ("bells", bool(bells._why_not(village)), "Not just now"), ("dominoes", quiet and not going(dominoes.current(village)), "When somebody is in"), ("crib", quiet and not going(crib.current(village)), "When somebody is in"),
              ("hapenny", quiet and not going(hapenny.current(village)), "When somebody is in"),
              ("spy", not spy.is_open(village), "On Monday"),
              ("snails", not snails.is_open(village), "In March" if not snails.in_season(village.today()) else "Tomorrow, from nine"),
              ("forecast", not forecast.is_open(village), "From six in the evening"),
              ("bees", not bees.is_open(village), "Tomorrow, from seven"),
              ("exchange", not exchange.is_open(village), "Tomorrow, from seven"),
              ("marking", not marking.is_open(village), "On Monday"),
              ("favours", not village.you, "When you live here"),
              ("cottage", not village.you, "When you live here"),
              ("garden", not village.you, "When you live here"),
              ("conkers", not conkers.is_open(village), "In September" if not conkers.in_season(village.today()) else "Tomorrow, from nine"),
              ("company", not village.you, "When you live here"),
              ("darts", darts._stolen(village) or quiet and not going(darts.current(village)), "Stolen" if darts._stolen(village) else "When somebody is in"))
    return {page: when for page, is_shut, when in checks if is_shut}
