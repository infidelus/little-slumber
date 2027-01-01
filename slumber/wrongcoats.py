"""
The wrong coats.

The lights went out at the hall just as everybody was leaving, and they've all gone home in
somebody else's coat. Any two people can swap what they've got on, as long as they're on good
enough terms to go and knock on the door. That's up to the village: the people who won't are
the ones who really do get on worst, for the reasons that they really have.

Working out the fewest swaps means looking at every way that the coats could be. There are
only 720 of them with six people, so that's what it does.
"""
import random
from collections import deque
from itertools import combinations

from . import resident, words

DAY = 1440
A_DAY = 3
STAR = 5
EVENINGS = [(4, 2), (5, 4), (6, 8)]                                            # how many coats, and how many pairs of people won't go round
MOST = 60

WHY = [(-30, ["{a} and {b} aren’t speaking.", "{a} would sooner wear a curtain than knock at {b}’s."]),
       (-10, ["{a} and {b} are best kept apart.", "{a} crosses the road when {b} is coming.", "{a} says that {b} knows why.", "{b} still has {a}’s ladder."]),
       (1000, ["{a} and {b} only ever nod at each other.", "{a} can never think of anything to say to {b}.", "{a} has been meaning to call on {b} since about 1998.", "{a} thinks that {b} is out. {b} isn’t out.",
               "{b} once waved at {a}, and {a} looked round to see who it was for.", "{a} isn’t sure which house is {b}’s, and it’s too late to ask.", "{b} talks about drains, and {a} has only got the one evening."])]
BECAUSE = "{a} hasn’t forgotten {what}."
POCKETS = dict(chatty="a list of things to tell people", nosy="a small pair of binoculars", kind="a bag of mints, for other people", grumpy="a letter of complaint, without a stamp", shy="a map of all the ways round the back", proud="a photograph of themselves",
               dreamy="one glove, and a leaf", tidy="a smaller coat, folded up", daring="a plaster, and another plaster", honest="tuppence, with a note to say where it was found", early="a whistle and half a breakfast", nightowl="a torch, still on")
DONE = ["Everybody’s in their own coat, and has been through the pockets to make sure.", "That’s everybody. They’ve all said how nice it was to have their own sleeves back.", "All done. The hall is going to get a light for the coat pegs, as soon as somebody can find the coat pegs."]


def _book(village):
    return dict(dict(now=None, number=0, day=None, today=0, good=0, fewest=0), **(village.wrongcoats or {}))


def _now(village, book):
    now = book["now"]
    return now if now and now["day"] == village.minute // DAY and all(i in village.people for i in now["who"]) else None


