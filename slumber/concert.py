"""
The band on the green, on Sunday afternoons in summer.

The bandstand comes out of a van on Sunday morning, and goes back into it on Sunday night.
The band plays the village tune, if there is one, and three others that everybody knows.
Anybody may pick up the baton. The band follows it exactly, which is not always a kindness.

What they play is made up with dice of its own. The noise is made in web/concert.js.
"""
import random
from datetime import timedelta

from . import band

DAY = 1440
STARTS, ENDS = 15 * 60, 16 * 60 + 30
BEATS = 16                     # to a tune
TAPS = BEATS + 2               # with two for nothing first
QUICKEST, SLOWEST = 40, 30000  # thousandths of a second between one beat and the next
ROW = 28                       # where the stage is, going down the map

VERDICTS = {
    "stopped": ["There was a long pause in the middle, which several people thought was the best part of it.", "You stopped, so they stopped. {p} was left holding a note, and held it."],
    "faster": ["It got quicker, and then quicker than that. {p} finished with a hat on backwards.", "It started as a march and ended as a chase. {p} has asked to sit down."],
    "slower": ["It got slower and slower, like a clock on a Sunday. {p} breathed in twice on the last note.", "By the end you could have made a cup of tea between the beats, and {p} was thinking about it."],
    "steady": ["It was as steady as the church clock, and a good deal steadier than the bus. {p} is astonished.", "It was perfectly in time from one end to the other. {p} says that it has never happened before."],
    "nearly": ["It was very nearly in time, which is as near as this band has been.", "It leaned a little in places, like the church. {p} liked it."],
    "wobbly": ["It went along like a shopping trolley. {p} followed every bit of it, out of loyalty.", "No two beats were the same length. {p} thinks that it may have been jazz."],
}
REPORTS = {
    "stopped": "It stopped halfway, and then didn’t.", "faster": "It was a good deal quicker by the end.", "slower": "It was a good deal slower by the end.",
    "steady": "It was perfectly in time, and nobody has got over it.", "nearly": "It was very nearly in time.", "wobbly": "Some people think that it was jazz.",
}
WET = ["{n} people listened to the band on the green, in the rain. {a} put up an umbrella, and was asked to hold it in time.", "It rained on the band, or it would have done, but there is a roof. It rained on the {n} people who had come to listen."]
DRY = ["{n} people listened to the band on the green. {a} sang along, and was the only one.", "{n} people came to hear the band. {a} fell asleep in a deckchair, and clapped on waking up.",
       "The band played on the green to {n} people and a duck. The duck left during “{tune}”.", "{n} people heard the band play “{tune}”. {a} asked for it again. {b} asked for anything else.",
       "The band played on the green, and {a} danced. {b} was seen to tap one foot.", "{n} people listened to the band. A page of “{tune}” blew into the pond, and {p} made up the rest."]


def is_day(day):
    return day.month in (6, 7, 8) and day.weekday() == 6


def _event(village):
    return next((e for e in village.events if e["key"] == "concert"), None)


def is_on(village):
    return bool(_event(village)) and STARTS <= village.minute % DAY < ENDS


def _next(village):
    day = village.today() + timedelta(days=1 if village.minute % DAY >= ENDS else 0)
    while not is_day(day):
        day += timedelta(days=1)
    return day


def programme(village):
    """What they will play. The village's own tune goes first, while everybody is still awake."""
    own = (village.band or {}).get("chosen")
    dice, names = random.Random(f"concert {village.seed} {_next(village).isoformat()}"), [n for n, t in band.TUNES.items() if "Wenceslas" not in n and not (own and own["tune"] == t)]
    others = [dict(name=n, tune=band.TUNES[n], pace=1, own=False) for n in dice.sample(names, 3)]
    return ([dict(name=own["name"], tune=own["tune"], pace=own["pace"], own=True)] if own else []) + others


def stage(village):
    """The five squares that the band stands on. It is on the side of the green that is away from the pond."""
    green, pond = village.map.places["green"], village.map.places["pond"]
    middle = green["x"] + (3 if pond["x"] < green["x"] else -3)
    return [(middle + n, ROW) for n in (-2, -1, 0, 1, 2)]


def find_a_place(village, p):
    """Somebody has set off for the concert. The band goes up on the stage, and everybody else sits down in front of it."""
    if p.place == "green":
        p.place, p.going = "", "green"
    players, spots = band.players(village), stage(village)
    reachable = village.map.directions_to(village.map.places["pub"]["door"])
    if p.id in players:
        spot = spots[players.index(p.id)]
    else:
        dice, middle = random.Random(f"deckchair {village.minute // DAY} {p.id}"), spots[2][0]
        spot = (middle + dice.randint(-4, 4), ROW + dice.randint(2, 4))
    if spot in reachable:
        p.spot = list(spot)


