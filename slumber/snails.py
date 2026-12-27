"""The snail race.

There is a damp cloth on the table outside the pub, with a small circle on it and a big one. Six snails start on the
small one, pointing outwards. The first to reach the big one wins, and the winner gets the lettuce.

Every snail has a way of going about it, which lasts for the year. One goes straight. One goes fast, and then has a
sleep. One is only interested in the others. You can back one of them, and put down one leaf, anywhere on the edge.
They can all smell it, so it matters who is pointing at it already, and who will have to turn round.

The browser is sent a film of what happened. It uses dice of its own, so that nothing else depends on it.
"""

import math
import random

from . import resident

DAY = 1440
OPENS = 9 * 60
STARTS, STOPS = (3, 15), (10, 31)                  # they spend the winter in a flowerpot
START, EDGE = 20, 100                              # how big the circles are
STEP, LONGEST = .25, 24                            # seconds of film
SPOTS = 12                                         # where a leaf can go, like a clock
FORM = 6                                           # how many races are in the book
WET = ("drizzle", "rain", "storm", "snow")
WINS = 5                                           # for a star
QUIET = 9                                          # days before you are in the news about it again

# How each of them goes about it, and what people say about that.
HABITS = {
    "steady": "Goes straight, and does not look about. A leaf on one side is a great nuisance.",
    "sprint": "Goes off like a rocket, and then has a lie-down.",
    "wander": "Very quick, and has no idea where the edge is.",
    "friendly": "Likes company, and goes wherever the nearest one is going.",
    "greedy": "Would cross a motorway for a leaf. Can’t see the point otherwise.",
    "damp": "Hopeless on a dry day. On a wet one, stand back.",
}
NAMES = ["Thunder", "Gerald", "The Duchess", "Lettuce Pray", "Quick Brian", "Slowcoach", "Night Mail", "Mrs Trellis", "Flash", "The Vicar’s Regret", "Escargone", "Turbo", "Old Reliable", "Barbara", "Slime Minister",
         "Moss", "The 8.15", "Persephone", "Bolt", "Second Post", "Kevin", "Shell We Dance", "Little Dorrit", "Hurry Up Harry"]
SHELLS = ["#c4553f", "#3d6690", "#d9a43c", "#6d8f4e", "#8a5a83", "#e6dcc4"]

WON = ["{s} has won, and doesn’t know. Somebody has told {s}, and it has made no difference.", "{s} has won, by a neck. It is hard to say how much of a snail is neck.", "{s} was first over the line, and has started on the lettuce.",
       "It was {s}, from the beginning. Four people were holding their breath, and one had to sit down.", "{s} has won. There was no need for a photograph."]
YOURS = ["Yours! You have been asked not to shout.", "Yours, and you always said so.", "That was yours. You have been given a button.", "Yours. People want to know what you said to it."]
SECOND = ["Yours was second, and closing.", "Yours came second. There was some talk of the wind."]
LAST = ["Yours was last, and is still going.", "Yours came last, but had the nicest time.", "Yours was last. It went to look at a crumb."]
OTHER = ["Yours came {n}.", "Yours came {n}, and says that it was the cloth."]
NTH = ["first", "second", "third", "fourth", "fifth", "sixth"]
NEWS = "{you} has backed the winner at the snail racing {n} times this year. The snails have been asked if they know anything."
AWAKE = "The snails have woken up, and there is a damp cloth on the table outside the pub. {who} has written their names on the board. The favourite is {s}, who was the first to put an eye out."
CHAMPION = "The last snail race of the year has been run, and the snails have gone back in the flowerpot until March. {s} won {n} of them, and is this year’s champion. There is a cup. {s} has been asleep in it."


def in_season(today):
    return STARTS <= (today.month, today.day) <= STOPS


def _stable(village, year):
    """This year's six, in order: what they are called, and how each goes about it."""
    dice = random.Random(f"snails {village.seed} {year}")
    names, habits = dice.sample(NAMES, len(HABITS)), list(HABITS)
    dice.shuffle(habits)
    return [dict(name=name, habit=habit, shell=shell) for name, habit, shell in zip(names, habits, SHELLS)]


