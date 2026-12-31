"""The birthday book: whose is when, and making them a card.

A card has a picture on the front, some paper, some words, and perhaps a number. Some of that goes down better with some people than with others,
and it depends on what they're like and what they do with their afternoons. You can post it up to a week before, and it's opened on the day.

It works the other way round as well: on your own birthday, whoever likes you will send you one, and they'll have chosen it themselves.
"""
import random
from datetime import date

from . import council, resident, seaside, visiting

EARLY = 7                      # how many days beforehand a card can go in the post
STAR = 6                       # how many people you have to delight for a gold star
FOND = 8                       # how much somebody has to like you before they'll send you a card

# What can go on the front, and the hobby that it's for. Some of them aren't for anybody in particular.
FRONTS = {"marrow": ("A marrow", "vegetables"), "fish": ("A fish", "fishing"), "robin": ("A robin", "birdwatching"), "bell": ("A bell", "bell-ringing"), "target": ("A dartboard", "darts"), "palette": ("Some paint", "painting"),
          "wool": ("A ball of wool", "knitting"), "cake": ("A cake", "baking"), "train": ("A train", "model trains"), "coin": ("An old coin", "metal detecting"), "quill": ("A feather, for writing with", "poetry"), "cards": ("Fifteen two", "cribbage"),
          "badger": ("A badger", ""), "flowers": ("Some flowers", ""), "boat": ("A boat, for no reason", "")}
PAPERS = ("cream", "blue", "pink", "yellow", "green")
# The words, then who likes them, and who doesn't.
WORDS = {"plain": ("Many happy returns.", ("shy", "tidy", "grumpy", "honest"), ("chatty",)),
         "fond": ("I’m very glad that you live here.", ("kind", "shy", "dreamy", "chatty"), ("grumpy",)),
         "rude": ("You don’t look it. You did yesterday.", ("daring", "honest", "nightowl", "nosy"), ("proud", "shy", "kind")),
         "poem": ("The year’s gone round, and so have you. It’s lost a button. You’ve lost two.", ("dreamy", "chatty", "nightowl"), ("honest", "grumpy")),
         "praise": ("To the finest person in the village, and not only today.", ("proud", "early", "kind"), ("shy", "honest")),
         "secret": ("I know something, but I’ll tell you on Thursday.", ("nosy", "daring", "early"), ("tidy", "proud"))}
YOUNG = 13                     # everybody younger than this wants the number on the front
MINDS = 40                     # and anybody proud who is older than this doesn't

WENT = {"delighted": ["{They} read it three times, and it’s in the middle of the mantelpiece.", "{They} showed it to the milkman, who hadn’t asked.", "{They} went quiet, and then went and put the kettle on.", "{They} moved the clock to make room for it."],
        "pleased": ["It’s on the mantelpiece, towards one end.", "{They} said that it was very nice, and meant it.", "{They} stood it up. It fell over. {They} stood it up again."],
        "polite": ["It’s behind the clock.", "{They} said “Ah,” and turned it over to see if there was more.", "It’s being used as a bookmark."]}
THANKS = {"delighted": 9, "pleased": 5, "polite": 2}
RECALLED = "{me} sent {p} just the right birthday card"
# What people put when it's your birthday, by what they're like.
FROM_THEM = {"chatty": "Many happy returns! I was only saying to somebody that it was your birthday, and they said was it, and I said yes, and there wasn’t room for the rest.", "nosy": "Many happy returns. How old is it? You can tell me.",
             "kind": "Many happy returns. There’s a cake on your step. Don’t trip over it.", "grumpy": "It’s your birthday. I suppose you know that.", "shy": "Happy birthday. (You don’t have to say anything.)",
             "proud": "Many happy returns. I made this card myself, as you’ll be able to tell.", "dreamy": "Happy birthday, for whenever it is.", "tidy": "Many happy returns. The envelope can be used again.",
             "daring": "Happy birthday! I climbed in and left this on the table.", "honest": "Many happy returns. It was the last card in the shop.", "early": "Happy birthday. I expect I’m the first.", "nightowl": "Happy birthday. It’s ten past two in the morning, so it’s today."}

