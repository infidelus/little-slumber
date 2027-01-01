"""The doll's house, and taking the front off the real ones.

A cottage has a bed for everybody who lives in it, whatever they do with themselves in the front room, and a shelf over each bed with
two things on it, one for each half of what they're like. There's a trunk in the loft for anybody who's left. So you can tell a good
deal about people without anybody being in.

Somebody's made a model of one of them, as a hobby, and hasn't said which. It's right in every detail, and there aren't any names on it.
"""
import random

from . import resident

DAY = 1440
A_DAY, STAR, GOES, CHOICES = 3, 5, 3, 6            # models in a day, how many straight off for the star, how many guesses, and how many cottages it might be
SHELF = {
    "chatty": "a telephone, rather worn", "nosy": "a telescope, pointing at next door", "kind": "a pot of jam, with somebody else’s name on it", "grumpy": "a sign that says GO AWAY",
    "shy": "a paper bag with eye holes", "proud": "a silver cup, recently polished", "dreamy": "a cloud, on a string", "tidy": "a feather duster, standing to attention",
    "daring": "a crash helmet with a dent in it", "honest": "a pair of scales", "early": "an alarm clock with two bells", "nightowl": "a lamp, still on",
}
FLOOR = {
    "vegetables": "a marrow", "fishing": "a fishing rod", "birdwatching": "some binoculars", "bell-ringing": "a bell", "darts": "a dartboard", "painting": "an easel", "knitting": "some knitting",
    "baking": "a cake", "model trains": "a train set", "metal detecting": "a metal detector", "poetry": "an open book", "cribbage": "a cribbage board",
}
KITCHEN = ("lunch", "tea", "sponge", "bun", "supper")
RIGHT = ["{m} says that the jam took the longest.", "“I had to guess what was in the loft,” says {m}.", "{m} is going to do the church next, with a working vicar."]
WRONG = ["{m} says that it isn’t, and looks hurt.", "“Theirs hasn’t got one of those,” says {m}.", "“I can see why you’d think so,” says {m}, “but no.”"]
LOST = ["“I knew I should’ve done the curtains,” says {m}.", "{m} has written it on the bottom, for next time."]


def _family(village, home):
    return sorted((p for p in village.living() if p.home == home and not p.guest and not p.visiting), key=lambda p: (p.born, int(p.id[1:])))


def _trunks(village, home):
    return sum(not p.alive and p.home == home and not p.guest and not p.visiting for p in village.people.values())


def _beds(village, home, named):
    """Who sleeps where, eldest first. Anybody who lives with somebody shares."""
    today, beds, family, done = village.today(), [], _family(village, home), set()

    def sleeper(p):
        age = p.age(today)
        about = dict(size="cot" if age < 3 else "small" if age < 13 else "big", hobby=p.hobby if age > 4 else "", traits=list(p.traits))
        if not named:
            return about
        here = p.place == home
        return dict(about, id=p.id, first=p.first, name=p.name, age=age, here=here, asleep=here and p.activity == "asleep", doing=p.activity if here else "", kitchen=any(k in p.activity for k in KITCHEN),
                    shelf=[SHELF[t] for t in p.traits], floor=FLOOR.get(p.hobby, "") if age > 4 else "a teddy bear", dog=p.dog)

    for p in family:
        if p.id in done:
            continue
        both = [p] + [q for q in family if q.id == p.partner and q.id not in done]
        done |= {q.id for q in both}
        beds.append([sleeper(q) for q in both])
    return beds


def _inside(village, home, named):
    return dict(beds=_beds(village, home, named), dog=any(p.dog for p in _family(village, home)), trunks=min(6, _trunks(village, home)))


def cottage(village, home):
    """One of the real ones, with the front off."""
    homes = sorted((h for h in village.homes()), key=village.place_name)
    if home not in homes:
        raise ValueError("there isn’t a cottage there")
    at = homes.index(home)
    beside = lambda by: dict(id=homes[(at + by) % len(homes)], name=village.place_name(homes[(at + by) % len(homes)]))
    return dict(id=home, name=village.place_name(home), before=beside(-1), after=beside(1), gone=_trunks(village, home), **_inside(village, home, True))


