"""The tug of war: the pub against the church, on the green, with a puddle in the middle.

You choose five people, and then you do the shouting. There are three things to shout. Pulling's no good if they've dug in, but
if they're getting their breath back, they'll come over like a wardrobe. The other captain can't help showing what's coming next,
although one or two of them have learned to pull a face.
"""
import random

from . import resident

DAY = 1440
A_DAY, STAR, TEAM, POOL, THEIRS = 2, 5, 5, 8, 7
WIN, ENDS, BREATH, LONG = 4, 2, 6, 30            # how far the handkerchief has to go, how many ends win it, how much breath there is, and when the vicar stops it
CALLS = ("heave", "dig", "breathe")
# What the captain's doing just before each of them. The faces are in web/tugofwar.js.
TELLS = {
    "heave": ["{c} breathes in, and keeps on breathing in.", "{c} has spat on both hands.", "{c} is counting under the breath, and has got to two.", "{c} has gone the colour of a plum."],
    "dig": ["{c} is looking for something to put both heels against.", "{c}’s teeth are together, and so are {c}’s eyebrows.", "{c} leans right back, like somebody in a deckchair.", "{c} has gone very still, and rather heavy."],
    "breathe": ["{c} is looking at a cloud.", "{c}’s shoulders have come down from round the ears.", "{c} is puffing like a kettle.", "{c} lets go with one hand, to wave to somebody."],
}
BOLD, STRAIGHT = {"daring", "proud", "chatty", "grumpy"}, {"honest", "kind", "shy", "dreamy"}
# What happened. The first of each pair is what you shouted, and the second's what they did.
SAID = {
    ("heave", "heave", 1): ["Everybody pulls at once, and yours pull harder.", "It’s even, and then it isn’t. {a} grunts, and it comes your way."],
    ("heave", "heave", 0): ["Everybody pulls at once, and the rope hums. Nobody goes anywhere.", "Ten people go purple. The handkerchief doesn’t move."],
    ("heave", "heave", -1): ["Everybody pulls at once, and theirs pull harder.", "{a} pulls as hard as {a} can, and goes forwards."],
    ("heave", "dig", -1): ["They’d dug in. It was like pulling a church, and {a}’s feet went.", "They’d dug in. {a} has pulled a boot off, but it was {a}’s own, and there’s a slither."],
    ("heave", "breathe", 2): ["They were getting their breath back! {b} comes over like a wardrobe.", "They weren’t ready! {b} travels some way without using either foot."],
    ("dig", "heave", 1): ["They pull and pull, and yours just stand there. Then {b}’s feet go.", "Yours dig in. {b} pulls until {b}’s cross-eyed, and then slips."],
    ("dig", "dig", 0): ["Everybody digs in. It’s very quiet. A duck walks underneath.", "Everybody leans back and waits. {a} says that it looks like rain."],
    ("dig", "breathe", 0): ["Yours dig in, and they take the chance to have a breather.", "You’re dug in, and they’re blowing their noses. You could have had them."],
    ("breathe", "heave", -2): ["You weren’t ready! {a} goes past you, still sitting down.", "They pulled! {a} was in the middle of a sentence."],
    ("breathe", "dig", 0): ["Yours get their breath back, while they’re all digging in for nothing.", "They’d dug in, and nobody pulled. {a} has had time for a toffee."],
    ("breathe", "breathe", 0): ["Everybody has a rest. Somebody hands round the squash.", "Both ends stop for a breather, and {a} asks after {b}’s mother."],
}
WON = ["The vicar says that the Lord moves in mysterious ways, but that he hadn’t expected backwards.", "{b} says that it was the grass.", "{b} shakes hands with everybody, and wipes the mud off on the last one."]
LOST = ["{b} is very nice about it, which is worse.", "{a} says that it was a good puddle, as puddles go.", "{b}’s lot sing all the way back. It’s only forty yards."]


def _book(village):
    return dict(dict(now=None, number=0, day=None, today=0, won=0, played=0), **(village.tug or {}))


def _now(village, book):
    now = book["now"]
    return now if now and now["day"] == village.minute // DAY and all(village.people.get(i) and village.people[i].alive and not village.people[i].left for i in now["pool"] + now["them"]) else None