PLAINLY = ["Many happy returns.", "Happy birthday, from all of us.", "With best wishes. See inside. (This is inside.)", "Happy birthday. Don’t open it before the day.", "Many happy returns, and I’ve still got your ladder."]


def _book(village):
    return dict(dict(sent=[], got=[], delighted=[]), **(village.birthdays or {}))


def able(village):
    return [p for p in sorted(village.living(), key=lambda p: int(p.id[1:])) if not (p.guest or p.visiting or p.dog)]


def next_one(person, today):
    """The day that their next birthday falls on, which might be today."""
    month, day = (int(n) for n in person.born[5:].split("-"))
    day = 28 if (month, day) == (2, 29) else day
    when = date(today.year, month, day)
    return when if when >= today else date(today.year + 1, month, day)


def reasons(person, card, age):
    """What's right with a card, and what's wrong with it."""
    good, bad, (_, hobby), (_, likes, not_) = [], [], FRONTS[card["front"]], WORDS[card["words"]]
    if hobby and hobby == person.hobby:
        good.append("front")
    elif card["front"] == "badger" and age < YOUNG:
        good.append("front")
    if set(likes) & set(person.traits) and not set(not_) & set(person.traits):
        good.append("words")
    if set(not_) & set(person.traits) and not set(likes) & set(person.traits):
        bad.append("words")
    if age < YOUNG and card["number"]:
        good.append("number")
    elif age < YOUNG or age >= MINDS and card["number"] and "proud" in person.traits:
        bad.append("number")
    return good, bad


def how_it_went(person, card, age):
    good, bad = reasons(person, card, age)
    score = len(good) - len(bad)
    return "delighted" if score >= 2 else "pleased" if score == 1 else "polite"


def _why(person, card, age):
    """Something to go on, for next year."""
    good, bad = reasons(person, card, age)
    if "words" in bad:
        return f"{person.first} wasn’t sure about the words."
    if "number" in bad:
        return f"{person.first} wanted a number on the front." if age < YOUNG else f"{person.first} would rather that it hadn’t had a number on it."
    if "front" not in good:
        return f"{person.first} looked at the picture for a while, to see what it had to do with anything."
    return "" if "words" in good or "number" in good else f"{person.first} liked the picture."


def _open(village, book, one, person):
    """It's the day, so the envelope is opened."""
    me, age = resident.you(village), person.age(village.today())
    how = how_it_went(person, one["card"], age)
    said = random.Random(f"card {village.seed} {person.id} {one['on']}").choice(WENT[how]).format(They="They" if person.plural else person.they.capitalize())
    one.update(how=how, said=said, why=_why(person, one["card"], age), age=age)
    if how == "delighted" and person.id not in book["delighted"]:
        book["delighted"].append(person.id)
    if me and how == "delighted":
        village.recall(person, me, THANKS[how], RECALLED.format(me=me.first, p=person.first))
    elif me:
        village.adjust(person, me, THANKS[how])


def send(village, who, card):
    person = next((p for p in able(village) if p.id == who), None) if isinstance(who, str) else None
    if not village.you:
        raise ValueError("you’ll have to move in first, or nobody will know who it’s from")
    if not person or person.you:
        raise ValueError("you’ll need to say who it’s for")
    if not (isinstance(card, dict) and isinstance(card.get("front"), str) and card["front"] in FRONTS and isinstance(card.get("words"), str) and card["words"] in WORDS and card.get("paper") in PAPERS and isinstance(card.get("number"), bool)):
        raise ValueError("there’s nothing on it yet")
    today, when = village.today(), next_one(person, village.today())
    if (when - today).days > EARLY:
        raise ValueError(f"it’s too early. {person.first} would only open it")
    book = _book(village)
    if any(one["who"] == who and one["on"] == when.isoformat() for one in book["sent"]):
        raise ValueError(f"you’ve already sent {person.first} one")
    one = dict(who=who, name=person.name, on=when.isoformat(), card={k: card[k] for k in ("front", "paper", "words", "number")}, how="", said="", why="", age=person.age(when))
    book["sent"] = [one] + book["sent"][:39]
    if when == today:
        _open(village, book, one, person)
    village.birthdays = book
    return "It’s gone through the door." if when == today else f"It’s in the post. {person.first} won’t open it until {when:%A}."


