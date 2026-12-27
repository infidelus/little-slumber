"""New Year's resolutions, on the door of the hall.

On New Year's Day six people write down how they are going to be different, and pin it up where everybody can see it,
which is the first mistake. One of them has promised to stop being who they are, and will be the first to go. One has
promised something that would have happened anyway, and will still be going at the end of January. The other four give
way one at a time in between. You can say who you think it will be, until the first of them cracks.

You can put one up yourself, too. The village can tell if you have broken it.
Everything here uses dice of its own, so that nothing else depends on it.
"""

import random

from . import missed, resident

DAY = 1440
OPENS, CRACKS, ENDS = 8 * 60, 11 * 60, 18 * 60
FIRST = 3                      # days before anybody gives way
OTHERS = (8, 13, 18, 24)       # and roughly when the ones in the middle do
MOST_PAST = 12

# What it says, whom it would be hardest for, who would have done it anyway, and how it ended.
VOWS = {
    "quiet": ("I will say less.", ["chatty"], ["shy"], "{a} had resolved to say less. It ended at the bus stop, when somebody said “How are you?”, and it is still going on."),
    "business": ("I will mind my own business.", ["nosy"], ["dreamy"], "{a} had resolved not to be nosy, and has been found inside a hedge. It is all about birds, says {a}, and it was somebody else’s hedge."),
    "cheerful": ("I will be cheerful before lunch.", ["grumpy"], ["kind"], "{a} had resolved to be cheerful before lunch. A bicycle went past, and that was the end of it."),
    "hello": ("I will say good morning first.", ["shy"], ["chatty"], "{a} had resolved to say good morning first, and has gone the long way round by Far Field so as not to have to."),
    "cup": ("I will not mention the cup.", ["proud"], [], "{a} had resolved not to mention the cup. It came up. {a} brought it up, in a bag, and it has been passed round."),
    "look": ("I will look before I jump.", ["daring"], ["tidy"], "{a} had resolved to look before jumping. {a} did look. It was on the way down, but it counts as looking, says {a}, from the pond."),
    "tact": ("I will say that it looks very nice.", ["honest"], ["kind"], "{a} had resolved to be tactful, and was asked about a hat. There was a very long pause, and everybody in it knew."),
    "lie-in": ("I will stay in bed until eight.", ["early"], ["nightowl"], "{a} had resolved to stay in bed until eight, and was seen at ten to five, on the green, telling a duck that it was only to check on the weather."),
    "bed": ("I will be in bed by ten.", ["nightowl"], ["early"], "{a} had resolved to be in bed by ten. {a} was in bed by ten. It was ten in the morning."),
    "no": ("I will say no to somebody.", ["kind"], ["grumpy", "honest"], "{a} had resolved to say no to somebody, and has been asked to lend a ladder. {a} has lent two, and is holding one of them."),
    "leave": ("I will leave something where it is.", ["tidy"], ["dreamy"], "{a} had resolved to leave things where they are. There was a teaspoon. Nobody else could see what was wrong with it."),
    "listen": ("I will listen to the ends of sentences.", ["dreamy"], ["nosy"], "{a} had resolved to listen to the ends of sentences. There was a cloud, and nobody knows what {a} has agreed to."),
}
KEPT = "It is the end of January, and {a} has kept a resolution for the whole of it. It was “{vow}” Everybody who knows {a} would like to point something out."

# Yours: what it says, the pages that you had better not open, and what is said if you do.
MINE = {
    "diaries": ("I will not read other people’s diaries.", ["diaries"], "It was open already, you say."),
    "listening": ("I will not listen to other people’s conversations.", ["listening"], "Both of the people that you were listening to have stopped talking, and are looking at you."),
    "pub": ("I will stay out of the pub.", ["darts", "skittles", "hapenny", "dominoes", "crib", "jigsaw"], "Everybody in there cheered. It made it worse."),
    "stars": ("I will not try to find out what is going to happen.", ["horoscope"], "You had to see whether it said that you would."),
}


def _dice(village, what):
    return random.Random(f"resolutions {village.seed} {village.today().year} {what}")


def _able(village):
    return sorted((p for p in village.living() if village.is_adult(p) and not (p.guest or p.visiting or p.you)), key=lambda p: p.id)


def _pin_up(village):
    """Six cards: one that goes against the grain, one that goes with it, and four that do neither."""
    dice, people = _dice(village, "who"), _able(village)
    dice.shuffle(people)
    today, cards, used = village.minute // DAY, [], set()

    def find(suits):
        for p in people:
            if any(card["who"] == p.id for card in cards):
                continue
            keys = [key for key in VOWS if key not in used and suits(bool(set(p.traits) & set(VOWS[key][1])), bool(set(p.traits) & set(VOWS[key][2])))]
            if keys:
                return p, dice.choice(keys)
        return None

    days = [FIRST] + [day + dice.randint(-1, 1) for day in OTHERS] + [None]
    for suits, day in zip([lambda hard, easy: hard and not easy] + [lambda hard, easy: not hard and not easy] * len(OTHERS) + [lambda hard, easy: easy and not hard], days):
        found = find(suits)
        if not found:
            return None
        used.add(found[1])
        cards.append(dict(who=found[0].id, key=found[1], at=None if day is None else (today + day) * DAY + CRACKS, broke=False))
    dice.shuffle(cards)
    return cards


