"""
What you dream about when you have a nap.

The dreams are about people who really live here, doing something that they really wouldn't. Each nap
has one, and you won't get the same sort twice until you have had them all. When you wake up you can
go and tell whoever was in it, if you think that's wise.

Everybody else has dreams as well. They're made out of where somebody was yesterday, and who's on their mind, so if you know those you can
work out whose is whose. They'll only tell you about it in the morning if you ask, and nobody will say who it was that they dreamt about.

Everything here uses dice of its own, so that nothing else depends on it.
"""
import random

from . import lostproperty, resident, sheep

DAY = 1440
MOST_KEPT = 16

# {a} was in it, and {b} sometimes. {their} belongs to {a}. {ewe} is one of the sheep, and {cat} is one of the cats.
SCENES = {
    "giant": "{a} was as tall as the church, and was stepping over people very carefully, looking for {their} glasses.",
    "teapot": "{a} was the size of an egg cup, and lived in your teapot, and wanted to know when you were going to buy better tea.",
    "flying": "You could fly, and so could {a}, but {a} kept stopping to talk to people on roofs.",
    "forty": "There were forty of {a}, and only one chair.",
    "shop": "The sheep were running the shop. {ewe} was on the till, and wouldn’t give you any change.",
    "moon": "{a} had bought the Moon, and it had come in a van, and it wouldn’t go up the stairs.",
    "sea": "The whole village was under the sea, and nobody had mentioned it. {a} was taking a fish for a walk.",
    "bigcat": "{cat} was bigger than the church, and had gone to sleep on it. The service went ahead.",
    "organ": "You had to play the organ in front of everybody, and all the pipes were sausages. {a} said that you were flat.",
    "school": "You were late for school, in your pyjamas. {a} was the teacher, and the test was on Belgium.",
    "ducks": "The ducks were having a meeting about you, and {a} was taking the minutes.",
    "bus": "The bus came exactly on time. {a} waved it down, and it flapped twice, and flew away.",
    "soup": "The pond was soup. {a} was out in the middle in a boat, with a spoon, and said that it needed salt.",
    "door": "There was a door in your kitchen that you had never noticed. Behind it was {a}, who asked you to knock next time.",
    "postbox": "You were marrying the postbox. It was a lovely service, and {a} cried all the way through it.",
    "snail": "{a} was winning the Derby on a snail. {b} was second, on a wardrobe.",
}
TOLD = {
    "chatty": "{a} liked it so much that the whole village has now had the same dream.", "nosy": "{a} wants to know what else was in it, and what you had for supper.", "kind": "{a} is sorry to have bothered you while you were asleep.",
    "grumpy": "{a} would like you to ask, another time.", "shy": "{a} has gone bright red, and has promised not to do it again.", "proud": "{a} isn’t surprised to have been in it, and asks whether it was a big part.",
    "dreamy": "{a} says that you were in one last week, and that you were a lighthouse.", "tidy": "{a} would like to know what the place looked like. Was it clean?", "daring": "{a} is going to try it.",
    "honest": "{a} says that other people’s dreams are very dull, but that this one was all right.", "early": "{a} was up by then, and thinks that it must have been somebody else.", "nightowl": "{a} was awake at the time, and says that it’s quite possible.",
}
AGAIN = "{a} listened very politely."
# What everybody else dreams about, if that's where they were. Each of them needs a picture in web/dreams.js.
NIGHTS = {
    "church": [("giant", "Somebody I know was as tall as the church, and was stepping over people very carefully."), ("organ", "I had to play the organ, and all the pipes were sausages. Somebody I know was turning the pages.")],
    "pond": [("soup", "The pond was soup. Somebody I know was out in the middle in a boat, saying that it needed salt."), ("ducks", "The ducks were having a meeting about me, and somebody I know was taking the minutes.")],
    "school": [("school", "I was late for school, in my pyjamas. Somebody I know was the teacher, and the test was on Belgium.")],
    "pub": [("ceiling", "The pub was upside down, and somebody I know was sitting on the ceiling, and hadn’t spilt a drop.")],
    "allotments": [("rows", "Somebody I know was growing on the allotments, five of them in a row, and they were nearly ready.")],
    "bridge": [("river", "I was on the bridge, and the river was going up into the sky. Somebody I know was rowing up it.")],
    "wood": [("trees", "All the trees had come out of the wood, and were off to the shops. Somebody I know was seeing them across the road.")],
    "shop": [("shelf", "Somebody I know was on a shelf in the shop, next to the beans, and had been marked down to 40p.")],
    "bakery": [("loaf", "The bakery had made a loaf as big as a house, and somebody I know had moved into it.")],
    "green": [("carpet", "Somebody I know was rolling up the green, like a carpet, to sweep underneath it.")],
    "field": [("scarecrow", "Somebody I know was the scarecrow. The crows were queueing up for an autograph.")],
    "farm": [("scarecrow", "Somebody I know was the scarecrow. The crows were queueing up for an autograph.")],
    "hall": [("talk", "It was a talk in the hall, with slides, and all of the slides were of me. Somebody I know was giving it.")],
}
ASLEEP, DREAMT = 4, 3                            # how many people there are to choose from, and how many of them had a dream
PASSED = {
    "fond": ["{q} says that {p}’s in theirs all the time.", "{q} is very touched, and wants to know what they were wearing."],
    "cross": ["{q} would like {p} to stop it.", "{q} says that {p} might have asked."],
    "so so": ["{q} asks whether it was a big part.", "{q} had no idea that {p} had noticed them."],
}


