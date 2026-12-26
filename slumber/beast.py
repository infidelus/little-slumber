"""
The Beast.

One evening in the autumn, when the nights are drawing in, somebody on their way home
passes a cat in the dark. It is a real one: it is one of the five, it really is there, and
so is the person who sees it. By the time that they have got home it is a bit bigger.

After that, whoever passes the same cat in the dark sees the Beast. How big it is depends on
how many people have seen it already, and a little on who is telling you. But everybody also
notices one thing about it, and that is always true, however they put it. The cats have four
marks each, and no two of them have the same four, so it can be worked out.

It lasts for ten days, with a Beast Watch in the middle. If you find out which cat it is you
can tell everybody, or not. It uses dice of its own, so that nothing else depends on it.
"""
import random
from datetime import date

from . import missed, resident

DAY = 1440
FIRST, LAST = (9, 24), (10, 6)          # it starts on one of these, or on the first night after that when anybody passes a cat
LASTS = 10                              # days, and then people have other things to talk about
ENOUGH = 12                             # sightings
APART = 11 * 60                         # minutes between them. It takes that long to tell everybody
WATCH = 4                               # how many days after the first sighting they go and sit out for it
STARTS, ENDS = 20 * 60, 22 * 60
CLOSE = 6                               # how near the cat has to come, in squares, to get some of a sandwich

# What it was the size of, and how tall that is in metres. A cat is about a quarter of a metre.
SIZES = [("a good deal bigger than a cat", .4), ("the size of a fox", .5), ("the size of a Labrador, at least", .65), ("the size of a big dog, and that was sitting down", .85), ("the size of a calf", 1.05), ("the size of a small pony", 1.25),
         ("as big as a cow", 1.5), ("the size of a horse", 1.75), ("the size of a horse, and it was crouching", 2.05), ("as tall as a door", 2.35), ("the size of the mobile library", 2.75), ("the size of the bus", 3.1),
         ("the size of the bus, with somebody standing on it", 3.6)]
# What it said on the form. The first answer to each is what most cats would give.
MARKS = {"tail": ("straight", "bent"), "ears": ("whole", "torn"), "feet": ("dark", "white"), "collar": ("none", "bell")}
SAID = {
    "straight": ["Its tail was as straight as a flagpole, and nearly as long.", "It had a tail like a broom handle. There wasn’t a bend in it anywhere.", "You could have hung curtains from its tail. It was dead straight."],
    "bent": ["Its tail had a great bend in it, like a drainpipe.", "It had a tail like a bolt of lightning. It went along, and then it went up.", "The end of its tail was round a corner before the rest of it was."],
    "whole": ["Its ears were perfect. They came to two sharp points, like something on a cathedral.", "It had both of its ears, and it was listening to me with them.", "I saw its ears against the Moon, or against a street lamp. They were like two steeples."],
    "torn": ["There was a piece missing out of one ear. Something must have fought it, and lost.", "One of its ears had a bite out of it. I don’t like to think what did the biting.", "You could have posted a letter through the hole in its ear."],
    "dark": ["It was the same colour all the way down to the claws.", "I couldn’t see its feet at all. They were as dark as the rest of it.", "There was nothing to see where its feet were. It might have been floating."],
    "white": ["It had enormous white paws, like four dinner plates.", "Its feet were shining white. I thought at first that it was wearing slippers.", "It had been standing in something white, right up to the ankles. Or else it had socks."],
    "none": ["It didn’t make a sound. Not one. It just went past, like a cloud.", "It was wearing nothing round its neck. Nobody has ever got near enough to try.", "You wouldn’t know that it was there. There was no noise at all, except for me."],
    "bell": ["There was a terrible clanking as it moved, as if it had broken off a chain.", "I heard it before I saw it. Something at its throat was ringing, like a knell.", "It jingled. I can’t tell you how horrible it was. It jingled at me."],
}
PLAIN = {"straight": "a straight tail", "bent": "a bend in the tail", "whole": "both ears whole", "torn": "a piece out of one ear", "dark": "feet the same colour as the rest", "white": "white feet", "none": "no collar", "bell": "a bell on the collar"}
BIGGER, SMALLER = ("chatty", "proud", "dreamy"), ("honest", "tidy")
BRAVE = ("daring", "nosy", "nightowl", "proud", "dreamy", "chatty")
WHERE = {"green": "on the green", "pond": "by the pond", "wood": "in the wood", "bridge": "by the bridge", "field": "in Far Field", "allotments": "at the allotments", "churchyard": "in the churchyard"}
# What people say to each other about it.
TALK = [["Have you seen it yet, {b}?", "I’ve seen something, {a}. I’m saying that it was it.", "How big?", "How big was yours?"],
        ["They ought to do something about that Beast, {b}.", "What would you like them to do?", "Put up a sign.", "It can’t read, {a}."],
        ["I’m not going out after dark, {b}. Not with that about.", "You’ve never gone out after dark, {a}.", "And now I’ve got a reason."],
        ["I put a saucer of milk out for it, {b}.", "And did it come?", "Something did. Every drop had gone.", "It’ll be back, then."]]


