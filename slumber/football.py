"""
The Boxing Day football match: the Top End of the village against the Bottom End.

Nobody remembers how it began. The match itself plays out without you, but it is
allowed to finish level, and then there are penalties. By that time everybody has had
a large lunch two days running, so you may have to take all of them, and go in goal.

The match uses dice of its own, so that nothing else depends on it.
"""
import random

from . import words

DAY = 1440
WARM = 9 * 60                  # there is a kick-about from nine o'clock
KICKS = 5
ENDS = ("top", "bottom")
ZONES = ("left", "middle", "right")


def _event(village):
    return next((e for e in village.events if e["key"] == "boxing"), None)


def is_today(village):
    return _event(village) is not None


def is_open(village):
    event = _event(village)
    return bool(event) and WARM <= village.minute % DAY < event["end"]


def ends(village):
    """Who lives at which end. Everybody under one roof is on the same side, or there would be no pudding."""
    homes = {}
    for p in village.living():
        if p.home and not p.guest:
            homes.setdefault(p.home, []).append(p)
    order = sorted(homes, key=lambda h: (village.map.places[h]["y"], h))
    total, found, so_far = sum(len(people) for people in homes.values()), dict(top=[], bottom=[]), 0
    for home in order:
        found["top" if so_far < total / 2 else "bottom"] += homes[home]
        so_far += len(homes[home])
    return found


def _player(village, dice, person):
    """How somebody takes a penalty, and which way they fall when they are in goal."""
    favourite = dice.choice(ZONES)
    straight = 0.72 + sum(words.FOOTBALL_STRAIGHT.get(t, 0) for t in person.traits)
    return dict(id=person.id, favourite=favourite, straight=round(min(0.95, max(0.1, straight)), 2),
                says=next((words.FOOTBALL_TALK[t] for t in person.traits if t in words.FOOTBALL_TALK), words.FOOTBALL_SILENT))


def current(village):
    """Today's match, with both sides chosen."""
    if not is_today(village):
        return None
    day = village.minute // DAY
    if not village.football or village.football["day"] != day:
        dice, today = random.Random(f"boxing {village.seed} {day}"), village.today()
        sides = {}
        for end, people in ends(village).items():
            able = [p for p in people if 9 <= p.age(today) <= 75 and not p.you]
            sides[end] = [_player(village, dice, p) for p in dice.sample(able, min(KICKS, len(able)))]
        village.football = dict(day=day, sides=sides, goals=[dice.randint(0, 5), dice.randint(0, 5)], shootout=None,
                                past=(village.football or {}).get("past", []))
    return village.football


def played(village, end, scored, saved):
    """The penalties are over. You took five for your own end, and faced five."""
    if not is_open(village):
        raise ValueError("somebody has gone home with the ball")
    if end not in ENDS or any(type(n) is not int or not 0 <= n <= KICKS for n in (scored, saved)):
        raise ValueError("the referee was not looking")
    game = current(village)
    if game["shootout"]:
        raise ValueError("it has been settled for this year. There is no second leg, though somebody has asked")
    theirs = KICKS - saved
    game["shootout"] = dict(end=end, you=scored, them=theirs)
    how = "won" if scored > theirs else "lost" if scored < theirs else "drew"
    return dict(how=how, you=scored, them=theirs, said=words.FOOTBALL_AFTER[how][min(1, abs(scored - theirs) // 3)])


def result(village):
    """What the news says, and who it is about."""
    game = current(village)
    dice = random.Random(f"whistle {village.seed} {game['day']}")
    (x, y), shoot = game["goals"], game["shootout"]
    winner = "" if x == y else ENDS[x < y]
    if shoot:
        x = y = min(x, y)
        winner = "" if shoot["you"] == shoot["them"] else shoot["end"] if shoot["you"] > shoot["them"] else ENDS[shoot["end"] == "top"]
    players = [village.people[p["id"]] for end in ENDS for p in game["sides"][end] if village.people[p["id"]].alive]
    star = dice.choice(players) if players else None
    text = f"Boxing Day football: the Top End {x}, the Bottom End {y}."
    if shoot:
        who = village.people[village.you["id"]].name if village.you else "a visitor"
        high, low = max(shoot["you"], shoot["them"]), min(shoot["you"], shoot["them"])
        text += f" It went to penalties, and {who} took all of the {shoot['end'].title()} End's. "
        text += f"The {winner.title()} End won them, {high}-{low}." if winner else f"They finished {high}-{low}, and it was too dark to go on, or somebody said so."
    if star:
        text += " " + dice.choice(words.FOOTBALL_NOTES).format(a=star.name)
    game["past"] = (game["past"] + [dict(year=village.today().year, winner=winner, score=[x, y], pens=bool(shoot))])[-30:]
    return text, star


def page(village):
    game = current(village)
    past = (village.football or {}).get("past", [])
    tally = {end: sum(p["winner"] == end for p in past) for end in ENDS}
    if not game:
        return dict(on=False, past=past[::-1], tally=tally)
    people = village.people
    home = next((end for end, found in ends(village).items() if any(p.you for p in found)), "")
    return dict(on=True, open=is_open(village), over=village.minute % DAY >= _event(village)["end"], home=home, shootout=game["shootout"], past=past[::-1], tally=tally,
                sides={end: [dict(p, name=people[p["id"]].name, first=people[p["id"]].first) for p in game["sides"][end] if people[p["id"]].alive] for end in ENDS})
