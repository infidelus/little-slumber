"""
The snowman on the green.

If there is enough snow, and enough people out in it, a snowman goes up. You
may dress it. Then the thaw comes, as it does, and the village has to carry on.

The snowman uses dice of its own, so that nothing else depends on it.
"""
import random

from . import words

DAY = 1440
ENOUGH = 3                     # centimetres of snow, for building
THAW = 1.5                     # and what is no longer enough to stay up in
GONE = 0.3                     # smaller than this, and it is a puddle with a hat on
PARTS = ("hat", "nose", "scarf", "face")


def _dice(village, *what):
    return random.Random(f"snowman {village.seed} {what}")


def watch(village):
    """Called every ten minutes."""
    man, now = village.snowman, village.minute % DAY
    if not man:
        if village.weather["snow"] > ENOUGH and 9 * 60 < now < 16 * 60:
            there = [p for p in village.living() if p.place == "green" and p.activity == "throwing snowballs"]
            if len(there) >= 2:
                _build(village, there)
        return
    if village.weather["snow"] <= THAW:
        before = man["size"]
        # About two days in a mild spell, and longer if it stays cold.
        man["size"] = round(before - (0.0045 if village.weather["temp"] > 3 else 0.0025), 4)
        if man["size"] < GONE:
            return _goodbye(village, man)
        if before >= 0.65 > man["size"]:
            village.tell(words.SNOW_WARNINGS[man["number"] % len(words.SNOW_WARNINGS)].format(name=_short(man)), "snowman", 4)
    elif village.weather["snow"] > ENOUGH and man["size"] < 1:
        man["size"] = round(min(1, man["size"] + 0.004), 4)
    if man["owner"] and now == 9 * 60 and village.minute - man["lent"] > 600:
        owner = village.people[man["owner"]]
        man["owner"] = ""
        if owner.alive:
            village.tell(f"{owner.name} has asked for {_hat(village, man)} back. {_short(man)} has not replied.", "snowman", 4, [owner])


def _short(man):
    """Some of them have a good deal of name."""
    return man["name"].split(",")[0]


def _build(village, there):
    number = len(village.thawed) + 1
    dice = _dice(village, number)
    adults = [p for p in village.living() if village.is_adult(p) and not p.guest]
    namesake = dice.choice(adults) if adults else there[0]
    # Nobody wants two Geralds in one winter.
    lately = {gone["name"] for gone in village.thawed[-(len(words.SNOWMEN) - 3):]}
    names = [n.format(first=namesake.first, last=namesake.last) for n in words.SNOWMEN]
    name = dice.choice([n for n in names if n not in lately] or names)
    lenders = [p for p in adults if not p.you and p.hat != "no hat at all"]
    lenders = dice.sample(lenders, min(2, len(lenders)))
    village.snowman = dict(number=number, name=name, built=village.minute, by=[p.id for p in there[:5]], size=1, dressed=False, owner="", lent=0,
                           lenders=[[p.id, p.hat] for p in lenders], hat="none", nose=dice.choice(list(words.SNOW_NOSES)),
                           scarf="none", face=dice.choice(list(words.SNOW_FACES)))
    who = there[0].name if len(there) == 1 else f"{there[0].name} and {there[1].name}" if len(there) == 2 else f"{there[0].name}, {there[1].name} and others"
    village.tell(f"{who} {words.SNOW_ARRIVALS[(number - 1) % len(words.SNOW_ARRIVALS)].format(name=name)}", "snowman", 6, there[:2])


def _goodbye(village, man):
    days = max(1, (village.minute - man["built"]) // DAY)
    village.thawed.append(dict(name=man["name"], nose=man["nose"], days=days, on=village.date_of(village.minute).isoformat()))
    del village.thawed[:-30]
    village.snowman = None
    left = f"only {_hat(village, man)} and {words.SNOW_NOSES[man['nose']]} were left" if man["hat"] != "none" else f"only {words.SNOW_NOSES[man['nose']]} was left"
    village.tell(f"{_short(man)}, the snowman, has gone, after {days} day{'s' if days != 1 else ''} on the green. {'This morning' if village.minute % DAY < 12 * 60 else 'By this afternoon'} {left}. "
                 f"{words.SNOW_EPITAPHS[man['number'] % len(words.SNOW_EPITAPHS)]}", "snowman", 7)


def _hats(village, man):
    """Every hat that is to be had: {key: what it is called}."""
    found = dict(words.SNOW_HATS)
    for i, (who, hat) in enumerate(man["lenders"]):
        found[f"borrowed{i}"] = f"{village.people[who].name}'s {hat.split(' ', 1)[1]}"
    return found


def _hat(village, man):
    return _hats(village, man)[man["hat"]]


def _choices(village, man, part):
    return _hats(village, man) if part == "hat" else {"nose": words.SNOW_NOSES, "scarf": words.SNOW_SCARVES, "face": words.SNOW_FACES}[part]


def dress(village, part, choice):
    man = village.snowman
    if not man:
        raise ValueError("there is only a puddle")
    if part not in PARTS or choice not in _choices(village, man, part):
        raise ValueError("it would not suit it")
    man[part], man["dressed"] = choice, True
    if part == "hat":
        lender = choice.startswith("borrowed")
        man["owner"], man["lent"] = (man["lenders"][int(choice[-1])][0], village.minute) if lender else ("", 0)


def look(man, village):
    """Just enough to draw it."""
    style = man["hat"]
    if style.startswith("borrowed"):
        style = {"a flat cap": "cap", "a bobble hat": "bobble", "a straw hat": "straw"}.get(man["lenders"][int(style[-1])][1], "cap")
    return dict(name=man["name"], size=man["size"], hat=style, nose=man["nose"], scarf=man["scarf"], face=man["face"])


def on_the_map(village):
    return look(village.snowman, village) if village.snowman else None


def page(village):
    man = village.snowman
    gone = [dict(t) for t in village.thawed[::-1]]
    if not man:
        return dict(man=None, gone=gone)
    day = village.minute // DAY
    dice = _dice(village, "remarks", day)
    people = [p for p in village.living() if p.age(village.today()) >= 5 and not p.guest and not p.you and p.traits]
    remarks, used = [], set()
    for p in dice.sample(people, min(len(people), 12)):
        trait = next((t for t in p.traits if t in words.SNOW_REMARKS and t not in used), None)
        if trait and len(remarks) < 3:
            used.add(trait)
            remarks.append(dict(id=p.id, name=p.name, text=words.SNOW_REMARKS[trait].format(name=_short(man))))
    return dict(man=dict(look(man, village), days=(village.minute - man["built"]) // DAY, by=[dict(id=i, name=village.people[i].name) for i in man["by"]],
                         thawing=village.weather["snow"] <= THAW), remarks=remarks, gone=gone,
                parts=[dict(key=part, now=man[part], options=[dict(key=k, label=v) for k, v in _choices(village, man, part).items()]) for part in PARTS])