def _book(village):
    return dict(dict(seen=[], past=[], had=0, night=None, nights=0, right=0), **(village.dreams or {}))


def begin(village):
    """The dream for the next nap. Nothing is remembered until you wake up."""
    book = _book(village)
    dice, today = random.Random(f"dream {village.seed} {village.minute} {book['had']}"), village.today()
    people = sorted((p for p in village.living() if p.age(today) >= 5 and not (p.you or p.guest or p.visiting)), key=lambda p: p.id)
    if len(people) < 2:
        return None
    new = [key for key in SCENES if key not in book["seen"]]
    last = book["past"][0]["key"] if book["past"] else ""
    key = dice.choice(new or [key for key in SCENES if key != last])
    a, b = dice.sample(people, 2)
    ewe, cat = dice.randrange(sheep.FLOCK), dice.randrange(len(village.cats)) if village.cats else 0
    if key == "bigcat" and not village.cats:
        key = "giant"
    there = [_face(p, today) for p in (a, b)] if "{b}" in SCENES[key] else [_face(a, today)] if "{a}" in SCENES[key] else []
    return dict(key=key, who=there, ewe=ewe, cat=cat, seed=dice.randrange(1000), told="",
                text=SCENES[key].format(a=a.name, b=b.name, their=a.their, ewe=sheep.flock(village)[ewe], cat=village.cats[cat]["name"] if village.cats else ""))


def _face(p, today):
    """What they looked like, because a dream doesn't change afterwards."""
    return dict(id=p.id, first=p.first, coat=p.coat, hat=p.hat, height=p.height, age=p.age(today))


def remember(village, dream):
    """You have woken up, and for once you can still remember it."""
    if not dream:
        return
    book = _book(village)
    today = village.today()
    dream = dict(dream, n=book["had"] + 1, date=f"{today.day} {today:%B} {today.year}")
    village.dreams = dict(book, had=book["had"] + 1, seen=book["seen"] + ([dream["key"]] if dream["key"] not in book["seen"] else []), past=([dream] + book["past"])[:MOST_KEPT])


def _about(village, dream):
    """Whoever it was about, if they still live here."""
    p = village.people.get(dream["who"][0]["id"]) if dream["who"] else None
    return p if p and p.alive else None


