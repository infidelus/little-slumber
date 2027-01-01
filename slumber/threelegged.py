"""
The three-legged relay, against Upper Muttering.

Eight people, four scarves, and you do the tying. How long each pair takes is worked out from
what the two of them are really like: how long their legs are, how old they are, whether they
can stand each other, and which foot they set off with. The legs that are tied together have
to go together, so one of them has to be somebody who sets off with the left foot, and the
other one somebody who sets off with the right.

You can see the legs, and people will tell you about the rest. But nobody knows which foot it
is until they've tried it, and there's only time for three practices. Four of the eight set
off with each foot, so that's just about enough.
"""
import random

from . import resident

STAR = 5
PRACTICES = 3
AGES = (8, 82)
LEGS = ("short", "middling", "tall")
START = 10.0                                # how long it takes two people with nothing the matter, in seconds
LEG, FOOT, ROW, PACE, FRIENDS = 1.6, 4.0, 3.0, 2.0, -1.2     # and what gets added on
FOND, CROSS = 25, -8
YOUNG, OLD = 35, 60
NTH = (14, 8, 4)                            # Upper Muttering are as quick as your fourteenth best way of doing it, and then they get better
# What went wrong, and what didn't.
REMARKS = dict(
    foot=["They both set off with the {foot} foot, and went round in a circle.", "They both set off with the {foot} foot, and sat down.", "They both set off with the {foot} foot. The scarf didn’t."],
    legs=["{tall} took one step, and {small} had to take two.", "{small} spent most of it in the air.", "{tall}’s legs got there first."],
    row=["{a} and {b} each told the other what to do.", "{a} isn’t speaking to {b}, so nobody was counting.", "{a} and {b} stopped half way, to have it out."],
    pace=["{young} ran, and {old} didn’t.", "{old} saw no reason to hurry, and {young} saw several.", "{young} was going at one speed, and {old} at another."],
    friends=["They counted out loud, and giggled.", "{a} and {b} might have been doing it all their lives.", "You’d have thought that it was one person, with an extra leg."],
    fine=["Left, right, left, right, all the way.", "Nothing went wrong, and they both looked surprised.", "They weren’t graceful, but they got there."],
)
WON = ["The cup has come home. It’s very small, and there’s only one handle on it.", "Upper Muttering say that they’d have won if it had been a proper race, with legs.", "There’s a cup, and everybody has drunk tea out of it."]
LOST = ["Upper Muttering have got the cup. They held it up for a good deal longer than they needed to.", "Upper Muttering were sitting down, with sandwiches, by the time that you’d finished.", "Upper Muttering said “Well tried”, which was the worst of it."]


def _book(village):
    return dict(dict(now=None, number=0, good=0, lost=0), **(village.threelegged or {}))


def foot(village, person):
    """Which one they set off with. It's the same for the whole of their life."""
    return random.Random(f"which foot {village.seed} {person}").choice(("left", "right"))


def matter(a, b, between, one, other):
    """What there is about two people that makes a difference, and how long they'll take. The feet are given on their own, because nobody knows about those."""
    found = []
    apart = abs(LEGS.index(a["height"]) - LEGS.index(b["height"]))
    if one == other:
        found.append("foot")
    if between <= CROSS:
        found.append("row")
    if apart:
        found.append("legs")
    if min(a["age"], b["age"]) < YOUNG and max(a["age"], b["age"]) >= OLD:
        found.append("pace")
    time = START + LEG * apart + FOOT * ("foot" in found) + ROW * ("row" in found) + PACE * ("pace" in found)
    if between >= FOND:
        found.append("friends")
        time += FRIENDS
    return round(time, 1), found


def ways(folk):
    """Every way of putting people into pairs."""
    if not folk:
        yield []
        return
    first, rest = folk[0], folk[1:]
    for n, other in enumerate(rest):
        for more in ways(rest[:n] + rest[n + 1:]):
            yield [(first, other)] + more


def _between(village, a, b):
    """How two people feel about it, both ways round."""
    return (a.relations.get(b.id, 0) + b.relations.get(a.id, 0)) / 2


