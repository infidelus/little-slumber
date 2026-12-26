"""
The washing. It was windy in the night, and now it is all in the wrong places.

Somebody has pegged it up again, on five lines, and five front doors want theirs back. Each line
holds a few things from one house: jumpers, which are the colour that somebody always wears, hats,
and hankies with something left in them. One line by itself might belong to several of the houses.
But there is only ever one way for all five to go home, and the village checks that before it asks.

There is a new lot every day, and it uses dice of its own.
"""
import itertools
import random
from collections import Counter

from . import words

DAY = 1440
LOTS = 5
SMALL = 13                     # anybody younger than this has a small jumper
WRONG = ["{n} of them went to the right house. The others were taken in, looked at, and handed back.", "{n} right. At one of the other doors somebody had already put the hat on.", "{n} right. The rest came back with a note.",
         "{n} right. One of the others said that it was very kind of you, but they had never owned anything that colour."]
NONE = ["Not one of them was right. Everybody was very nice about it, which was worse.", "None of them. You have shown five people somebody else’s hankies."]
RIGHT = ["All of it is home. Nobody has mentioned the hankies, and nobody is going to.", "That is everybody’s. Two people have asked how you knew, and one has bought a new hanky.", "All of it is back in the right drawers. There is one sock left over. There always is."]
ASK = ["That one is from {home}. I would know those pegs anywhere.", "{home}, that one. I’ve been looking over their hedge for years.", "That’s {home}. Don’t say that I told you.", "{home}. I only noticed because I was looking."]
NEWS = ["The washing blew down in the night, all over the village, and {you} took every bit of it back to the right house.", "Five lots of washing went home to the right doors, thanks to {you}. The odd sock is on the noticeboard.", "{you} knew whose washing was whose, just by looking. People are not sure how they feel about it."]


def _things(village, person):
    """What this person might have had on the line. Everybody has a jumper and a hanky, and most people have a hat."""
    found = [("jumper", person.coat, person.age(village.today()) < SMALL), ("hanky", person.hobby, False)]
    return found + ([("hat", person.hat, False)] if person.hat != "no hat at all" else [])


def _houses(village):
    homes = {}
    for p in sorted(village.living(), key=lambda p: p.id):
        if p.home and p.home.startswith("home") and not (p.guest or p.visiting or p.you):
            homes.setdefault(p.home, []).append(p)
    return homes


def ways(lots, owned):
    """Every way of sending the washing home: which house each line could go to, if they all have to go somewhere different."""
    could = [[not Counter(lot) - house for house in owned] for lot in lots]
    return [way for way in itertools.permutations(range(len(owned))) if all(could[n][h] for n, h in enumerate(way))], sum(map(sum, could))


def _make(village, day):
    """Tries a good many, and keeps the one that makes you think the most."""
    dice, homes = random.Random(f"washing {village.seed} {day}"), _houses(village)
    if len(homes) < LOTS:
        return None
    best, most = None, 0
    for go in range(400):
        chosen = dice.sample(sorted(homes), LOTS)
        full = [[t for p in homes[home] for t in _things(village, p)] for home in chosen]
        lots = [dice.sample(things, min(len(things), dice.choice((2, 3, 3) if go < 300 else (4, 5)))) for things in full]
        only, maybe = ways(lots, [Counter(f) for f in full])
        if len(only) == 1 and maybe > most:
            best, most = (chosen, lots), maybe
        if go > 119 and best:
            break
    if not best:
        return None
    chosen, lots = best
    doors = sorted(chosen, key=village.place_name)
    return dict(lots=[dict(home=home, things=[list(t) for t in sorted(lot, key=lambda t: (t[0] == "hanky", t[0] == "hat", t[1], t[2]))]) for home, lot in zip(chosen, lots)],
                doors=[dict(home=home, people=[p.id for p in homes[home]]) for home in doors])


def _now(village):
    """Today's washing. Looking at it changes nothing, and it is only written down once some of it has been taken somewhere."""
    day, book = village.minute // DAY, village.washing or {}
    if book.get("day") == day:
        return book
    made = _make(village, day)
    return made and dict(made, day=day, goes=0, asked=0, done=False, total=book.get("total", 0), first=book.get("first", 0), told=book.get("told", -99))