def _book(village):
    return dict(dict(now=None, number=0, day=None, today=0, good=0, first=0), **(village.dollshouse or {}))


def _now(village, book):
    now = book["now"]
    return now if now and now["day"] == village.minute // DAY and village.people.get(now["maker"]) and all(_family(village, h) for h in now["homes"]) else None


def _more(village, book):
    return A_DAY - (book["today"] if book["day"] == village.minute // DAY else 0)


def start(village):
    book, day = _book(village), village.minute // DAY
    now = _now(village, book)
    if now and not now["over"]:
        raise ValueError("there’s one on the table already")
    if _more(village, book) <= 0:
        raise ValueError("the glue’s got to dry")
    dice = random.Random(f"dolls house {village.seed} {book['number']}")
    homes = [h for h in village.homes() if any(not p.you for p in _family(village, h)) and not any(p.you for p in _family(village, h))]
    able = [p for p in sorted(village.living(), key=lambda p: int(p.id[1:])) if not (p.left or p.you or p.guest or p.visiting) and p.age(village.today()) >= 16]
    if len(homes) < 2 or not able:
        raise ValueError("there aren’t enough cottages to choose from")
    look = {h: str(_inside(village, h, False)) for h in homes}
    homes = [h for h in homes if list(look.values()).count(look[h]) == 1]                # two that are just the same wouldn't be fair
    last = book["now"]["home"] if book["now"] else ""
    home = dice.choice([h for h in homes if h != last])
    size = lambda h: (abs(len(_family(village, h)) - len(_family(village, home))), h)
    others = [h for h in homes if h != home]
    dice.shuffle(others)
    others.sort(key=lambda h: size(h)[0])                                              # ones with as many people in them come first, or you'd only have to count
    homes = sorted([home, *others[:CHOICES - 1]], key=village.place_name)
    handy = [p for p in able if p.hobby == "model trains"] or able
    village.dollshouse = dict(book, day=day, today=book["today"] + 1 if book["day"] == day else 1, number=book["number"] + 1,
                              now=dict(day=day, number=book["number"], home=home, homes=homes, maker=dice.choice(handy).id, inside=_inside(village, home, False), wrong=[], over=False, won=False))


def guess(village, number, home):
    book = _book(village)
    now = _now(village, book)
    if not now or now["over"] or type(number) is not int or number != now["number"]:
        raise ValueError("it’s been put away")
    if type(home) is not str or home not in now["homes"] or home in now["wrong"]:
        raise ValueError("it can’t be that one")
    now = dict(now)
    if home == now["home"]:
        now.update(over=True, won=True)
        book["good"] += 1
        if not now["wrong"]:
            book["first"] += 1
            if book["first"] == STAR:
                me = resident.you(village) if village.you else None
                village.tell(f"{me.name if me else 'Somebody'} can tell whose house it is from what’s on the shelves. Several people have taken something down.", "village", 3, [me] if me else [])
    else:
        now["wrong"] = [*now["wrong"], home]
        now["over"] = len(now["wrong"]) >= GOES
    village.dollshouse = dict(book, now=now)


def tally(village):
    book = _book(village)
    return book["good"], book["first"] >= STAR


def page(village):
    book, shown = _book(village), None
    now = _now(village, book)
    if now:
        dice = random.Random(f"whose {village.seed} {now['number']} {len(now['wrong'])}")
        maker = village.people[now["maker"]]
        homes = [dict(id=h, name=village.place_name(h), people=[dict(id=p.id, first=p.first, name=p.name, age=p.age(village.today())) for p in _family(village, h)]) for h in now["homes"]]
        said = RIGHT if now["won"] else LOST if now["over"] else WRONG if now["wrong"] else None
        shown = dict(number=now["number"], inside=now["inside"], homes=homes, wrong=now["wrong"], over=now["over"], won=now["won"], left=GOES - len(now["wrong"]), maker=dict(id=maker.id, name=maker.name, first=maker.first),
                     home=now["home"] if now["over"] else "", said=dice.choice(said).format(m=maker.first) if said else "")
    good, star = tally(village)
    return dict(now=shown, more=_more(village, book), good=good, first=book["first"], star=star, need=STAR)