def tell(village, n):
    """Go and tell somebody that they were in it."""
    book = village.dreams
    dream = next((d for d in book["past"] if type(n) is int and d["n"] == n), None) if book else None
    if not dream:
        raise ValueError("you have forgotten that one")
    p = _about(village, dream)
    if not p:
        raise ValueError("there is nobody to tell")
    if dream["told"]:
        raise ValueError(f"you have told {p.first} already")
    dream["told"] = next((TOLD[t] for t in p.traits if t in TOLD), AGAIN).format(a=p.first)
    resident.noticed(village, p, 4, "{me} had a funny dream and came round to describe it")
    return dict(ok=True, said=dream["told"])


def _on_their_mind(village, p, dice):
    """Who somebody's thinking about, and why, or None. The last thing that they remember comes first."""
    people = village.people
    for t, who, amount, what in reversed(p.memories):
        q = people.get(who)
        if q and q.alive and not (q.left or q.guest or q.visiting) and village.minute - t < 14 * DAY and len(what) < 90:
            return q, f"is still thinking about {what}"
    near = [(abs(n), i) for i, n in p.relations.items() if i in people and people[i].alive and not (people[i].left or people[i].guest or people[i].visiting) and (n >= 30 or n <= -20)]
    if not near:
        return None
    q = people[dice.choice(sorted(near, reverse=True)[:3])[1]]
    if p.relations[q.id] < 0:
        return q, f"can’t stand {q.name}"
    return q, f"is married to {q.name}" if p.partner == q.id else f"is very fond of {q.name}"


def _sleepers(village, dice):
    """Everybody who might have had a dream worth telling: (who, somewhere that they spent some time, for how long, who's on their mind, why)."""
    days, able = lostproperty.yesterday(village), []
    for p in sorted(village.living(), key=lambda p: int(p.id[1:])):
        if p.you or p.guest or p.visiting or p.left or p.age(village.today()) < 5 or p.id not in days:
            continue
        spent = {}
        for place, since, until in days[p.id]:
            if place in NIGHTS:
                spent[place] = spent.get(place, 0) + until - since
        mind = _on_their_mind(village, p, dice)
        spent = {k: n for k, n in spent.items() if n >= 40}
        if spent and mind:
            place = dice.choice(sorted(spent))
            able.append((p, place, spent[place], *mind))
    return able


def _alike(a, b):
    """How easy two of them would be to muddle up."""
    return (a[1] == b[1]) * 2 + (a[3].coat == b[3].coat) + (a[3].hat == b[3].hat)


def ask(village):
    """Ask a few people what they dreamt about. It's always about somebody, and they'd rather not say who."""
    book, day = _book(village), village.minute // DAY
    if book["night"] and book["night"]["day"] == day:
        raise ValueError("you’ve heard what everybody dreamt about")
    dice, best = random.Random(f"last night {village.seed} {day}"), None
    able = _sleepers(village, dice)
    for _ in range(80):
        if len(able) < ASLEEP:
            break
        some = dice.sample(able, ASLEEP)
        # They were all in different places, although whoever slept like a log might have been in one of them, too.
        if len({s[1] for s in some[:DREAMT]}) < DREAMT:
            continue
        # No two of them can have been in the same place with the same sort of person on their mind, or there'd be no telling.
        pairs = [(a, b) for n, a in enumerate(some) for b in some[n + 1:]]
        if len({s[3].id for s in some}) < ASLEEP or any(a[1] == b[1] and (a[3].coat, a[3].hat) == (b[3].coat, b[3].hat) for a, b in pairs):
            continue
        score = sum(_alike(a, b) for a, b in pairs)
        if best is None or score > best[0]:
            best = (score, some)
    if not best:
        raise ValueError("nobody can remember what it was about")
    some, today, dreamt = best[1], village.today(), []
    for p, place, spent, q, why in some[:DREAMT]:
        key, text = dice.choice(NIGHTS[place])
        dreamt.append(dict(who=[_face(q, today)], key=key, ewe=0, cat=0, text=text, by=p.id, told=""))
    dice.shuffle(some)
    people = [dict(id=p.id, first=p.first, name=p.name, on=q.id, text=f"spent {_long(spent)} {lostproperty._where(village, place)}, and {why}.") for p, place, spent, q, why in some]
    village.dreams = dict(book, nights=book["nights"] + 1, night=dict(day=day, dreams=dreamt, people=people, said=None))