def watch(village):
    today, now = village.today(), village.minute % DAY
    book = village.resolve
    if today.month != 1:
        if book and book["now"] and not book["now"]["over"]:       # somebody was away for the end of it
            _end(village)
        return
    if (not book or not book["now"] or book["now"]["year"] != today.year) and today.day == 1 and now >= OPENS:
        cards = _pin_up(village)
        if not cards:
            return
        village.resolve = book = dict(past=book["past"] if book else [], now=dict(year=today.year, cards=cards, guess=None, vow=None, over=False))
        village.tell("Six people have made New Year’s resolutions, and pinned them up on the door of the hall. There is a lot of interest, and some of it is in money.", "village", 5, [village.people[card["who"]] for card in cards])
    if not book or not book["now"] or book["now"]["year"] != today.year or book["now"]["over"]:
        return
    for card in sorted(book["now"]["cards"], key=lambda card: card["at"] or 0):
        if card["at"] is not None and not card["broke"] and village.minute >= card["at"]:
            card["broke"], person = True, village.people[card["who"]]
            if person.alive:
                village.tell(VOWS[card["key"]][3].format(a=person.first).replace(person.first, person.name, 1), "incident", 5, [person])
    if today.day == 31 and now >= ENDS:
        _end(village)


def _marks(now):
    """Whether you were right about the first, and right about the last."""
    first, last = _truth(now)
    return [now["guess"][0] == first, now["guess"][1] == last] if now["guess"] else [False, False]


def _truth(now):
    return min((card for card in now["cards"] if card["at"] is not None), key=lambda card: card["at"])["who"], next(card["who"] for card in now["cards"] if card["at"] is None)


def _end(village):
    now = village.resolve["now"]
    now["over"] = True
    person, card = next((village.people[card["who"]], card) for card in now["cards"] if card["at"] is None)
    if person.alive:
        village.tell(KEPT.format(a=person.first, vow=VOWS[card["key"]][0]).replace(person.first, person.name, 1), "village", 5, [person])
    vow = now["vow"]
    village.resolve["past"] = ([dict(year=now["year"], guessed=bool(now["guess"]), right=sum(_marks(now)), vow=MINE[vow["key"]][0] if vow else "", kept=bool(vow and not vow["broke"]))] + village.resolve["past"])[:MOST_PAST]


def _now(village):
    book = village.resolve
    return book["now"] if book and book["now"] and book["now"]["year"] == village.today().year else None


def is_open(village):
    """Until the first of them cracks, after which anybody could tell you."""
    now = _now(village)
    return bool(now) and not now["over"] and not any(card["broke"] for card in now["cards"])


def guess(village, first, last):
    if not is_open(village):
        raise ValueError("it is too late to say so now")
    who = [card["who"] for card in _now(village)["cards"]]
    if type(first) is not str or type(last) is not str or first not in who or last not in who:
        raise ValueError("they haven’t promised anything")
    if first == last:
        raise ValueError("nobody can be the first and the last. It has been tried")
    _now(village)["guess"] = [first, last]
    return f"You have said that it will be {village.people[first].first} first, and that {village.people[last].first} will last. It has been written down, in pencil."


def promise(village, key):
    if not is_open(village):
        raise ValueError("you are supposed to do it at New Year")
    if type(key) is not str or key not in MINE:
        raise ValueError("nobody would believe that")
    if _now(village)["vow"]:
        raise ValueError("you have made one, and it is up on the door")
    _now(village)["vow"] = dict(key=key, broke=None)
    return "It is up on the door, with your name on it. Somebody has already read it out."


def waiting_for(village):
    """The pages that you have promised to keep away from, while it matters."""
    now = _now(village)
    return MINE[now["vow"]["key"]][1] if now and not now["over"] and now["vow"] and now["vow"]["broke"] is None else []


def broke(village, page):
    """You went and did it."""
    if type(page) is not str or page not in waiting_for(village):
        raise ValueError("nobody has said that you couldn’t")
    now = _now(village)
    now["vow"]["broke"] = village.minute
    you = resident.you(village) if village.you else None
    days = village.today().day
    text = f"{you.name if you else 'The visitor'} had made a resolution, which was “{MINE[now['vow']['key']][0]}” It lasted until {'the same afternoon' if days == 1 and village.minute % DAY >= 720 else 'the same morning' if days == 1 else f'the {_nth(days)} of January'}."
    village.tell(text, "village", 5, [you] if you else [])
    return f"That was your resolution. {MINE[now['vow']['key']][2]}"


def _nth(n):
    return f"{n}{'th' if 11 <= n <= 13 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def tally(village):
    """How many things you have got right, and whether you have ever kept one of your own."""
    past = village.resolve["past"] if village.resolve else []
    return sum(p["right"] + p["kept"] for p in past), any(p["kept"] for p in past)


def page(village):
    now, book = _now(village), village.resolve
    out = dict(up=bool(now), open=is_open(village), over=bool(now and now["over"]), cards=[], guess=None, right=None, vow=None, choices=[[key, text] for key, (text, _, _) in MINE.items()],
               past=missed.told(village, "resolutions", book["past"], lambda p: not p["guessed"] and not p["vow"], "text") if book else [])
    if not now:
        return out
    for card in now["cards"]:
        p = village.people[card["who"]]
        out["cards"].append(dict(id=p.id, name=p.name, first=p.first, coat=p.coat, hat=p.hat, height=p.height, age=p.age(village.today()), text=VOWS[card["key"]][0], broke=f"{village.date_of(card['at']).day} January" if card["broke"] else ""))
    out["guess"] = now["guess"]
    if not out["open"] and now["guess"]:
        out["right"] = [_marks(now)[0], _marks(now)[1] if now["over"] else None]
    if now["vow"]:
        out["vow"] = dict(text=MINE[now["vow"]["key"]][0], broke=f"{village.date_of(now['vow']['broke']).day} January" if now["vow"]["broke"] is not None else "")
    return out
