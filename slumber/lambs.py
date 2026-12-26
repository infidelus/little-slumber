"""
The lambs.

In March six of the seven sheep at Far Field have a lamb. On the first Wednesday in April
the lambs get under the fence, and nobody can say whose is whose. Every lamb takes after its
mother in everything but one thing, which it gets from somewhere else, so it can be worked out.
If you work it out you may give the lamb a name. If nobody does, the farmer does it, with a list.

The lambs are out in the field until the end of August, and by then they are just sheep.
Everything here uses dice of its own, so that nothing else depends on it.
"""
import random
from datetime import date, timedelta

from . import missed, resident, sheep

DAY = 1440
OPENS, LASTS = 8 * 60, 10      # days, and then the farmer does it
BORN, GONE = ((3, 5), (3, 28)), (8, 31)
LAMBS = 6
LONGEST = 16                   # letters in a name
MOST_PAST = 12

# What there is to look at, and how it is put. The order matters, because it is what gets saved.
LOOKS = {
    "face": ("a white face", "a black face", "a brown face"),
    "ears": ("ears that stick up", "ears that stick out", "ears that hang down"),
    "legs": ("white legs", "black legs", "stripy legs"),
    "wool": ("white wool", "grey wool", "brown wool"),
}
NAMES = ["Button", "Thimble", "Crumpet", "Pickle", "Nutmeg", "Bramble", "Teacake", "Womble", "Pudding", "Clover", "Biscuit", "Marbles", "Tuppence", "Parsnip", "Noodle", "Toggle", "Conker", "Muffin", "Sprout", "Custard",
         "Doily", "Gladys", "Kevin", "Bobbin", "Radish", "Dumpling", "Mitten", "Trifle", "Wellington", "Fidget"]

RIGHT = ["{ewe} sniffs the lamb twice, and then stands on it, fondly. That’s the one.", "{ewe} says something short. The lamb says something long. Yes.", "The lamb goes straight underneath {ewe}, and its tail goes round like a propeller.",
         "{ewe} looks at the lamb as if it’s late, which it is."]
WRONG = ["{ewe} sniffs it, and goes to stand somewhere else.", "{ewe} would like it to be known that this isn’t anybody’s.", "{ewe} and the lamb look at each other. It is like two strangers in a lift.",
         "{ewe} pretends to be a bush."]
FIRST = ["The first lamb of the year was born at Far Field. {farmer} has been up all night, and says that it looks like everybody else’s uncle.", "There is a lamb at Far Field. It fell over four times before breakfast, and then it got the idea.",
         "The first lamb has arrived at Far Field, in the rain, at ten past four in the morning, which is when they like to do it."]
LOOSE = ["The lambs at Far Field got under the fence, and are all muddled up. Six mothers are shouting, and six lambs are answering, all at the same time.", "Somebody left a gap in the fence at Far Field, and all six lambs have changed places. They think that it is very funny."]
DONE = ["{you} gave all six lambs back to the right mothers, without once being wrong. {farmer} has asked how it was done.", "All six lambs are back with their mothers. {you} looked at their ears, apparently."]
SLOWLY = ["All six lambs are back with their mothers, after some discussion.", "The lambs at Far Field have been sorted out. {you} had to ask some of the sheep twice."]


# -- when it is -------------------------------------------------------------------------------
def muddle(year):
    """The first Wednesday in April."""
    first = date(year, 4, 1)
    return first + timedelta(days=(2 - first.weekday()) % 7)


def in_season(day):
    return date(day.year, *BORN[0]) <= day <= date(day.year, *GONE)


def is_open(village):
    """While they are muddled up, and there are still some to do."""
    now, today = current(village), village.today()
    if not now or now["done"]:
        return False
    return muddle(today.year) <= today and (today > muddle(today.year) or village.minute % DAY >= OPENS)


def current(village):
    book = village.lambs
    return book["now"] if book and book["now"] and book["now"]["year"] == village.today().year and in_season(village.today()) else None


# -- what they look like ----------------------------------------------------------------------
def _fits(lamb, ewe):
    """It takes after its mother in everything but one thing."""
    return sum(a != b for a, b in zip(lamb, ewe)) == 1


def _ways(lambs, ewes, taken=()):
    """How many ways there are of giving every lamb a mother. It stops counting at two."""
    if len(taken) == len(lambs):
        return 1
    found = 0
    for n, ewe in enumerate(ewes):
        if n not in taken and _fits(lambs[len(taken)], ewe):
            found += _ways(lambs, ewes, (*taken, n))
            if found > 1:
                break
    return found


def ewes(village):
    """What each of the seven sheep looks like, which never changes."""
    dice, found = random.Random(f"ewes {village.seed}"), []
    while len(found) < sheep.FLOCK:
        look = [dice.randrange(3) for _ in LOOKS]
        # They are all related, so nobody is very different from somebody else.
        if look not in found and (not found or any(sum(a != b for a, b in zip(look, other)) <= 2 for other in found)):
            found.append(look)
    return found