def start(village):
    book, today = _book(village), village.today()
    people = sorted((p for p in village.living() if AGES[0] <= p.age(today) <= AGES[1] and not (p.you or p.guest or p.visiting)), key=lambda p: p.id)
    sides = {way: [p for p in people if foot(village, p.id) == way] for way in ("left", "right")}
    if min(len(side) for side in sides.values()) < 4:
        raise ValueError("there aren’t enough people who can stand on one leg")
    dice = random.Random(f"three legs {village.seed} {book['number']}")
    nth, best = NTH[min(len(NTH) - 1, book["good"] // 2)], None
    for _ in range(12):
        folk = dice.sample(sides["left"], 4) + dice.sample(sides["right"], 4)
        dice.shuffle(folk)
        who = [dict(id=p.id, first=p.first, name=p.name, age=p.age(today), height=p.height) for p in folk]
        between = {(a, b): round(_between(village, folk[a], folk[b])) for a in range(8) for b in range(a + 1, 8)}
        takes = {(a, b): matter(who[a], who[b], much, foot(village, who[a]["id"]), foot(village, who[b]["id"]))[0] for (a, b), much in between.items()}
        totals = sorted(round(sum(takes[pair] for pair in way), 1) for way in ways(list(range(8))))
        # The more that it matters who goes with whom, the better.
        score = totals[52] - totals[0] + 2 * any(much <= CROSS for much in between.values()) + 2 * any(much >= FOND for much in between.values())
        if best is None or score > best[0]:
            best = (score, who, between, totals[nth - 1])
    _, who, between, theirs = best
    village.threelegged = dict(book, number=book["number"] + 1, now=dict(number=book["number"], who=who, between=[[a, b, much] for (a, b), much in sorted(between.items())], theirs=round(theirs + .2, 1),
                                                                       known=[], tried=[], practices=PRACTICES, pairs=[], result=None, goes=0))


def _now(village, number, over=False):
    book = _book(village)
    now = book["now"]
    if not now or type(number) is not int or number != now["number"] or bool(now["result"]) != over:
        raise ValueError("everybody has gone home")
    return book, dict(now)


def _pair(pair):
    if type(pair) is not list or len(pair) != 2 or any(type(n) is not int or not 0 <= n < 8 for n in pair) or pair[0] == pair[1]:
        raise ValueError("it takes two people to have three legs")
    return tuple(sorted(pair))


def _run(village, now, pair):
    a, b = (now["who"][n] for n in pair)
    between = next(much for x, y, much in now["between"] if (x, y) == pair)
    one, other = foot(village, a["id"]), foot(village, b["id"])
    time, found = matter(a, b, between, one, other)
    small, tall = sorted((a, b), key=lambda p: LEGS.index(p["height"]))
    young, old = sorted((a, b), key=lambda p: p["age"])
    dice = random.Random(f"what went wrong {village.seed} {now['number']} {pair}")
    said = [dice.choice(REMARKS[what]).format(a=a["first"], b=b["first"], foot=one, small=small["first"], tall=tall["first"], young=young["first"], old=old["first"]) for what in found or ["fine"]]
    return dict(pair=list(pair), time=time, found=found, said=" ".join(said))


def practise(village, number, pair):
    """Tie two of them together, and see what happens."""
    book, now = _now(village, number)
    pair = _pair(pair)
    if not now["practices"]:
        raise ValueError("there isn’t time for any more practice")
    if any(tuple(t["pair"]) == pair for t in now["tried"]):
        raise ValueError("those two have had a go already")
    now.update(practices=now["practices"] - 1, tried=[*now["tried"], _run(village, now, pair)], known=sorted({*now["known"], *pair}))
    village.threelegged = dict(book, now=now)


def race(village, number, pairs):
    """All four pairs, one after another."""
    book, now = _now(village, number)
    if type(pairs) is not list or len(pairs) != 4:
        raise ValueError("there have to be four pairs")
    pairs = [_pair(pair) for pair in pairs]
    if len({n for pair in pairs for n in pair}) != 8:
        raise ValueError("somebody has been tied to two people at once")
    runs = [_run(village, now, pair) for pair in pairs]
    ours = round(sum(run["time"] for run in runs), 1)
    won = ours <= now["theirs"]
    said = random.Random(f"the cup {village.seed} {number} {now['goes']}").choice(WON if won else LOST)
    now.update(known=list(range(8)), goes=now["goes"] + 1, pairs=[list(pair) for pair in pairs], result=dict(runs=runs, ours=ours, won=won, said=said))
    book["good" if won else "lost"] += 1
    if won:
        folk = [[village.people.get(now["who"][n]["id"]) for n in pair] for pair in pairs]
        for a, b in folk:                                                       # you can't be tied to somebody, and win, and think no better of them
            if a and b and a.alive and b.alive:
                village.adjust(a, b, 3)
        quick = min(runs, key=lambda run: run["time"])["pair"]
        a, b = (now["who"][n] for n in quick)
        village.tell(f"The three-legged relay has been won, and Upper Muttering have gone home without the cup. {a['name']} and {b['name']} were the quickest, and have only just been untied.", "village", 3, [p for p in (village.people.get(a["id"]), village.people.get(b["id"])) if p and p.alive])
        if village.you:
            for p in {p.id: p for pair in folk for p in pair if p and p.alive}.values():
                resident.noticed(village, p, 3, "{me} did the tying for the three-legged relay, and Upper Muttering lost")
    village.threelegged = dict(book, now=now)


def again(village, number):
    """The same eight people, and now you know what's the matter with all of them."""
    book, now = _now(village, number, over=True)
    if now["result"]["won"]:
        raise ValueError("you’ve won that one")
    now.update(result=None)
    village.threelegged = dict(book, now=now)


def tally(village):
    book = _book(village)
    return book["good"], book["good"] >= STAR


def page(village):
    book, shown = _book(village), None
    now = book["now"]
    if now:
        shown = {k: now[k] for k in ("number", "theirs", "tried", "practices", "pairs", "result", "goes")}
        shown.update(who=[dict(p, foot=foot(village, p["id"]) if n in now["known"] else "") for n, p in enumerate(now["who"])],
                     feelings=[[a, b, "friends" if much >= FOND else "cross"] for a, b, much in now["between"] if much >= FOND or much <= CROSS])
    good, star = tally(village)
    return dict(now=shown, good=good, lost=book["lost"], star=star, need=STAR, young=YOUNG, old=OLD)