def marks(village):
    """The four marks of each of the cats. No two of them are the same."""
    dice, found = random.Random(f"marks {village.seed}"), []
    while len(found) < len(village.cats):
        one = {part: dice.choice(answers) for part, answers in MARKS.items()}
        if one not in found:
            found.append(one)
    return found


def describe(one):
    """The marks of one cat, in words."""
    tail, ears, feet, collar = (PLAIN[one[part]] for part in MARKS)
    return f"It has {tail}, {ears}, {feet}, and {collar}."


def current(village):
    """The Beast, for as long as anybody is talking about it."""
    beast = village.beast
    return beast["now"] if beast else None


def _book(village):
    if not village.beast:
        village.beast = dict(now=None, past=[], year=0)
    return village.beast


def _name(village):
    return f"the Beast of {village.names['village']}"


def _nearest(village, x, y):
    places = [(abs(p["door"][0] - x) + abs(p["door"][1] - y), key) for key, p in village.map.places.items()]
    return min(places)[1]


def _may_begin(village):
    today = village.today()
    if village.beast and village.beast["year"] == today.year:
        return False
    first, last = date(today.year, *FIRST), date(today.year, *LAST)
    begins = first.toordinal() + random.Random(f"beast {village.seed} {today.year}").randrange((last - first).days + 1)
    return begins <= today.toordinal() <= last.toordinal() + 4


def _seen(village, only=None, near=5):
    """Somebody who is out in the dark, and the cat that they have just gone past."""
    out = sorted((p for p in village.living() if village.is_adult(p) and not (p.place or p.you or p.guest)), key=lambda p: p.id)
    found = [(abs(cat["x"] - p.x) + abs(cat["y"] - p.y), n, p) for p in out for n, cat in enumerate(village.cats) if only in (None, n)]
    found = [f for f in found if f[0] <= near]
    return min(found, key=lambda f: (f[0], f[1], f[2].id))[1:] if found else (None, None)


def watch(village):
    """Every ten minutes."""
    now = current(village)
    if now and village.minute >= now["ends"]:
        return _forgotten(village)
    if not now and not _may_begin(village):
        return None
    if now and village.minute % DAY in range(STARTS, ENDS) and village.minute // DAY == now["watch"]["day"]:
        door = village.map.places[now["watch"]["place"]]["door"]
        for cat in village.cats:
            if abs(cat["x"] - door[0]) + abs(cat["y"] - door[1]) <= CLOSE and cat["name"] not in now["watch"]["came"]:
                now["watch"]["came"].append(cat["name"])
    if not village.is_dark() or now and (len(now["seen"]) >= ENOUGH or village.minute - now["seen"][-1]["t"] < APART):
        return None
    # They look harder if nobody has seen anything for a day.
    near = 9 if now and village.minute - now["seen"][-1]["t"] > DAY else 5
    number, person = _seen(village, now["cat"] if now else None, near)
    if person and not (now and any(s["who"] == person.id for s in now["seen"][-3:])):
        _sighting(village, number, person)


