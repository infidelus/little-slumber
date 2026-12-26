"""
May Day, and the plait on the maypole.

Eight people hold eight ribbons. Every other one of them goes round clockwise, and the
rest come the other way, going in and out, and the ribbons are woven down the pole. What
pattern that makes depends only on who has which colour. Somebody at the school has an
old photograph of how it ought to look, and the band knows the tune three times.

It uses dice of its own, so that nothing else depends on it.
"""
import random

from . import missed, words

DAY = 1440
OPEN = 9 * 60
RIBBONS = 8
GOES = 3


def _event(village):
    return next((e for e in village.events if e["key"] == "mayday"), None)


def is_today(village):
    return _event(village) is not None


def is_open(village):
    event = _event(village)
    return bool(event) and OPEN <= village.minute % DAY < event["end"]


def plait(ribbons):
    """The pattern, unrolled: eight squares round, by eight down, after which it begins again."""
    return [[ribbons[(((c - r) // 2) % 4) * 2] if (c + r) % 2 == 0 else ribbons[(((c + r - 1) // 2) % 4) * 2 + 1] for c in range(RIBBONS)] for r in range(RIBBONS)]


def _turned(grid, down, across):
    return [[grid[(r + down) % RIBBONS][(c + across) % RIBBONS] for c in range(RIBBONS)] for r in range(RIBBONS)]


def alike(one, two):
    """How many squares in every hundred are the same, from whichever side of the pole it looks best."""
    best = 0
    for down in range(RIBBONS):
        for across in range(RIBBONS):
            turned = _turned(two, down, across)
            best = max(best, sum(a == b for x, y in zip(one, turned) for a, b in zip(x, y)))
    return best * 100 // RIBBONS ** 2


def current(village):
    if not is_today(village):
        return None
    year = village.today().year
    if not village.maypole or village.maypole["year"] != year:
        dice = random.Random(f"maypole {village.seed} {year}")
        shares = dice.choice([(4, 4), (4, 2, 2), (3, 3, 2), (4, 3, 1), (2, 2, 2, 2)])
        colours = dice.sample(list(words.RIBBONS), len(shares))
        box = [colour for colour, share in zip(colours, shares) for _ in range(share)]
        card = box[:]
        while alike(plait(card), plait(box)) >= 80:              # it must not be right to begin with
            dice.shuffle(card)
        able = sorted((p for p in village.living() if p.age(village.today()) >= 6 and not (p.you or p.guest or p.visiting)), key=lambda p: (p.age(village.today()), p.id))
        old = max(able, key=lambda p: p.age(village.today()))
        village.maypole = dict(year=year, card=card, turn=[dice.randrange(RIBBONS), dice.randrange(RIBBONS)], box=box, goes=[], dancers=[p.id for p in able[:RIBBONS]], owner=old.id,
                               taken=year - old.age(village.today()) + 9, past=(village.maypole or {}).get("past", []))
    return village.maypole


def dance(village, ribbons):
    """Strike up. Ribbons are given in the order that they are held, going round."""
    if not is_open(village):
        raise ValueError("the band is not here")
    pole = current(village)
    if type(ribbons) is not list or any(type(r) is not str for r in ribbons) or sorted(ribbons) != sorted(pole["box"]):
        raise ValueError("those are not the ribbons that are in the box")
    if pole["goes"] and pole["goes"][-1]["alike"] == 100:
        raise ValueError("it is perfect, and nobody is to touch it")
    if len(pole["goes"]) >= GOES:
        raise ValueError("the band only knows it three times, and has gone for a drink")
    match = alike(plait(pole["card"]), plait(ribbons))
    pole["goes"].append(dict(ribbons=list(ribbons), alike=match))
    return dict(alike=match, said=_verdict(pole, match))


def _verdict(pole, match):
    level = 3 if match == 100 else 2 if match >= 70 else 1 if match >= 50 else 0
    return words.MAYPOLE_VERDICT[level]


def result(village):
    """What the news says about the plait."""
    pole = current(village)
    best = max((g["alike"] for g in pole["goes"]), default=None)
    pole["past"] = (pole["past"] + [dict(year=pole["year"], best=best)])[-30:]
    owner = village.people[pole["owner"]]
    if best is None:
        return random.Random(f"ribbons {village.seed} {pole['year']}").choice(words.MAYPOLE_LEFT)
    if best == 100:
        owner.mood += 20
        return f"The plait came out just as it did in {pole['taken']}. {owner.first} has the photograph to prove it, and had to sit down."
    return "The plait was nearly the one in the photograph." if best >= 70 else "The plait was not the one in the photograph. It may not have been a plait."


def page(village):
    pole = current(village)
    past = missed.told(village, "maypole", (village.maypole or {}).get("past", [])[::-1], lambda p: p["best"] is None)
    if not pole:
        return dict(on=False, past=past)
    owner, people = village.people[pole["owner"]], village.people
    return dict(on=True, past=past, open=is_open(village), over=village.minute % DAY >= _event(village)["end"], colours=words.RIBBONS, box=pole["box"], left=GOES - len(pole["goes"]),
                card=_turned(plait(pole["card"]), *pole["turn"]), taken=pole["taken"], owner=dict(id=owner.id, name=owner.name),
                goes=[dict(g, plait=plait(g["ribbons"]), said=_verdict(pole, g["alike"])) for g in pole["goes"]], dancers=[dict(id=i, name=people[i].name, first=people[i].first) for i in pole["dancers"] if i in people and people[i].alive])