def on_the_day(village, person):
    """Called on the morning of a birthday."""
    today, book = village.today(), _book(village)
    if person.you:
        got = []
        for p in able(village):
            if not p.you and p.age(today) > 5 and p.relations.get(person.id, 0) >= FOND and p.traits:
                dice = random.Random(f"card for you {village.seed} {p.id} {today}")
                got.append(dict(who=p.id, name=p.name, text=p.traits, card=dict(front=next((k for k, (_, hobby) in FRONTS.items() if hobby == p.hobby), "flowers"), paper=dice.choice(PAPERS), number=not {"kind", "shy"} & set(p.traits)), fond=p.relations[person.id]))
        got.sort(key=lambda one: (-one.pop("fond"), int(one["who"][1:])))
        used = set()
        for one in got:                                  # nobody wants the same card twice
            ways = one["text"]
            way = next((w for w in ways if w not in used), None)
            one["text"] = FROM_THEM[way] if way else PLAINLY[int(one["who"][1:]) % len(PLAINLY)]
            used.add(way)
        book["got"] = [dict(on=today.isoformat(), age=person.age(today), cards=got[:12])] + book["got"][:4]
        if got:
            village.tell(f"{person.name} has had {len(got[:12])} birthday card{'' if len(got) == 1 else 's'}. The post van had to stop for a rest.", "birthday", 3, [person])
    else:
        one = next((one for one in book["sent"] if one["who"] == person.id and one["on"] == today.isoformat() and not one["how"]), None)
        if not one:
            return
        _open(village, book, one, person)
    village.birthdays = book


def my_day(village, month, day):
    """When your own birthday is. You stay the age that you are."""
    me = resident.you(village) if village.you else None
    if not me:
        raise ValueError("you’ll have to move in first")
    if not all(isinstance(n, int) and not isinstance(n, bool) for n in (month, day)):
        raise ValueError("there’s no such day")
    today, age = village.today(), me.age(village.today())
    try:
        date(2027, month, day)                           # a year without a 29th of February, because one birthday in four years isn't enough
    except (ValueError, OverflowError):
        raise ValueError("there’s no such day, or there isn’t every year")
    me.born = date(today.year - age - ((month, day) > (today.month, today.day)), month, day).isoformat()
    return "That’s been written in the book."


def page(village):
    today, book, me = village.today(), _book(village), resident.you(village) if village.you else None
    gone = set(seaside.away(village)) | set(visiting.away(village))
    rows = []
    for p in able(village):
        when = next_one(p, today)
        turns = when.year - int(p.born[:4])
        rows.append(dict(id=p.id, name=p.name, first=p.first, you=bool(p.you), month=when.month, day=when.day, off=(when - today).days, turns=turns, away=p.id in gone, like=[council.KINDS[t] for t in p.traits], hobby=p.hobby if p.age(today) > 4 else "", weekday=f"{when:%A}",
                         sent=any(one["who"] == p.id and one["on"] == when.isoformat() for one in book["sent"])))
    rows.sort(key=lambda r: (r["off"], int(r["id"][1:])))
    days = {}
    for r in rows:
        days.setdefault((r["month"], r["day"]), []).append(r["id"])
    return dict(people=rows, early=EARLY, month=today.month, day=today.day, me=dict(id=me.id, month=int(me.born[5:7]), day=int(me.born[8:])) if me else None, shared=[ids for ids in days.values() if len(ids) > 1],
                fronts=[dict(key=k, name=name) for k, (name, _) in FRONTS.items()], papers=list(PAPERS), words=[dict(key=k, text=text) for k, (text, _, _) in WORDS.items()], sent=book["sent"][:12], fresh=bool(book["got"]) and (today - date.fromisoformat(book["got"][0]["on"])).days < 7, got=book["got"], delighted=len(book["delighted"]))


def tally(village):
    n = len(_book(village)["delighted"])
    return n, n >= STAR