def _lanes(village, year, day):
    """Which way each of them is pointing at the start, as a spot on the edge."""
    lanes = [n * SPOTS // len(HABITS) for n in range(len(HABITS))]
    random.Random(f"snails {village.seed} {year} {day} lanes").shuffle(lanes)
    return lanes


def _bearing(spot):
    """Twelve o'clock is at the top, and it goes round the usual way."""
    return spot * math.tau / SPOTS - math.pi / 2


def _turn(facing, wanted, most):
    """Turn towards something, but only so far."""
    off = (wanted - facing + math.pi) % math.tau - math.pi
    return facing + max(-most, min(most, off))


def race(village, year, day, wet, leaf):
    """Run it. Gives where everybody was at every step, and the order that they finished in."""
    stable, dice = _stable(village, year), random.Random(f"snails {village.seed} {year} {day} race")
    snails = []
    for n, (snail, lane) in enumerate(zip(stable, _lanes(village, year, day))):
        a = _bearing(lane)
        snails.append(dict(n=n, habit=snail["habit"], x=START * math.cos(a), y=START * math.sin(a), a=a, day=dice.gauss(1, .12), swerve=0, nap=dice.uniform(3, 9), lie=dice.uniform(1.5, 4.5), at=None))
    food = None if leaf is None else (EDGE * math.cos(_bearing(leaf)), EDGE * math.sin(_bearing(leaf)))
    film, t = [[_where(s) for s in snails]], 0
    while t < LONGEST and any(s["at"] is None for s in snails):
        t += STEP
        for s in snails:
            wobble, slip = dice.gauss(0, 1), dice.random()       # everybody rolls every time, so that a leaf only changes what a leaf would
            if s["at"] is not None:
                continue
            speed, turn, loose = _way(s, t, wet, food, snails)
            s["swerve"] = s["swerve"] * .8 + wobble * loose
            s["a"] += s["swerve"] * STEP
            if food:
                s["a"] = _turn(s["a"], math.atan2(food[1] - s["y"], food[0] - s["x"]), turn * STEP)
            speed *= s["day"] * (.75 + slip * .5)
            before = math.hypot(s["x"], s["y"])
            s["x"], s["y"] = s["x"] + speed * STEP * math.cos(s["a"]), s["y"] + speed * STEP * math.sin(s["a"])
            far = math.hypot(s["x"], s["y"])
            if far >= EDGE:
                s["at"] = t - STEP + STEP * (EDGE - before) / (far - before)
        film.append([_where(s) for s in snails])
    order = sorted(snails, key=lambda s: (s["at"] is None, s["at"] if s["at"] is not None else -math.hypot(s["x"], s["y"]), s["n"]))
    return film, [s["n"] for s in order]


def _where(s):
    return [round(s["x"], 1), round(s["y"], 1), round(s["a"], 2)]


def _way(s, t, wet, food, snails):
    """How fast this one is going, how keenly it turns to the leaf, and how much it weaves about."""
    habit = s["habit"]
    if habit == "sprint":
        # It lies down somewhere on the way, and sometimes it only just gets there first.
        return (8.8, .06, .06) if t < s["nap"] else (0, 0, 0) if t < s["nap"] + s["lie"] else (6.2, .06, .06)
    if habit == "wander":
        return 7.1, .06, .24
    if habit == "friendly":
        near = min((o for o in snails if o is not s), key=lambda o: (math.hypot(o["x"] - s["x"], o["y"] - s["y"]), o["n"]))
        s["a"] = _turn(s["a"], near["a"], .5 * STEP)
        return 6.2, .06, .08
    if habit == "greedy":
        return (5.75, 1.1, .05) if food else (5.2, 0, .16)
    if habit == "damp":
        return 6.6 if wet else 5.4, .06, .08
    return 5.85, .12, .02


# -- the day ----------------------------------------------------------------------------------
def watch(village):
    """Put the cloth out in the morning. If nobody raced them yesterday, then they did it by themselves."""
    today, day = village.today(), village.minute // DAY
    book = village.snails
    if village.minute % DAY < OPENS or book and book["day"] == day:
        return
    if book and book["order"] is None and book["day"] is not None:
        _finish(book, race(village, book["year"], book["day"], book["wet"], None)[1])
    if not in_season(today):
        if book and book["day"] is not None:
            wins = book["wins"]
            best = max(range(len(wins)), key=lambda n: (wins[n], -n))
            if sum(wins) > 20:                                    # otherwise it was hardly a season
                village.tell(CHAMPION.format(s=_stable(village, book["year"])[best]["name"], n=wins[best]), "sport", 5, [])
            book.update(day=None, order=None)
        return
    if not book or book["year"] != today.year:
        book = village.snails = dict(year=today.year, day=None, order=None, wet=False, mine=None, leaf=None, form=[], wins=[0] * len(HABITS), backed=0, right=book["right"] if book else 0, raced=book["raced"] if book else 0, told=book["told"] if book else -99)
        for n in range(FORM):                                     # what they did in practice
            book["form"].append(race(village, today.year, f"practice {n}", n % 3 == 0, None)[1])
        if (today.month, today.day) == STARTS:
            grown = sorted((p for p in village.living() if village.is_adult(p) and not (p.guest or p.visiting or p.you)), key=lambda p: p.id)
            who = random.Random(f"snails {village.seed} {today.year} board").choice(grown) if grown else None
            if who:
                village.tell(AWAKE.format(who=who.name, s=_stable(village, today.year)[book["form"][-1][0]]["name"]), "sport", 5, [who])
    book.update(day=day, order=None, mine=None, leaf=None, wet=village.weather["am"] in WET)


def _finish(book, order):
    book["order"] = order
    book["form"] = (book["form"] + [order])[-FORM:]
    book["wins"][order[0]] += 1


def _today(village):
    book = village.snails
    return bool(book) and book["day"] == village.minute // DAY


def is_open(village):
    return _today(village) and village.snails["order"] is None


def back(village, mine, leaf):
    """Choose one, put a leaf down or don't, and let them go."""
    if type(mine) is not int or not 0 <= mine < len(HABITS):
        raise ValueError("that isn’t one of the snails. It may be a stone")
    if leaf is not None and (type(leaf) is not int or not 0 <= leaf < SPOTS):
        raise ValueError("the leaf has to go on the edge")
    if not is_open(village):
        raise ValueError("they have had their race, and are having a rest" if _today(village) else "there is nobody at the table")
    book = village.snails
    film, order = race(village, book["year"], book["day"], book["wet"], leaf)
    _finish(book, order)
    book.update(mine=mine, leaf=leaf, raced=book["raced"] + 1)
    if order[0] == mine:
        book["right"] += 1
        book["backed"] += 1
        if book["backed"] >= 3 and village.minute // DAY - book["told"] >= QUIET:
            book["told"] = village.minute // DAY
            you = resident.you(village) if village.you else None
            village.tell(NEWS.format(you=you.name if you else "A visitor", n=book["backed"]), "sport", 4, [you] if you else [])
    return dict(film=film, step=STEP, order=order, said=_said(village))


def _said(village):
    book = village.snails
    if not book["order"] or book["mine"] is None:
        return ""
    dice, order = random.Random(f"snails {village.seed} {book['day']} said"), book["order"]
    place = order.index(book["mine"])
    yours = dice.choice({0: YOURS, 1: SECOND, len(order) - 1: LAST}.get(place, OTHER)).format(n=NTH[place])
    return f"{dice.choice(WON).format(s=_stable(village, book['year'])[order[0]]['name'])} {yours}"


def tally(village):
    """How many times you have backed the winner, and whether that is enough for a star."""
    right = village.snails["right"] if village.snails else 0
    return right, right >= WINS


def page(village):
    book = village.snails
    if not _today(village):
        return dict(up=False, asleep=not in_season(village.today()), right=tally(village)[0], raced=book["raced"] if book else 0)
    lanes = _lanes(village, book["year"], book["day"])
    rows = [dict(n=n, name=s["name"], shell=s["shell"], says=HABITS[s["habit"]], lane=lanes[n], wins=book["wins"][n], form=[order.index(n) + 1 for order in book["form"]]) for n, s in enumerate(_stable(village, book["year"]))]
    film = race(village, book["year"], book["day"], book["wet"], book["leaf"])[0] if book["order"] else None
    return dict(up=True, open=is_open(village), film=film, snails=rows, wet=book["wet"], mine=book["mine"], leaf=book["leaf"], order=book["order"], said=_said(village), right=book["right"], raced=book["raced"], need=WINS, spots=SPOTS, start=START, edge=EDGE)