def _more(village, book):
    return A_DAY - (book["today"] if book["day"] == village.minute // DAY else 0)


def _able(village):
    today = village.today()
    return [p for p in sorted(village.living(), key=lambda p: int(p.id[1:])) if not (p.left or p.you or p.guest or p.visiting) and 16 <= p.age(today) <= 80]


def weight(village, p):
    """How much use somebody is on the end of a rope, from one to five."""
    age = p.age(village.today())
    return max(1, min(5, {"tall": 3, "middling": 2}.get(p.height, 1) + (age < 55) - (age > 68) + (p.job in ("farmer", "farmhand", "baker", "landlord", "gardener", "constable")) + ("daring" in p.traits)))


def _pairs(folk):
    """Who won't stand next to whom, and who pulls better for having company."""
    found = []
    for n, a in enumerate(folk):
        for b in folk[n + 1:]:
            felt = a.relations.get(b.id, 0) + b.relations.get(a.id, 0)
            if felt <= -60 or felt >= 90:
                found.append((a.id, b.id, -2 if felt < 0 else 1))
    return found


def pull(weights, pairs, team):
    return sum(weights[i] for i in team) + sum(n for a, b, n in pairs if a in team and b in team)


def start(village):
    """Two teams, or at least one, and eight people for you to choose the other from."""
    book, day = _book(village), village.minute // DAY
    now, able = _now(village, book), _able(village)
    if now and not now["over"]:
        raise ValueError("you’ve already got hold of a rope")
    if _more(village, book) <= 0 or len(able) < POOL + THEIRS:
        raise ValueError("they’ve put the rope away")
    dice = random.Random(f"tug {village.seed} {book['number']}")
    some = dice.sample(able, POOL + THEIRS)
    them, pool = some[:1] + sorted(some[1:THEIRS], key=lambda p: (-weight(village, p), int(p.id[1:])))[:TEAM - 1], some[THEIRS:]        # the other captain has chosen already, and it wasn't at random
    weights = {p.id: weight(village, p) for p in some}
    pairs = [list(pair) for pair in _pairs(pool)]
    village.tug = dict(book, day=day, today=book["today"] + 1 if book["day"] == day else 1, number=book["number"] + 1,
                       now=dict(day=day, number=book["number"], cap=them[0].id, them=[p.id for p in them], theirs=sum(weights[p.id] for p in them), pool=[p.id for p in pool], weights=weights, pairs=pairs, team=[], church=dice.random() < .5,
                                ends=[], at=0, beat=0, breath=BREATH, puff=BREATH, calls=[], last=None, over=False))


def choose(village, number, team):
    book = _book(village)
    now = _now(village, book)
    if not now or now["over"] or now["team"] or type(number) is not int or number != now["number"]:
        raise ValueError("there isn’t a team to choose")
    if type(team) is not list or len(team) != TEAM or not all(type(i) is str and i in now["pool"] for i in team) or len(set(team)) != TEAM:
        raise ValueError("it’s got to be five of them")
    village.tug = dict(book, now=dict(now, team=team, ours=pull(now["weights"], now["pairs"], team)))


def coming(village, now):
    """What the other side will do next, and what it looks like."""
    cap = village.people[now["cap"]]
    dice = random.Random(f"heave {village.seed} {now['number']} {len(now['ends'])} {now['beat']}")
    if now["puff"] < 2:
        does = "breathe" if now["puff"] < 1 or dice.random() < .6 else "dig"
    elif now["breath"] < 2 and dice.random() < .6:                               # yours are the colour of beetroot, and it's been noticed
        does = "heave"
    elif len(now["calls"]) > 1 and now["calls"][-1] == now["calls"][-2] and dice.random() < .5:       # you've shouted the same thing twice running
        does = {"heave": "dig", "dig": "breathe", "breathe": "heave"}[now["calls"][-1]]
    elif now["puff"] == BREATH:
        does = "heave" if dice.random() < (.7 if set(cap.traits) & BOLD else .5) else "dig"
    else:
        does = dice.choices(CALLS, (5, 2, 2) if set(cap.traits) & BOLD else (3, 3, 3))[0]
    shows = does if dice.random() < (.8 if set(cap.traits) & STRAIGHT else .6) else dice.choice([c for c in CALLS if c != does])
    return does, shows, dice.choice(TELLS[shows]).format(c=cap.first)


def shout(village, number, beat, call):
    """You shout, and they do it."""
    book = _book(village)
    now = _now(village, book)
    if not now or now["over"] or not now["team"] or type(number) is not int or number != now["number"] or type(beat) is not int or beat != now["beat"]:
        raise ValueError("nobody heard that")
    if type(call) is not str or call not in CALLS:
        raise ValueError("nobody knows what that means")
    if call == "heave" and now["breath"] < 2:
        raise ValueError("nobody’s got the breath")
    if call == "dig" and now["breath"] < 1:
        raise ValueError("they’ll have to breathe first")
    does = coming(village, now)[0]
    dice = random.Random(f"said {village.seed} {number} {len(now['ends'])} {beat}")
    mine, cap = [village.people[i] for i in now["team"]], village.people[now["cap"]]
    if (call, does) == ("heave", "heave"):
        moved = (now["ours"] > now["theirs"]) - (now["ours"] < now["theirs"])
    else:
        moved = {("heave", "breathe"): 2, ("breathe", "heave"): -2, ("heave", "dig"): -1, ("dig", "heave"): 1}.get((call, does), 0)
        if abs(moved) == 2 and (now["theirs"] > now["ours"] if moved > 0 else now["ours"] > now["theirs"]):
            moved //= 2                                                          # it takes some shifting, a team like that
    cost = {"heave": -2, "dig": -1, "breathe": 3}
    at = max(-WIN, min(WIN, now["at"] + moved))
    now = dict(now, at=at, beat=beat + 1, calls=[*now["calls"], call][-2:], breath=max(0, min(BREATH, now["breath"] + cost[call])), puff=max(0, min(BREATH, now["puff"] + cost[does])),
               last=dict(call=call, does=does, was=now["at"], at=at, said=dice.choice(SAID[call, does, moved * 2 if (call, does) in (("heave", "breathe"), ("breathe", "heave")) and abs(moved) == 1 else moved]).format(a=dice.choice(mine).first, b=village.people[dice.choice(now["them"])].first)))
    if abs(at) == WIN or now["beat"] >= LONG:
        won = (at > 0) - (at < 0)
        now.update(ends=now["ends"] + [won], at=0, beat=0, breath=BREATH, puff=BREATH, calls=[])
        now["last"]["end"] = won
        good, bad = now["ends"].count(1), now["ends"].count(-1)
        if max(good, bad) >= ENDS or len(now["ends"]) >= 5:
            now.update(over=True, won=good > bad, home=dice.choice(WON if good > bad else LOST).format(a=dice.choice(mine).first, b=cap.first))
            book["played"] += 1
            book["won"] += good > bad
            for p in mine:
                p.mood = max(0, min(100, p.mood + (6 if good > bad else 1)))
                resident.noticed(village, p, 5 if good > bad else 2, "{me} picked me for the tug of war")
            if good > bad and book["won"] == STAR:
                me = resident.you(village) if village.you else None
                village.tell(f"{me.name if me else 'Somebody'} has won five tugs of war without touching the rope. There’s talk of a cup, or at least a mug.", "village", 3, [me] if me else [])
    book["now"] = now
    village.tug = book


def tally(village):
    won = _book(village)["won"]
    return won, won >= STAR


def page(village):
    book, shown = _book(village), None
    now = _now(village, book)
    if now:
        def one(i):
            p = village.people[i]
            return dict(id=i, first=p.first, name=p.name, weight=now["weights"][i])
        cap = village.people[now["cap"]]
        shown = dict(number=now["number"], church=now["church"], cap=one(now["cap"]), straight=bool(set(cap.traits) & STRAIGHT), bold=bool(set(cap.traits) & BOLD), them=[one(i) for i in now["them"]], theirs=now["theirs"], pool=[one(i) for i in now["pool"]], pairs=now["pairs"],
                     team=now["team"], ours=now.get("ours", 0), ends=now["ends"], at=now["at"], beat=now["beat"], breath=now["breath"], puff=now["puff"], last=now["last"], over=now["over"], won=bool(now.get("won")), home=now.get("home", ""))
        if now["team"] and not now["over"]:
            shown["shows"], shown["tell"] = coming(village, now)[1:]
    won, star = tally(village)
    return dict(now=shown, more=_more(village, book) if len(_able(village)) >= POOL + THEIRS else 0, won=won, played=book["played"], star=star, need=STAR, win=WIN, breath=BREATH, team=TEAM)