def _checked(village, day, homes, whole):
    now = _now(village)
    if not now or type(day) is not int or day != now["day"]:
        raise ValueError("that lot has all been taken in. There is some more out today")
    if now["done"]:
        raise ValueError("it has all gone home already")
    doors = [d["home"] for d in now["doors"]]
    if type(homes) is not list or len(homes) != len(doors) or any(h != "" and h not in doors for h in homes if type(h) is str) or any(type(h) is not str for h in homes):
        raise ValueError("there isn’t a house like that")
    real = [h for h in homes if h]
    if len(set(real)) != len(real):
        raise ValueError("you can’t take two lots to the same house. They will only give one of them back")
    if whole and "" in homes:
        raise ValueError("you haven’t said where all of it goes")
    return dict(now)


def take(village, day, homes):
    now = _checked(village, day, homes, True)
    dice, right = random.Random(f"doorstep {village.seed} {day} {now['goes']}"), sum(lot["home"] == h for lot, h in zip(now["lots"], homes))
    now["goes"] += 1
    village.washing = now
    if right < len(homes):
        return dict(said=dice.choice(WRONG).format(n=words.NUMBERS[right].capitalize()) if right else dice.choice(NONE), done=False)
    from . import resident
    now["done"] = True
    now["total"] += 1
    now["first"] += now["goes"] == 1 and not now["asked"]
    you = village.people.get(village.you["id"]) if village.you else None
    for door in now["doors"]:
        person = village.people[door["people"][0]]
        person.mood += 3
        resident.noticed(village, person, 3, "{me} brought the washing back")
    if day - now["told"] >= 6:
        now["told"] = day
        village.tell(dice.choice(NEWS).format(you=you.name if you else "somebody"), "village", 4, [you] if you else [])
    return dict(said=dice.choice(RIGHT), done=True)


def ask(village, day, homes):
    """Somebody leaning on a gate will tell you one of the ones that you haven't got right."""
    now = _checked(village, day, homes, False)
    n = next((n for n, (lot, h) in enumerate(zip(now["lots"], homes)) if lot["home"] != h), None)
    if n is None:
        return dict(said="I wouldn’t change any of those.", lot=None)
    now["asked"] += 1
    village.washing = now
    home = now["lots"][n]["home"]
    return dict(said=random.Random(f"gate {village.seed} {day} {now['asked']}").choice(ASK).format(home=village.place_name(home)), lot=n, home=home)


def _called(thing):
    kind, what, small = thing
    if kind == "jumper":
        return f"a {'small' if small else 'big'} {what} jumper"
    return what if kind == "hat" else f"a hanky with {words.HOBBIES[what][2]} in it"


def page(village):
    now, book = _now(village), village.washing or {}
    found = dict(total=book.get("total", 0), first=book.get("first", 0), day=village.minute // DAY)
    if not now:
        return dict(found, lots=[], doors=[], done=False)
    today, people = village.today(), village.people
    return dict(found, done=now["done"], goes=now["goes"], small=SMALL,
                lots=[dict(things=[dict(kind=k, what=w if k != "hanky" else list(words.HOBBIES).index(w), small=s, name=_called((k, w, s))) for k, w, s in lot["things"]], home=lot["home"] if now["done"] else "") for lot in now["lots"]],
                doors=[dict(home=d["home"], name=village.place_name(d["home"]), people=[dict(id=p.id, name=p.name, first=p.first, age=p.age(today), coat=p.coat, hat=p.hat, height=p.height, hobby=p.hobby) for p in (people[i] for i in d["people"])]) for d in now["doors"]])


# -- and all of the washing that is still where it was put ----------------------------------------
OUT, IN = 9 * 60, 17 * 60
DRYING = ("clear", "cloud", "wind")


def on_the_map(village):
    """What is on the line beside each cottage at the moment. Monday is washday, and Sunday isn't."""
    now, day, today = village.minute % DAY, village.minute // DAY, village.today()
    if not OUT <= now < IN or village.sky() not in DRYING or village.weather["snow"] or village.is_dark() or today.weekday() == 6:
        return {}
    found = {}
    for home, people in _houses(village).items():
        dice = random.Random(f"pegs {village.seed} {day} {home}")
        # Some people are quicker than others at getting it out, and at getting it in again.
        if (today.weekday() == 0 or dice.random() < .25) and OUT + dice.randrange(75) <= now < IN - dice.randrange(100):
            found[home] = [[p.coat, p.age(today) < SMALL] for p in people[:4]]
    return found
