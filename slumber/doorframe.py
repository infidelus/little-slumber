"""
The pencil marks on the door frame.

Every family with children has got them, one for each birthday, going up the side of the
kitchen door. They're worked out from when each child was born and how tall they're going to
be, so they've always been there, and they always say the same. Now and then somebody's due to
be measured, and you can hold the pencil. Children would all like to be taller than they are,
apart from the ones who've got their reasons, so look at them carefully before you make a mark.

How tall children are at each age, next to how tall they'll be in the end, is more or less what
it says on the chart at the surgery.
"""
import random
from datetime import date, timedelta

from . import resident, words

DAY = 1440
DUE = 60                                                                       # days, before there'd be anything to see
STAR = 5
CLOSE = 1                                                                      # centimetres
HIGHEST, LOWEST = 200, 60
# How much of their grown-up height somebody's got to, on each birthday from the second to the eighteenth.
SO_FAR = [.50, .555, .605, .645, .685, .72, .755, .79, .82, .85, .885, .92, .95, .973, .988, .996, 1]
ADULT = dict(short=158, middling=169, tall=182)
# Everything that they might try: where on them it is, what it does to them in centimetres, and what they say when you've noticed.
TRICKS = dict(
    hat=("top", 9, ["“I always wear it indoors.”", "“I’d forgotten that I’d got it on.”"]),
    hair=("top", 11, ["“It just does that.” There’s a comb in the sink, and it’s still wet.", "“It’s part of me, so it counts.”"]),
    chin=("face", 3, ["“I was looking at the ceiling. It’s interesting.”", "“That’s just how I stand now.”"]),
    cheeks=("face", 2, ["“I was holding my breath. It makes you longer.”", "“Mmmf,” and then a good deal of air."]),
    slouch=("middle", -9, ["“If I’m the shortest, I don’t have to reach the top shelf for everybody.”", "“These trousers have got to last until the summer.”"]),
    jumper=("middle", -4, ["“It’s warmer like this.” They were halfway down inside it.", "“I’m not hiding. I’m wearing it.”"]),
    toes=("feet", 7, ["“That’s how long my feet are.”", "“I wasn’t on tiptoe. I was about to be.”"]),
    books=("feet", 6, ["“You said to stand up straight. You didn’t say on what.”", "“I’m reading those.”"]),
    boots=("feet", 5, ["“They’re slippers.” They’re not slippers.", "“It’s muddy.” It isn’t, in the kitchen."]),
)
WHERE = dict(top="the top of {n}’s head", face="{n}’s face", middle="how {n} is standing", feet="{n}’s feet")
LIKES = dict(chatty="cheeks", nosy="chin", kind="jumper", grumpy="slouch", shy="jumper", proud="hair", dreamy="chin", tidy="hair", daring="books", honest="toes", early="boots", nightowl="slouch")
FINE = ["“What?” said {n}. There’s nothing wrong there.", "That’s all just as it should be. {n} looks hurt.", "There’s nothing the matter with that. “I know,” said {n}."]
TOO_HIGH = ["That mark’s in the air, and {n} isn’t. You’ve rubbed it out.", "You could post a letter between the book and {n}. You’ve rubbed it out."]
TOO_LOW = ["{n} says that the book’s on their nose, more or less. You’ve rubbed it out.", "{n} would have to be a good deal flatter. You’ve rubbed it out."]
NOT_YET = ["Somebody’s had a look, and doesn’t believe a word of it. It’s been rubbed out. {n} isn’t quite standing as they should be.", "You made the mark, and then {n} moved, and it was nowhere near. Have another look at them."]


def _book(village):
    return dict(dict(now=None, number=0, good=0, first=0, marks={}), **(village.doorframe or {}))


def _born(p):
    return date.fromisoformat(p.born)


def _measurable(village, p):
    return p.alive and not (p.left or p.you or p.guest or p.visiting) and 2 <= p.age(village.today()) < 18 and p.home in village.map.places


def in_the_end(village, p):
    """How tall they're going to be. It's about halfway between their parents, and then a bit of luck."""
    parents = [ADULT.get(village.people[i].height, 169) for i in p.parents if i in village.people]
    return sum(parents or [169]) / len(parents or [169]) + random.Random(f"how tall {village.seed} {p.id}").uniform(-8, 9)


def how_tall(village, p, day):
    """In centimetres, on any day after they were two."""
    years = (day - _born(p)).days / 365.25
    at = min(max(years - 2, 0), len(SO_FAR) - 1)
    n = min(int(at), len(SO_FAR) - 2)
    return round(in_the_end(village, p) * (SO_FAR[n] + (SO_FAR[n + 1] - SO_FAR[n]) * (at - n)))


def _birthday(born, age):
    try:
        return born.replace(year=born.year + age)
    except ValueError:                                                         # the 29th of February
        return date(born.year + age, 2, 28)


def marks(village, p):
    """Every mark of theirs on the door frame: one for each birthday, and the ones that you've made."""
    born, today = _born(p), village.today()
    found = [dict(age=n, cm=how_tall(village, p, _birthday(born, n)), on=_birthday(born, n).isoformat(), yours=False) for n in range(2, 18) if _birthday(born, n) <= today]
    for t, cm in _book(village)["marks"].get(p.id, []):
        day = village.date_of(t)
        found.append(dict(age=p.age(day), cm=cm, on=day.isoformat(), yours=True))
    return sorted(found, key=lambda m: (m["on"], m["yours"]))


def due(village, p):
    yours = _book(village)["marks"].get(p.id)
    return not yours or village.minute - yours[-1][0] >= DUE * DAY