def _born(village, year):
    """The lambs, in the order in which they are standing about. There is only one way of sorting them out."""
    dice, mothers = random.Random(f"lambs {village.seed} {year}"), ewes(village)
    best = None
    for _ in range(4000):
        having = dice.sample(range(sheep.FLOCK), LAMBS)
        looks = []
        for n in having:
            look, which = mothers[n][:], dice.randrange(len(LOOKS))
            look[which] = (look[which] + dice.choice((1, 2))) % 3
            looks.append(look)
        if _ways(looks, mothers) == 1:
            best = having, looks
            if sum(sum(_fits(look, ewe) for ewe in mothers) > 1 for look in looks) >= 4:        # and it isn't too easy
                break
    first = date(year, *BORN[0])
    days = sorted(dice.sample(range((date(year, *BORN[1]) - first).days + 1), LAMBS))
    dice.shuffle(days)
    names = dice.sample(NAMES, LAMBS)
    return [dict(ewe=n, look=look, born=(first + timedelta(days=day)).toordinal(), name="", spare=name, found=False, no=[]) for n, look, day, name in zip(*best, days, names)]


def _the(name):
    """In the middle of a sentence it is the Duchess."""
    return name[0].lower() + name[1:] if name.startswith("The ") else name


def _name(village, lamb):
    return lamb["name"] or f"{sheep.flock(village)[lamb['ewe']]}’s lamb"


# -- what happens -----------------------------------------------------------------------------
def watch(village):
    """Every ten minutes."""
    today, book = village.today(), village.lambs
    if book and book["now"] and not (book["now"]["year"] == today.year and in_season(today)):
        _grown_up(village)
        book = village.lambs
    if not in_season(today):
        return
    if not (book and book["now"]):
        village.lambs = book = dict(now=dict(year=today.year, lambs=_born(village, today.year), wrong=0, asked=0, mine=0, done=False, told=[]), past=book["past"] if book else [])
    now, day = book["now"], today.toordinal()
    farmer = sheep._farmer(village)
    dice = random.Random(f"lambing {village.seed} {today.year}")
    if "first" not in now["told"] and day >= min(lamb["born"] for lamb in now["lambs"]) and village.minute % DAY >= 6 * 60:
        now["told"].append("first")
        if today < muddle(today.year):               # it isn't news if the village has only just begun
            village.tell(dice.choice(FIRST).format(farmer=farmer.name if farmer else "The farmer"), "nature", 5, [farmer] if farmer else [])
    if "loose" not in now["told"] and is_open(village):
        now["told"].append("loose")
        if today == muddle(today.year):
            village.tell(random.Random(f"loose {village.seed} {today.year}").choice(LOOSE), "nature", 6, [farmer] if farmer else [])
    if not now["done"] and today >= muddle(today.year) + timedelta(days=LASTS) and village.minute % DAY >= OPENS:
        now["done"] = True
        for lamb in now["lambs"]:
            lamb["name"] = lamb["name"] or lamb["spare"]


def _grown_up(village):
    """They are sheep now, and have gone to live at the next farm, where there is a pond."""
    book, names = village.lambs, sheep.flock(village)
    now = book["now"]
    book["past"] = (book["past"] + [dict(year=now["year"], mine=now["mine"], wrong=now["wrong"], asked=now["asked"], lambs=[[lamb["name"] or lamb["spare"], names[lamb["ewe"]]] for lamb in now["lambs"]])])[-MOST_PAST:]
    book["now"] = None


def _which(village, n):
    if not is_open(village):
        raise ValueError("they are all with their mothers, and would like to stay there")
    lambs = current(village)["lambs"]
    if type(n) is not int or not 0 <= n < len(lambs):
        raise ValueError("there is no such lamb")
    return lambs[n]


def guess(village, n, ewe):
    """Take a lamb to one of the sheep, and see what they say to each other."""
    lamb, now, names = _which(village, n), current(village), sheep.flock(village)
    if type(ewe) is not int or not 0 <= ewe < len(names):
        raise ValueError("that isn’t a sheep")
    if lamb["found"]:
        raise ValueError("that one is having its dinner")
    if any(other["found"] and other["ewe"] == ewe for other in now["lambs"]):
        raise ValueError(f"{names[ewe]} has got one already")
    if ewe in lamb["no"]:
        raise ValueError(f"{names[ewe]} has seen that one, and hasn’t changed")
    dice = random.Random(f"bleat {village.seed} {village.minute} {n} {ewe}")
    if ewe != lamb["ewe"]:
        lamb["no"].append(ewe)
        now["wrong"] += 1
        return dict(ok=True, right=False, said=dice.choice(WRONG).format(ewe=names[ewe]))
    lamb["found"] = True
    now["mine"] += 1
    said = dice.choice(RIGHT).format(ewe=names[ewe])
    if all(other["found"] for other in now["lambs"]):
        now["done"] = True
        me, farmer = resident.you(village), sheep._farmer(village)
        village.tell(dice.choice(SLOWLY if now["wrong"] else DONE).format(you=me.name if me else "Somebody", farmer=farmer.name if farmer else "The farmer"), "nature", 6, [p for p in (me, farmer) if p])
        if farmer and me and farmer is not me:
            resident.noticed(village, farmer, 8, "{me} sorted the lambs out")
        said += " That’s all six, and it has gone very quiet."
    return dict(ok=True, right=True, said=said)


