"""
Bonfire Night: a guy to dress, and a box of fireworks to put in order.

From the twenty-ninth of October the children sit outside the shop with a guy, and
collect pennies. People will pay to look at one of their neighbours made out of straw,
but only once, so it is as well to dress him as somebody different each day. The
pennies buy the fireworks, and what the crowd thinks of those depends on the order.

It uses dice of its own, so that nothing else depends on it.
"""
import random
from datetime import date

from . import missed, words

DAY = 1440
MOST = 8                       # there are only eight milk bottles to stand them in
START = (10, 29)
NOON = 12 * 60


def _event(village):
    return next((e for e in village.events if e["key"] == "bonfire"), None)


def in_season(village):
    today = village.today()
    return START <= (today.month, today.day) <= (11, 5)


def is_open(village):
    event = _event(village)
    return bool(event) and event["start"] <= village.minute % DAY < event["end"]


def current(village):
    """This year's guy, who has to be made before he can be asked for."""
    if not in_season(village):
        return None
    today = village.today()
    if not village.guy or village.guy["year"] != today.year:
        dice = random.Random(f"guy {village.seed} {today.year}")
        gone = (today - date(today.year, *START)).days
        able = [p for p in village.living() if p.age(today) >= 60 and not (p.you or p.guest or p.visiting)] or village.living()
        village.guy = dict(year=today.year, name=dice.choice(words.GUY_NAMES), head=dice.choice(list(words.GUY_HEADS)), hat=dice.choice(words.HATS), coat=dice.choice(list(words.COATS)), extra=dice.choice(list(words.GUY_EXTRAS)),
                           money=150 + 30 * gone, seen=[], day=village.minute // DAY - (1 if village.minute % DAY < NOON else 0), last=None, fate=dice.choice(["chair", "fire"]), plan=[], lit=None, advice=dice.choice(able).id,
                           past=(village.guy or {}).get("past", []))
    return village.guy


def likeness(village, guy):
    """Whoever he looks like. If there are several, it is somebody he has not been before."""
    alike = [p for p in village.living() if village.is_adult(p) and p.coat == guy["coat"] and p.hat == guy["hat"] and not (p.you or p.guest or p.visiting)]
    return min(alike, key=lambda p: (p.id in guy["seen"], int(p.id[1:])), default=None)


def watch(village):
    """At noon each day the children count what is in the tin."""
    guy, day = current(village), village.minute // DAY
    if not guy or guy["day"] >= day or village.minute % DAY < NOON:
        return
    guy["day"] = day
    dice = random.Random(f"pennies {village.seed} {day}")
    who, got = likeness(village, guy), dice.randrange(20, 41)
    new = bool(who) and who.id not in guy["seen"]
    if new:
        got += 60
        guy["seen"].append(who.id)
    guy["money"] += got
    guy["last"] = dict(got=got, who=who.id if who else "", new=new)


def _ready(village):
    guy = current(village)
    if not guy:
        raise ValueError("there is no guy at this time of year")
    event = _event(village)
    if guy["lit"] is not None or village.today().month == 11 and village.today().day == 5 and (not event or village.minute % DAY >= event["end"]):
        raise ValueError("it is all over for this year, and somebody is looking for the sticks")
    return guy


def dress(village, part, thing):
    guy = _ready(village)
    if is_open(village):
        raise ValueError("it is too late to change him now. He is on")
    choices = dict(head=words.GUY_HEADS, hat=words.HATS, coat=words.COATS, extra=words.GUY_EXTRAS)
    if type(part) is not str or part not in choices or type(thing) is not str or thing not in choices[part]:
        raise ValueError("there is none of that in the box")
    guy[part] = thing
    return dict(said="")


def decide(village, fate):
    guy = _ready(village)
    if fate not in ("fire", "chair"):
        raise ValueError("it has to be one or the other")
    guy["fate"] = fate
    return dict(said=words.GUY_FATES[fate])


def plan(village, kinds):
    """Put them in order. They are not paid for until the night, so you may change your mind."""
    guy = _ready(village)
    if type(kinds) is not list or len(kinds) > MOST or any(type(k) is not str or k not in words.FIREWORKS for k in kinds):
        raise ValueError("there are only eight milk bottles to stand them in")
    if sum(words.FIREWORKS[k]["price"] for k in kinds) > guy["money"]:
        raise ValueError("there is not enough in the tin for that")
    guy["plan"] = list(kinds)
    return dict(said="")


