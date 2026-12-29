"""
Having a nap.

Most of the best days in the village come once a year, and nobody can be expected to sit up for them.
So you can go to sleep, and be woken in time for whichever one you like. Everything else happens
while you are asleep, just as it would have done, and somebody will tell you about it.

You will have a dream, too (see dreams.py), and that is all that the village ever knows about it.
The Keeper, in server.py, does the winding.
"""

from . import hideseek, firstfoot, dreams, beast, crib, darts, dominoes, flood, forecast, hapenny, marsh, powercut, sheep, tin, tune, walling, yearahead

DAY = 1440
LONGEST = 400                  # days, and then you wake up whatever happens
SHEEP = .4                     # how much of a nap is spent counting them
MORNING, EVENING = 9 * 60, 19 * 60 + 30

# How many days early to be woken, because there is something to get ready, and at what time.
# It has to be late enough for there to be something to do when you get there.
WAKE = {
    "wassail": (0, 16 * 60), "pancakes": (0, 10 * 60), "eggs": (0, 9 * 60), "jumble": (0, 14 * 60), "maypole": (0, 9 * 60), "bounds": (0, 10 * 60),
    "bestkept": (9, 9 * 60), "sportsday": (0, 13 * 60 + 30), "fete": (0, 12 * 60), "raft": (5, 9 * 60 + 10), "scarecrows": (0, 8 * 60 + 10), "lambs": (0, 8 * 60 + 10), "valentines": (0, 8 * 60 + 10), "resolutions": (0, 8 * 60 + 10), "seaside": (0, 16 * 60),
    "bakeoff": (5, 8 * 60), "callers": (0, 16 * 60), "bonfire": (7, 9 * 60), "football": (0, 10 * 60), "panto": (0, 18 * 60 + 15), "firstfoot": (0, 20 * 60),
}
# Nobody knows when these will be, so you just wake up when it happens.
# These come and go, and there is no telling when some of them will be back, so somebody goes and looks.
WAITS = ("conkers", "snails", "sweeping", "mole", "rainbow", "fog", "leaks", "kite", "sticks", "stars", "bells", "desk", "counter", "spy", "marking", "bees", "exchange")
OFTEN, MONTH = WAITS[7:], 28                     # the rest of them ought to be back within the week, and if they aren’t, you would want to know
GETTING_UP, TOO_LATE = 8 * 60, 21 * 60           # nobody wants to be woken at midnight, not even for a mole
SECRET = {"flood": lambda v: flood.is_open(v), "powercut": lambda v: powercut.is_out(v), "tune": lambda v: tune.current(v), "beast": lambda v: beast.current(v)}

WOKE = {
    "wassail": "Somebody is going past with a saucepan and a lantern.", "pancakes": "You can smell batter.", "eggs": "There are small voices outside, and one of them has found something.",
    "jumble": "The doors of the hall have just opened, and the queue has elbows.", "maypole": "Somebody is untangling ribbons.", "bounds": "Somebody has handed you a stick.",
    "bestkept": "There is a judge coming in nine days, and the village looks as if it has been asleep as well.", "sportsday": "Somebody has handed you a whistle.", "fete": "They are putting up the bunting, and it is putting up a fight.",
    "raft": "There is a barn door outside the pub, and a sheet of paper for names.", "scarecrows": "There is somebody standing in every garden, and they are not moving.", "seaside": "There is sand in your shoes, and everybody is getting back on the coach. Nearly everybody.",
    "bakeoff": "Somebody has found a recipe, and somebody has spilt something on it.", "callers": "It is Hallowe’en, and that was the doorbell.", "bonfire": "There is a guy outside the shop. He hasn’t got a face yet.",
    "football": "It is Boxing Day, and somebody is pumping up a ball, slowly, after all that dinner.", "firstfoot": "It’s New Year’s Eve, and there are six people in the pub, all wondering whose door to go to.", "panto": "Everybody is going to the hall. Oh yes, they are.",
    "resolutions": "Somebody is pinning something to the door of the hall, and somebody else is reading it out.",
    "valentines": "The postie is at the door, holding six pink envelopes a long way away.",
    "tin": "Somebody is stood outside with a spade, looking at a watch.",
    "lambs": "You can hear six sheep, all shouting for somebody different.",
    "flood": "There is a noise like a bath. It is the river.", "powercut": "Something has stopped humming, and you hadn’t noticed that it was humming.", "tune": "Somebody went past just now, and they were humming.",
    "conkers": "Something has bounced off the roof, and off the shed, and off the cat. The conkers are down.", "snails": "Somebody has put a damp cloth on the table outside the pub.", "sweeping": "There are leaves all over the green, and somebody has left a broom where you would see it.",
    "mole": "There is a new molehill on the green, and a small crowd round it.", "rainbow": "Quick. There is a rainbow, and it won’t wait.", "fog": "You looked out of the window, and there wasn’t anything there. It’s foggy.", "leaks": "It’s raining, and the roof of the hall has started. It seems to be in four time.",
    "kite": "It’s dry, and there is a bit of a wind. Something is flapping in the cupboard.", "sticks": "The river is going at a very good speed, and there are plenty of sticks.", "stars": "It’s dark, and somebody has let the stars out.", "bells": "Somebody has unlocked the tower.",
    "desk": "The editor has gone home with a headache, and has left the front page to you.", "counter": "The shop is open, and the shopkeeper would like to sit down.", "spy": "It’s Monday, and there are six new things to look for.", "marking": "It’s Monday, and the news books are in a pile. One of them is sticky.",
    "bees": "Somebody has been round with some news, and the bees haven’t heard it yet.", "exchange": "The telephone exchange is buzzing, and so is everybody on it.",
    "beast": "There was a noise outside. It was probably nothing.", "morning": "It is morning, and somebody has put the kettle on.", "evening": "The lights are on in the pub.", "": "You woke up by yourself.",
}