def _more(village, book):
    return A_DAY - (book["today"] if book["day"] == village.minute // DAY else 0)


def how_far(n, pairs):
    """Every way that n coats could be worn, and the fewest swaps that would put it right."""
    home = tuple(range(n))
    far, queue = {home: 0}, deque([home])
    while queue:
        way = queue.popleft()
        for a, b in pairs:
            after = list(way)
            after[a], after[b] = after[b], after[a]
            after = tuple(after)
            if after not in far:
                far[after] = far[way] + 1
                queue.append(after)
    return far


def _joined(n, pairs):
    """Could a coat get from anybody to anybody else?"""
    found, before = {0}, 0
    while len(found) > before:
        before = len(found)
        found |= {q for pair in pairs if found & set(pair) for q in pair}
    return len(found) == n


def terms(a, b):
    """How two people get on, going by whichever of them thinks less of the other."""
    return min(a.relations.get(b.id, 0), b.relations.get(a.id, 0))


def _wont(people, many):
    """The pairs that get on worst, as long as there's still a way round."""
    pairs, wont = list(combinations(range(len(people)), 2)), []
    for pair in sorted(pairs, key=lambda p: (terms(people[p[0]], people[p[1]]), p)):
        rest = [p for p in pairs if p not in wont and p != pair]
        if len(wont) < many and _joined(len(people), rest):
            wont.append(pair)
    return wont, [p for p in pairs if p not in wont]


def _why(dice, a, b, said):
    if b.relations.get(a.id, 0) < a.relations.get(b.id, 0):
        a, b = b, a
    for one, other in ((a, b), (b, a)):
        bad = [m for m in one.memories if m[1] == other.id and m[2] < 0]
        if bad:
            return BECAUSE.format(a=one.first, what=bad[-1][3])
    ways = next(w for most, w in WHY if terms(a, b) <= most)
    way = dice.choice([w for w in ways if w not in said] or ways)              # not the same thing twice, if there's anything else to say
    said.append(way)
    return way.format(a=a.first, b=b.first)


def start(village):
    book, day = _book(village), village.minute // DAY
    now = _now(village, book)
    if now and not now["over"]:
        raise ValueError("they’re still in the wrong coats from last time")
    if _more(village, book) <= 0:
        raise ValueError("everybody has gone to bed, and is being careful with the lights")
    dice = random.Random(f"wrong coats {village.seed} {book['number']}")
    folk = [p for p in sorted(village.living(), key=lambda p: int(p.id[1:])) if village.is_adult(p) and not (p.left or p.you or p.guest or p.visiting)]
    dice.shuffle(folk)
    last = book["now"]["who"] if book["now"] else []
    folk.sort(key=lambda p: p.id in last)                                      # somebody different, if there is anybody
    n, many = EVENINGS[(book["today"] if book["day"] == day else 0) % len(EVENINGS)]
    who, homes, looks = [], set(), set()
    for p in folk:                                                             # one from each house, and no two coats the same
        if len(who) < n and p.home not in homes and (p.coat, p.height) not in looks and p.first not in [q.first for q in who]:
            who.append(p)
            homes.add(p.home)
            looks.add((p.coat, p.height))
    if len(who) < 4:
        raise ValueError("there weren’t enough people at the hall for there to be a muddle")
    wont, will = _wont(who, min(many, len(who) * (len(who) - 1) // 2 - len(who) + 1))
    far, said = how_far(len(who), will), []
    ways = sorted((way for way in far if all(w != i for i, w in enumerate(way))), key=lambda way: (far[way], way))
    wearing = list(dice.choice(ways[len(ways) * 2 // 3:]))
    village.wrongcoats = dict(book, day=day, today=book["today"] + 1 if book["day"] == day else 1, number=book["number"] + 1,
                              now=dict(day=day, number=book["number"], who=[p.id for p in who], first=wearing, wearing=wearing, will=[list(p) for p in will],
                                       wont=[[a, b, _why(dice, who[a], who[b], said)] for a, b in wont], best=far[tuple(wearing)], swaps=[], over=False))


def _playing(village, number):
    book = _book(village)
    now = _now(village, book)
    if not now or now["over"] or type(number) is not int or number != now["number"]:
        raise ValueError("those coats have all been sorted out")
    return book, dict(now)


def swap(village, number, a, b):
    book, now = _playing(village, number)
    if any(type(x) is not int or not 0 <= x < len(now["who"]) for x in (a, b)) or a == b:
        raise ValueError("it takes two people to swap coats")
    a, b = sorted((a, b))
    if [a, b] not in now["will"]:
        raise ValueError(next(why for x, y, why in now["wont"] if (x, y) == (a, b)).rstrip("."))
    if len(now["swaps"]) >= MOST:
        raise ValueError("they’re all worn out, and so are the coats. Put them back how they were")
    wearing = list(now["wearing"])
    wearing[a], wearing[b] = wearing[b], wearing[a]
    now.update(wearing=wearing, swaps=[*now["swaps"], [a, b]])
    if wearing == sorted(wearing):
        now["over"] = True
        book["good"] += 1
        people = [village.people[i] for i in now["who"]]
        for x, y in sorted({tuple(s) for s in now["swaps"]}):                  # a minute on the doorstep does everybody good
            village.adjust(people[x], people[y], 1)
            village.adjust(people[y], people[x], 1)
        if len(now["swaps"]) == now["best"]:
            book["fewest"] += 1
            if book["fewest"] == STAR:
                me = resident.you(village) if village.you else None
                village.tell(f"{me.name if me else 'Somebody'} has sorted out the coats five times without one swap too many, and has been asked to do the lost umbrellas.", "village", 3, [me] if me else [])
    village.wrongcoats = dict(book, now=now)


def back(village, number):
    """Put them all back how they were."""
    book, now = _playing(village, number)
    now.update(wearing=list(now["first"]), swaps=[])
    village.wrongcoats = dict(book, now=now)


def tally(village):
    book = _book(village)
    return book["good"], book["fewest"] >= STAR


def page(village):
    book, shown = _book(village), None
    now = _now(village, book)
    if now:
        people = [village.people[i] for i in now["who"]]
        dice = random.Random(f"pockets {village.seed} {now['number']}")
        pockets = []
        for p, w in zip(people, now["first"]):
            owner = people[w]
            found = [POCKETS[t] for t in owner.traits if t in POCKETS] + ([words.HOBBIES[owner.hobby][2]] if owner.hobby in words.HOBBIES else [])
            pockets.append(dict(by=dict(id=p.id, name=p.name), whose=dict(id=owner.id, name=owner.name), what=dice.choice(found) if found else "nothing at all"))
        shown = dict(number=now["number"], who=[dict(id=p.id, name=p.name, first=p.first, coat=p.coat, height=p.height) for p in people], wearing=now["wearing"], will=now["will"],
                     wont=now["wont"], best=now["best"], swaps=len(now["swaps"]), over=now["over"], pockets=pockets if now["over"] else [], said=dice.choice(DONE) if now["over"] else "")
    good, star = tally(village)
    return dict(now=shown, more=_more(village, book), good=good, fewest=book["fewest"], star=star, need=STAR)