def going(village):
    return [i for i in band.players(village) if i]


def _pick(village, options, salt):
    return random.Random(f"concert {village.seed} {village.minute // DAY} {salt}").choice(options)


def judge(gaps):
    """What became of the time, from how long there was between one beat and the next."""
    usual, first, last = sorted(gaps)[len(gaps) // 2], sum(gaps[:4]) / 4, sum(gaps[-4:]) / 4
    if max(gaps) > 3 * usual:
        return "stopped"
    if first / last > 1.2:
        return "faster"
    if last / first > 1.2:
        return "slower"
    wobble = sum(abs(a - b) for a, b in zip(gaps, gaps[1:])) / (len(gaps) - 1) / usual
    return "steady" if wobble < .08 else "nearly" if wobble < .18 else "wobbly"


def conduct(village, n, gaps):
    """You have been through a whole tune with the baton."""
    if not is_on(village):
        raise ValueError("the band has packed up. They play on Sunday afternoons in the summer")
    tunes = programme(village)
    if type(n) is not int or not 0 <= n < len(tunes):
        raise ValueError("the band doesn’t have the music for that one")
    if type(gaps) is not list or len(gaps) != TAPS - 1 or any(type(g) is not int or not QUICKEST <= g <= SLOWEST for g in gaps):
        raise ValueError("the band couldn’t follow that. Try it again, from the beginning")
    how, beats = judge(gaps), round(60000 / sorted(gaps)[len(gaps) // 2])
    goes = village.concert["goes"] + 1 if village.concert and village.concert["day"] == village.minute // DAY else 1
    village.concert = dict(day=village.minute // DAY, tune=tunes[n]["name"], how=how, beats=beats, goes=goes)
    who = village.people[_pick(village, going(village), goes)]
    pace = " That is quicker than anybody has ever heard it." if beats > 200 else " It was slow enough for a funeral." if beats < 70 else ""
    return dict(verdict=_pick(village, VERDICTS[how], f"{how} {goes}").format(p=who.first) + pace, beats=beats)


def result(village):
    """It is half past four, and the van has come."""
    here = [p for p in village.living() if p.place == "green" and p.activity != "in town, on the bus"]
    playing = going(village)
    crowd = [p for p in here if p.id not in playing and village.is_adult(p)]
    listening = sum(p.id not in playing for p in here)
    for p in here:
        p.mood += 4
    if len(crowd) < 2 or listening < 3:
        return "Hardly anybody came to hear the band, so the band went and stood outside the pub, and played to that.", []
    a, b = random.Random(f"concert {village.seed} {village.minute // DAY} crowd").sample(sorted(crowd, key=lambda p: p.id), 2)
    text = _pick(village, WET if village.sky() in ("rain", "drizzle", "storm") else DRY, "news").format(n=_number(listening), a=a.name, b=b.name, p=village.people[playing[0]].first, tune=programme(village)[0]["name"])
    book = village.concert
    if book and book["day"] == village.minute // DAY:
        who = village.people[village.you["id"]].name if village.you and village.you["id"] in village.people else "A visitor"
        text += f" {who} picked up the baton for “{book['tune']}”. {REPORTS[book['how']]}"
    return text[0].upper() + text[1:], [a]


def _number(n):
    from .words import NUMBERS
    return NUMBERS[n] if n < len(NUMBERS) else str(n)


def on_the_map(village):
    """The bandstand is there all day. The band is only on it in the afternoon."""
    return dict(on=is_on(village), players=going(village), left=max(0, ENDS - village.minute % DAY)) if _event(village) else None


def page(village):
    about, playing, today = band.page(village), going(village), village.today()
    crowd = [p for p in village.living() if p.place == "green" and p.id not in playing] if is_on(village) else []
    book, day = village.concert, _next(village)
    return dict(on=is_on(village), today=day == today, day=f"{day:%A} {day.day} {day:%B}", programme=programme(village), beats=BEATS, players=about["players"], notes=about["notes"], paces=about["paces"],
                crowd=[dict(id=p.id, coat=p.coat, hat=p.hat, age=p.age(today)) for p in crowd[:14]], there=len(crowd), last=dict(tune=book["tune"], beats=book["beats"], report=REPORTS[book["how"]]) if book else None)