def christen(village, n, name):
    """Whatever you like, so long as it can be shouted across a field."""
    now = current(village)
    if not now or type(n) is not int or not 0 <= n < len(now["lambs"]):
        raise ValueError("there is no such lamb")
    lamb = now["lambs"][n]
    if not lamb["found"] or lamb["name"]:
        raise ValueError("it has got a name already" if lamb["name"] else "you would have to know whose it was first")
    if type(name) is not str or not name.strip() or len(name.strip()) > LONGEST or not all(c.isalpha() or c in " '’-." for c in name) or not any(c.isalpha() for c in name):
        raise ValueError(f"it has to be something that you could shout, in {LONGEST} letters or fewer")
    name = " ".join(name.split())
    name = name[0].upper() + name[1:]
    if name in [other["name"] for other in now["lambs"]] + sheep.flock(village):
        raise ValueError(f"there is a {name} already, and they would both come")
    lamb["name"] = name
    return dict(ok=True, said=f"{name} it is. {name} has fallen over.")


def ask(village):
    """The farmer will say which one to look at next, but not the answer."""
    _which(village, 0)
    now, mothers, names = current(village), ewes(village), sheep.flock(village)
    left = [n for n in range(len(mothers)) if not any(lamb["found"] and lamb["ewe"] == n for lamb in now["lambs"])]
    now["asked"] += 1
    farmer = sheep._farmer(village)
    who = farmer.first if farmer else "The farmer"
    for n, lamb in enumerate(now["lambs"]):
        if not lamb["found"] and sum(_fits(lamb["look"], mothers[e]) and e not in lamb["no"] for e in left) == 1:
            return dict(ok=True, lamb=n, said=f"“Look at that one,” says {who}. “There’s only one of them that it could belong to.”")
    for e in left:
        mine = [n for n, lamb in enumerate(now["lambs"]) if not lamb["found"] and _fits(lamb["look"], mothers[e]) and e not in lamb["no"]]
        if len(mine) == 1 and now["lambs"][mine[0]]["ewe"] == e:
            return dict(ok=True, lamb=mine[0], said=f"“Look at {_the(names[e])},” says {who}. “That’s the only lamb that would do.”")
    lamb = next(n for n, one in enumerate(now["lambs"]) if not one["found"])
    return dict(ok=True, lamb=lamb, said=f"“That one,” says {who}, “belongs to {_the(names[now['lambs'][lamb]['ewe']])}. I was there.”")


# -- for the browser ----------------------------------------------------------------------------
def on_the_map(village):
    """Every lamb that has been born: whose it is, what it is called, how old it is in days, and what it looks like."""
    now, day = current(village), village.today().toordinal()
    if not now:
        return []
    loose = is_open(village)
    return [[lamb["ewe"], "" if loose and not lamb["found"] else _name(village, lamb), day - lamb["born"], lamb["look"]] for lamb in now["lambs"] if lamb["born"] <= day]


def _said(look):
    said = [LOOKS[key][n] for key, n in zip(LOOKS, look)]
    return ", ".join(said[:-1]) + " and " + said[-1]


def page(village):
    now, book, names, day = current(village), village.lambs or {}, sheep.flock(village), village.today().toordinal()
    past = [dict(p, text="" if p["mine"] else missed.line(village, "lambs", p["year"])) for p in book.get("past", [])[::-1]]
    found = dict(on=bool(now), open=is_open(village), past=past)
    if not now:
        return found
    farmer = sheep._farmer(village)
    lambs = []
    for n, lamb in enumerate(now["lambs"]):
        if lamb["born"] > day:
            continue
        known = lamb["found"] or now["done"]                     # before that, they can be seen on the map, with their mothers
        lambs.append(dict(n=n, look=lamb["look"], says=_said(lamb["look"]), days=day - lamb["born"], found=lamb["found"], name=lamb["name"], suggest=lamb["spare"], ewe=lamb["ewe"] if known else -1, mother=names[lamb["ewe"]] if known else "", no=lamb["no"]))
    return dict(found, lambs=lambs, total=LAMBS, longest=LONGEST, ewes=[dict(name=name, look=look, says=_said(look)) for name, look in zip(names, ewes(village))], wrong=now["wrong"], asked=now["asked"], mine=now["mine"], done=now["done"],
                farmer=farmer.first if farmer else "the farmer", soon=village.today() < muddle(village.today().year), when=f"Wednesday {muddle(village.today().year).day} April")


def tally(village):
    """How many you have ever sorted out, and whether you have once done all six without a mistake."""
    book = village.lambs or dict(now=None, past=[])
    years = book["past"] + ([book["now"]] if book["now"] else [])
    return sum(y["mine"] for y in years), any(y["mine"] == LAMBS and not y["wrong"] and not y["asked"] for y in years)
