"""
What only happens once a year, and when it comes round next.

The noticeboard has a card for each of these, with a date on it, in the order that they
are coming. Two of them keep their dates to themselves: the river, and the electricity.
"""
from datetime import timedelta

from . import almanac, bestkept, straw

# What the page is called, and how to recognise the day in the almanac.
DAYS = {"wassail": "wassail", "pancakes": "pancake", "eggs": "eggs", "jumble": "jumble", "maypole": "mayday", "bounds": "bounds", "sportsday": "sportsday", "fete": "fete",
        "bakeoff": "bakeoff", "callers": "halloween", "bonfire": "bonfire", "football": "boxing", "panto": "panto"}
VAGUE = {"flood": ((11, 8), (11, 30), "One day in November"), "powercut": ((1, 8), (3, 14), "One evening in the winter")}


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
        if "scarecrows" not in found and straw.is_week(day) and (day.weekday() == 0 or n == 0) and not (n == 0 and day.weekday() == 5 and village.minute % 1440 >= straw.JUDGED):
            found["scarecrows"] = (n, _said(day, today) if day.weekday() == 0 else "This week")
        for page, (first, last, text) in VAGUE.items():
            if page not in found and ((day.month, day.day) == first or n == 0 and first <= (day.month, day.day) <= last):
                found[page] = (n, text)
    return [dict(key=page, date=text, away=n) for page, (n, text) in sorted(found.items(), key=lambda item: (item[1][0], item[0]))]