def _long(minutes):
    hours = round(minutes / 60)
    return "a few minutes" if minutes < 20 else "half an hour" if minutes < 45 else "an hour" if hours <= 1 else f"{('two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine')[hours - 2]} hours" if hours < 10 else "all day"


def _night(village, over):
    book = _book(village)
    night = book["night"]
    if not night or night["day"] != village.minute // DAY or bool(night["said"]) != over:
        raise ValueError("everybody’s forgotten what it was" if not over else "you don’t know whose it was yet")
    return book, dict(night)


def whose(village, picks):
    """Say whose each of them was. You only get to say it once."""
    book, night = _night(village, False)
    known = {p["id"] for p in night["people"]}
    if type(picks) is not list or len(picks) != DREAMT or not all(type(i) is str and i in known for i in picks) or len(set(picks)) != DREAMT:
        raise ValueError("every dream has got to be somebody’s, and nobody had two")
    night["said"] = picks
    village.dreams = dict(book, night=night, right=book["right"] + all(i == d["by"] for i, d in zip(picks, night["dreams"])))


def pass_on(village, n):
    """Tell whoever was in it who it was that dreamt about them."""
    book, night = _night(village, True)
    if type(n) is not int or not 0 <= n < DREAMT:
        raise ValueError("nobody dreamt that")
    dream = dict(night["dreams"][n])
    p, q = village.people.get(dream["by"]), village.people.get(dream["who"][0]["id"])
    if dream["told"] or not (p and q and p.alive and q.alive) or q.you or p.left or q.left:
        raise ValueError("there’s nobody to tell")
    feels = q.relations.get(p.id, 0)
    how = "fond" if feels >= 30 else "cross" if feels <= -20 else "so so"
    dream["told"] = random.Random(f"passed on {village.seed} {night['day']} {n}").choice(PASSED[how]).format(p=p.first, q=q.first)
    village.recall(q, p, -4 if how == "cross" else 6, f"{p.first} had a dream with {q.first} in it")
    night["dreams"] = [dream if i == n else d for i, d in enumerate(night["dreams"])]
    village.dreams = dict(book, night=night)
    return dict(ok=True, said=dream["told"])


def _last_night(village, book):
    night = book["night"]
    if not night or night["day"] != village.minute // DAY:
        return None
    over, people = bool(night["said"]), village.people
    dreamt = []
    for d in night["dreams"]:
        q, p = people.get(d["who"][0]["id"]), people.get(d["by"])
        # Nothing on the page says who it was until you've had your go.
        one = dict(key=d["key"], ewe=0, cat=0, text=d["text"], who=[dict(d["who"][0], id=d["who"][0]["id"], first="")])
        if over:
            one.update(by=d["by"], about=dict(id=q.id, first=q.first, you=bool(q.you)), told=d["told"], tell=bool(not d["told"] and p and p.alive and not p.left and q.alive and not q.left and not q.you))
        dreamt.append(one)
    return dict(day=night["day"], dreams=dreamt, people=[{k: p[k] for k in ("id", "first", "name", "on", "text")} for p in night["people"]], said=night["said"], faces=[_face(people[p["on"]], village.today()) for p in night["people"]])


def page(village):
    book = _book(village)
    return dict(night=_last_night(village, book), nights=book["nights"], right=book["right"], had=book["had"], seen=len(book["seen"]), kinds=len(SCENES), past=[dict(d, tell=bool(_about(village, d)) and not d["told"]) for d in book["past"]])