def _light(village, guy, you):
    dice = random.Random(f"matches {village.seed} {guy['year']}")
    damp = 0.2 if village.sky() in ("rain", "drizzle", "storm") else 0.05
    show, before = [], None
    for n, kind in enumerate(guy["plan"]):
        loud = words.FIREWORKS[kind]["loud"]
        dud = dice.random() < damp
        if dud or kind == before:
            liked = 0
        else:
            liked = 1 + (loud >= words.FIREWORKS[before]["loud"] if before else loud <= 2) + (kind not in guy["plan"][:n])
        remarks = words.FIREWORK_DUD if dud else words.FIREWORK_SAID[liked]
        lately = [s["said"] for s in show[-2:]]
        show.append(dict(kind=kind, liked=liked, dud=dud, said=dice.choice([r for r in remarks if r not in lately])))
        before = kind
    total = sum(s["liked"] for s in show)
    guy["lit"] = dict(show=show, total=total, level=3 if total >= 21 else 2 if total >= 14 else 1 if total >= 7 else 0, you=you)


def light(village):
    guy = _ready(village)
    if not is_open(village):
        raise ValueError("it is not time yet. Somebody has hidden the matches")
    if not guy["plan"]:
        raise ValueError("there is nothing in the milk bottles")
    _light(village, guy, True)
    return dict(said=words.FIREWORK_VERDICT[guy["lit"]["level"]])


def result(village):
    """What the news has to say about it, when the fire has gone down."""
    guy = current(village)
    if not guy:
        return ""
    dice = random.Random(f"embers {village.seed} {guy['year']}")
    if guy["lit"] is None and guy["plan"]:
        _light(village, guy, False)
    who = likeness(village, guy)
    text = words.GUY_ENDS[guy["fate"]].format(name=guy["name"], like=f", who looked a good deal like {who.name}," if who else "")
    text += " " + (words.FIREWORK_VERDICT[guy["lit"]["level"]] if guy["lit"] else dice.choice(words.FIREWORK_BOX))
    guy["past"] = (guy["past"] + [dict(year=guy["year"], name=guy["name"], fate=guy["fate"], total=guy["lit"]["total"] if guy["lit"] else None, money=guy["money"])])[-30:]
    return text


def on_the_map(village):
    """What is needed to draw him, and where he is sitting."""
    guy, event = current(village), _event(village)
    if not guy:
        return None
    now = village.minute % DAY
    if village.today().day == 5 and (not event or now >= event["end"]):
        return None
    evening = bool(event) and now >= event["start"] - 60
    return dict(name=guy["name"], head=guy["head"], hat=guy["hat"], coat=guy["coat"], extra=guy["extra"], place=guy["fate"] if evening else "shop")


def page(village):
    guy, people, past = current(village), village.people, missed.told(village, "fireworks", (village.guy or {}).get("past", [])[::-1], lambda p: p["total"] is None)
    if not guy:
        return dict(on=False, past=past)
    event, now = _event(village), village.minute % DAY
    night = village.today().month == 11 and village.today().day == 5
    over = night and (not event or now >= event["end"])
    who = likeness(village, guy)
    last = guy["last"]
    seen = [dict(id=i, name=people[i].name) for i in guy["seen"] if i in people]
    return dict(on=True, past=past, name=guy["name"], look={k: guy[k] for k in ("head", "hat", "coat", "extra")}, heads=words.GUY_HEADS, hats=words.HATS, coats=list(words.COATS), extras=words.GUY_EXTRAS,
                money=guy["money"], like=dict(id=who.id, name=who.name, seen=who.id in guy["seen"]) if who else None, seen=seen,
                last=dict(last, name=people[last["who"]].name if last["who"] in people else "") if last else None,
                fate=guy["fate"], fireworks=words.FIREWORKS, plan=guy["plan"], most=MOST, lit=dict(guy["lit"], verdict=words.FIREWORK_VERDICT[guy["lit"]["level"]]) if guy["lit"] else None,
                open=is_open(village), night=night, over=over, start=village.clock(event["start"]) if event else "", wet=village.sky() in ("rain", "drizzle", "storm"),
                advice=dict(id=guy["advice"], name=people[guy["advice"]].name, said=random.Random(f"advice {village.seed} {guy['year']}").choice(words.FIREWORK_ADVICE)))