def _next(village, at):
    """The next time that the clock says that."""
    now = village.minute % DAY
    return village.minute - now + at + (DAY if now >= at else 0)


def choices(village):
    """Everything that you could be woken for, soonest first: {what it is: the minute, or none if nobody knows}."""
    found = {"morning": _next(village, MORNING), "evening": _next(village, EVENING)}
    if tin.due(village):
        found["tin"] = tin.due(village)
    today = village.minute // DAY
    for card in yearahead.coming(village):
        page = card["key"]
        if page in SECRET:
            if not SECRET[page](village):
                found[page] = None
        elif page != "firstfoot" or not firstfoot.is_open(village):
            early, at = WAKE[page]
            until = (today + card["away"] - early) * DAY + at
            if until > village.minute:             # otherwise there is something to do there already
                found[page] = until
    return dict(sorted(found.items(), key=lambda one: (one[1] is None, one[1] or 0)))


def _worth_waiting(village):
    """The pages that are only shut because of the time of day: {page: when to be woken}."""
    now, pages = village.minute % DAY, {}
    if now >= 21 * 60 or now < MORNING:
        pages.update({page: "morning" for page, why in (("hideseek", hideseek.above(village)["why"]), ("marsh", marsh._why_not(village)), ("walling", walling._why_not(village)), ("sheep", not sheep.is_open(village))) if why})
    if village.minute % DAY < forecast.OPENS:
        pages["forecast"] = "evening"
    if dominoes._why_not(village) and not darts._stolen(village):
        pages["darts"] = "evening"
    if dominoes._why_not(village):
        pages.update(dominoes="evening", crib="evening", hapenny="evening")
    waits = {page: page for page in still_shut(village) if page not in pages}
    return {**waits, **{page: when for page, when in pages.items() if not (page in ("dominoes", "crib", "hapenny") and _playing(village, page))}}


def still_shut(village):
    """What you could be woken for as soon as there is some of it: {page: what it says on the card}."""
    return {page: when for page, when in ((page, yearahead.SHUT[page](village)) for page in WAITS) if when}


def _back(village, page):
    """Whether it can be done yet, and it's a decent time to be told so."""
    now = village.minute % DAY
    return now % 10 == 0 and (page == "stars" or GETTING_UP <= now < TOO_LATE) and not yearahead.SHUT[page](village)


def _playing(village, page):
    game = {"dominoes": dominoes, "crib": crib, "hapenny": hapenny}[page].current(village)
    return bool(game and not game["done"])


def page(village):
    cards = {card["key"]: card for card in yearahead.coming(village)}
    rows = []
    for key, until in choices(village).items():
        days = None if until is None else until // DAY - village.minute // DAY
        when = "" if until is None else village.clock(until % DAY)
        rows.append(dict(key=key, days=days, at=when, until=until, date=cards[key]["date"] if key in cards else ""))
    return dict(choices=rows, waiting=_worth_waiting(village), shut=[dict(key=key, when=when) for key, when in still_shut(village).items()])


def begin(village, key):
    """What the Keeper has to remember while you are asleep."""
    found = dict(choices(village), **dict.fromkeys(still_shut(village)))
    if type(key) is not str or key not in found:
        raise ValueError("there is nothing to be woken for")
    until = found[key]
    return dict(key=key, began=village.minute, line=village.counters.get("line", 0), secret=until is None, dream=dreams.begin(village),
                until=until if until is not None else village.minute + (MONTH if key in OFTEN else LONGEST) * DAY)


def over(village, nap):
    if village.minute >= nap["until"]:
        return True
    return bool(nap["secret"] and (_back(village, nap["key"]) if nap["key"] in WAITS else SECRET[nap["key"]](village)))


def _dreamt(village, nap, early):
    """Whether you had got as far as the dream, which comes after the sheep."""
    if not early:
        return True
    return village.minute - nap["began"] >= (DAY if nap["secret"] else (nap["until"] - nap["began"]) * SHEEP)


def woken(village, nap, early):
    """What to say about it afterwards. The dream gets written down."""
    dream = nap["dream"] if _dreamt(village, nap, early) else None
    dreams.remember(village, dream)
    return dict(dream=dream, key="" if early else nap["key"], why=WOKE["" if early or nap["secret"] and village.minute >= nap["until"] else nap["key"]], at=village.clock(village.minute))


def on_the_page(village, nap):
    """For the picture: how far through it you are."""
    whole = nap["until"] - nap["began"]
    return dict(key=nap["key"], dream=nap["dream"] if _dreamt(village, nap, True) else None, days=(village.minute // DAY) - nap["began"] // DAY, part=None if nap["secret"] else round((village.minute - nap["began"]) / whole, 3))