def _sighting(village, number, person):
    book, year = _book(village), village.today().year
    if not book["now"]:
        book.update(year=year, now=dict(year=year, cat=number, ends=(village.minute // DAY + LASTS) * DAY + 8 * 60, seen=[], wrong=[], tried=-1, solved=False,
                                        watch=dict(day=village.minute // DAY + WATCH, place="", came=[], went=[], said="")))
    now = book["now"]
    n, cat, dice = len(now["seen"]), village.cats[now["cat"]], random.Random(f"beast {village.seed} {year} {len(now['seen'])}")
    # What most of the cats have in common gets noticed first, so that it isn't all over by the second night.
    all_marks = marks(village)
    order = list(MARKS)
    random.Random(f"order {village.seed} {year}").shuffle(order)
    order.sort(key=lambda part: -sum(m[part] == all_marks[now["cat"]][part] for m in all_marks))
    part = order[n % len(order)]
    mark = all_marks[now["cat"]][part]
    said = SAID[mark][n // len(order) % len(SAID[mark])]
    size = n + any(t in person.traits for t in BIGGER) - any(t in person.traits for t in SMALLER)
    size = max(0, min(len(SIZES) - 1, size))
    place = _nearest(village, cat["x"], cat["y"])
    now["seen"].append(dict(t=village.minute, who=person.id, at=[cat["x"], cat["y"]], place=place, size=size, part=part, mark=mark, said=said))
    where, how = village.place_name(place), SIZES[size][0]
    if n == 0:
        text = f"{person.name} has seen something in the dark, near {where}. It was {how}. \u201c{said}\u201d"
    else:
        text = dice.choice([f"{person.name} has seen {_name(village)}, near {where}. It is now {how}. \u201c{said}\u201d",
                            f"{_name(village)} has been seen again, near {where}, by {person.name}. It was {how}. \u201c{said}\u201d",
                            f"{person.name} met {_name(village)} near {where}, and says that it was {how}. \u201c{said}\u201d"])
    village.tell(text, "beast", 7 if n in (0, 5) else 4, [person])
    person.mood += 4                         # it is the most attention that they have had all year


# -- the Beast Watch -----------------------------------------------------------------------
def event(village):
    """Four days in, some people go and sit out for it, wherever it was seen last."""
    now = current(village)
    if not now or now["watch"]["day"] != village.minute // DAY:
        return None
    x, y = now["seen"][-1]["at"]
    doors = {key: village.map.places[key]["door"] for key in WHERE}
    place = min(WHERE, key=lambda key: (abs(doors[key][0] - x) + abs(doors[key][1] - y), key))
    busy = {i for e in village.events if e["end"] > STARTS - 30 for i in e.get("going", [])}
    dice = random.Random(f"beast watch {village.seed} {now['year']}")
    keen = [p for p in sorted(village.living(), key=lambda p: p.id) if village.is_adult(p) and not (p.you or p.guest or p.visiting) and p.id not in busy and p.job not in ("landlord", "barstaff")]
    dice.shuffle(keen)
    keen.sort(key=lambda p: -sum(t in BRAVE for t in p.traits))
    now["watch"].update(place=place, came=[], went=[p.id for p in keen[:dice.randint(5, 8)]])
    return dict(key="beastwatch", name="the Beast Watch", place=place, start=STARTS, end=ENDS, keen=0, grand=False, going=now["watch"]["went"][:])


def result(village):
    """What the Beast Watch saw."""
    now = current(village)
    if not now or now["watch"]["said"]:
        return None
    watched = now["watch"]
    there = [village.people[i] for i in watched["went"] if village.people[i].alive and village.people[i].place == watched["place"]]
    if len(there) < 2:
        text = f"Nobody much came to the Beast Watch {WHERE[watched['place']]}. They all said that they had been about to."
    else:
        came = watched["came"]
        saw = (f"Nothing came near them all night, except for {' and '.join([', '.join(came[:-1]), came[-1]] if len(came) > 1 else came)}, who had some of a sandwich." if came
               else f"The only thing that they saw was {there[1].first}, coming back from behind a tree. There was some screaming.")
        text = f"{len(there)} people sat out {WHERE[watched['place']]} for two hours to look for {_name(village)}. {saw}"
        for p in there:
            p.mood += 5
    watched["said"] = text
    return text, there[:2]


# -- finding out ---------------------------------------------------------------------------
def accuse(village, number):
    """You say which cat it is. You get one go a day, because people talk."""
    now = current(village)
    if not now:
        raise ValueError("nobody is talking about the Beast any more")
    if type(number) is not int or not 0 <= number < len(village.cats):
        raise ValueError("that isn’t one of the cats")
    if now["solved"]:
        raise ValueError("you know which one it is already")
    if number in now["wrong"]:
        raise ValueError("it wasn’t that one yesterday, either")
    if now["tried"] == village.minute // DAY:
        raise ValueError("one a day is enough. You will get a name for yourself among the cats")
    now["tried"] = village.minute // DAY
    cat = village.cats[number]
    if number != now["cat"]:
        now["wrong"].append(number)
        differs = next((s for s in now["seen"] if marks(village)[number][s["part"]] != s["mark"]), None)
        why = f"{village.people[differs['who']].first} saw something with {PLAIN[differs['mark']]}, and {cat['name']} hasn’t got that" if differs else "But nobody can say yet why it isn’t, so it was a good guess"
        return f"You follow {cat['name']} about for a whole evening. It isn’t {cat['name']}. {why}."
    now["solved"] = True
    return f"You wait in the dark with a tin of sardines, and the Beast comes round the corner. It is {cat['name']}. {cat['name']} looks at you, and then at the sardines."


def decide(village, tell):
    """Now that you know, you can say so. You don't have to."""
    now = current(village)
    if not now or not now["solved"]:
        raise ValueError("you would have to know which one it is first")
    if type(tell) is not bool:
        raise ValueError("say it or don’t say it")
    cat, seen = village.cats[now["cat"]], _witnesses(village, now)
    if not tell:
        if now.get("quiet"):
            raise ValueError("you are already not saying anything")
        now["quiet"] = True
        return f"You don’t say a word. {cat['name']} looks back at you over one shoulder, and very slowly shuts one eye."
    owner = next((p for p in sorted(village.living(), key=lambda p: p.id) if p.home == cat["home"] and village.is_adult(p) and not p.guest), None)
    biggest = SIZES[max(s["size"] for s in now["seen"])][0]
    village.tell(f"{_name(village)} turns out to be {cat['name']}, the cat from {village.place_name(cat['home'])}, who is about ten inches high. It had been described as {biggest}. "
                 f"{len(seen)} {'people' if len(seen) != 1 else 'person'} would like it to be known that it was very dark.", "beast", 9, ([owner] if owner else []) + seen[:1])
    for p in seen:
        p.mood -= 4
        if set(p.traits) & {"proud", "grumpy"}:
            resident.noticed(village, p, -6, f"{{me}} told everybody that what {p.first} had seen was a cat")
        if owner and p is not owner:
            if set(p.traits) & {"proud", "grumpy"}:
                village.recall(p, owner, -7, f"{owner.first}’s cat turned out to be the Beast")
            else:
                village.recall(p, owner, 8, f"{p.first} was frightened out of {p.their} wits by {owner.first}’s cat, and they both laughed about it")
    if owner:
        owner.mood += 8
    _finish(village, "told")
    return f"By dinner time everybody has heard. {cat['name']} is given a fish, and can’t think why."


def _witnesses(village, now):
    return [village.people[i] for i in dict.fromkeys(s["who"] for s in now["seen"]) if village.people[i].alive]


def _finish(village, how):
    book, now = _book(village), current(village)
    book["past"].append(dict(year=now["year"], cat=village.cats[now["cat"]]["name"], seen=len(now["seen"]), size=max(s["size"] for s in now["seen"]), how=how))
    del book["past"][:-10]
    book["now"] = None


def _forgotten(village):
    now = current(village)
    seen, where = _witnesses(village, now), village.names["village"]
    ending = "The shop has two hundred tea towels with it on." if now.get("quiet") else "The general feeling is that it has gone to live in the next village, and that they are welcome to it."
    village.tell(f"Nobody has anything new to say about the Beast of {where}, which has been seen {len(now['seen'])} time{'s' if len(now['seen']) != 1 else ''}, and never by daylight. {ending}", "beast", 6, seen[:1])
    _finish(village, "quiet" if now.get("quiet") else "known" if now["solved"] else "")


def talk(village):
    """Something to say about it, for anybody who has run out of weather."""
    return TALK if current(village) else []


# -- for the browser -----------------------------------------------------------------------
def on_the_map(village):
    """A notice, wherever it was seen last."""
    now = current(village)
    return dict(at=now["seen"][-1]["at"], n=len(now["seen"])) if now else None


def page(village):
    now, book = current(village), village.beast or {}
    past = [dict(year=p["year"], seen=p["seen"], size=SIZES[p["size"]][0], how=p["how"], cat=p["cat"] if p["how"] else "") for p in book.get("past", [])[::-1]]
    past = missed.told(village, "beast", past, lambda p: not p["how"])
    found = dict(on=bool(now), name=_name(village), past=past)
    if not now:
        return found
    day = village.minute // DAY

    def when(t):
        away = day - t // DAY
        return f"{'Today' if away == 0 else 'Yesterday' if away == 1 else f'{village.date_of(t):%A}'}, {village.clock(t)}"

    seen = [dict(when=when(s["t"]), who=dict(id=s["who"], name=village.people[s["who"]].name), place=village.place_name(s["place"]), size=SIZES[s["size"]][0], tall=SIZES[s["size"]][1],
                 part=s["part"], mark=s["mark"], said=s["said"], coat=village.people[s["who"]].coat, hat=village.people[s["who"]].hat, height=village.people[s["who"]].height,
                 age=village.people[s["who"]].age(village.today())) for s in now["seen"]]
    cats = [dict(name=cat["name"], colour=cat["colour"], marks=m, text=describe(m), wrong=n in now["wrong"]) for n, (cat, m) in enumerate(zip(village.cats, marks(village)))]
    watched = now["watch"]
    night = {0: "tonight", 1: "tomorrow night"}.get(watched["day"] - day, f"on {village.date_of(watched['day'] * DAY):%A} night")
    plan = watched["said"] or (f"There is a Beast Watch {night}, from eight until ten. Bring a torch, and something to sit on."
                               if watched["day"] >= day else "")
    return dict(found, seen=seen, cats=cats, tried=now["tried"] == day, solved=now["solved"], quiet=bool(now.get("quiet")), cat=now["cat"] if now["solved"] else None, plan=plan, left=max(0, now["ends"] // DAY - day))