def children(village):
    """Everybody who's the right size for it, family by family."""
    return sorted((p for p in village.living() if _measurable(village, p)), key=lambda p: (int(p.home[4:]), p.born, p.id))


def _now(village, book):
    now = book["now"]
    return now if now and now["who"] in village.people and _measurable(village, village.people[now["who"]]) else None


def start(village, who):
    book = _book(village)
    p = village.people.get(who) if type(who) is str else None
    if not p or not _measurable(village, p):
        raise ValueError("there isn’t anybody of that size there")
    if not due(village, p):
        raise ValueError(f"{p.first} hasn’t had time to grow since the last one")
    dice = random.Random(f"door frame {village.seed} {book['number']} {who}")
    tried, spots = [], set()
    favourites = [LIKES[t] for t in p.traits if t in LIKES]
    others = sorted(TRICKS)
    dice.shuffle(others)
    for key in favourites + others:
        if len(tried) < (2 if book["good"] < 2 else 3) and TRICKS[key][0] not in spots:
            tried.append(key)
            spots.add(TRICKS[key][0])
    village.doorframe = dict(book, number=book["number"] + 1, now=dict(number=book["number"], who=who, t=village.minute, cm=how_tall(village, p, village.today()), tricks=tried, spotted=[], fuss=0, said="", done=False))


def _holding(village, number):
    book = _book(village)
    now = _now(village, book)
    if not now or now["done"] or type(number) is not int or number != now["number"]:
        raise ValueError("there’s nobody standing at the door")
    return book, dict(now), village.people[now["who"]]


def look(village, number, where):
    """Is there something not quite right about them?"""
    book, now, p = _holding(village, number)
    if type(where) is not str or where not in WHERE:
        raise ValueError("have a look at somewhere else")
    dice = random.Random(f"look {village.seed} {number} {where} {now['fuss']}")
    key = next((k for k in now["tricks"] if k not in now["spotted"] and TRICKS[k][0] == where), None)
    if key:
        now.update(spotted=[*now["spotted"], key], said=dice.choice(TRICKS[key][2]))
    else:
        now.update(fuss=now["fuss"] + 1, said=dice.choice(FINE).format(n=p.first))
    village.doorframe = dict(book, now=now)


def mark(village, number, cm):
    book, now, p = _holding(village, number)
    if type(cm) is not int or not LOWEST <= cm <= HIGHEST:
        raise ValueError("the pencil won’t reach")
    dice = random.Random(f"mark {village.seed} {number} {now['fuss']}")
    if len(now["spotted"]) < len(now["tricks"]) or abs(cm - now["cm"]) > CLOSE:
        ways = NOT_YET if len(now["spotted"]) < len(now["tricks"]) else TOO_HIGH if cm > now["cm"] else TOO_LOW
        now.update(fuss=now["fuss"] + 1, said=dice.choice(ways).format(n=p.first))
        village.doorframe = dict(book, now=now)
        return
    before = marks(village, p)
    last, grown = before[-1] if before else None, now["cm"] - before[-1]["cm"] if before else 0
    said = f"{p.first} is {now['cm']} centimetres."
    if last:
        since = "the last time that you did it" if last["yours"] else "on the last birthday"
        said += f" That’s {words.NUMBERS[grown] if grown < len(words.NUMBERS) else grown} more than {since}." if grown > 0 else f" That’s the same as {since}. {p.first} would like it done again."
    for i in p.parents:
        parent = village.people.get(i)
        if parent and parent.alive and not parent.left and now["cm"] > ADULT.get(parent.height, 169):
            said += f" It’s also more than {parent.first}, who’s been told."
            break
    now.update(done=True, said=said)
    mine = dict(book["marks"])
    mine[p.id] = ([*mine.get(p.id, []), [village.minute, now["cm"]]])[-40:]
    book.update(good=book["good"] + 1, marks={i: m for i, m in mine.items() if i in village.people and village.people[i].alive})
    if not now["fuss"]:
        book["first"] += 1
        if book["first"] == STAR:
            me = resident.you(village) if village.you else None
            village.tell(f"{me.name if me else 'Somebody'} has measured five children without being fooled once. The doctor has asked where the pencil came from.", "village", 3, [me] if me else [])
    village.doorframe = dict(book, now=now)
    resident.noticed(village, p, 3, f"{{me}} wrote down how tall {p.first} was, and got it right")


def leave(village):
    village.doorframe = dict(_book(village), now=None)


def tally(village):
    book = _book(village)
    return book["good"], book["first"] >= STAR


def page(village):
    book = _book(village)
    now, kids, shown = _now(village, book), children(village), None
    if now:
        p = village.people[now["who"]]
        shown = dict(number=now["number"], who=p.id, first=p.first, name=p.name, home=p.home, cm=now["cm"], tricks=[] if now["done"] else [k for k in now["tricks"] if k not in now["spotted"]], sizes={k: TRICKS[k][1] for k in now["tricks"]},
                     fuss=now["fuss"], said=now["said"], done=now["done"], where={k: w.format(n=p.first) for k, w in WHERE.items()})
    doors = {}
    for p in kids:
        doors.setdefault(p.home, []).append(dict(id=p.id, name=p.name, first=p.first, age=p.age(village.today()), coat=p.coat, due=due(village, p), marks=marks(village, p)))
    good, star = tally(village)
    return dict(now=shown, doors=[dict(id=h, name=village.map.places[h]["name"], kids=found) for h, found in doors.items()], good=good, first=book["first"], star=star, need=STAR, lowest=LOWEST, highest=HIGHEST)
