"""
Pass the parcel. You work the music, and everybody has got to have a go.

They sit in a ring. Each of them hangs on to the parcel for so many beats before they pass it
on, and how many depends on who they are. You've got as many records as there are people, and
each of them plays for so many beats and then stops. Whoever's holding the parcel takes off a
layer. Nobody may have two goes, and the last layer, with the present in it, has to come off
on the knee of whoever's birthday it is.

One way of doing it is made up first, and the records are the ones that it needs.
"""
import random

from . import chairs, resident

STAR = 5
HAD = 12
# How many people there are, and how many of the records play backwards.
PARTIES = [(5, 0), (6, 0), (6, 1), (7, 2)]
SHORT, LONG = 2, 16
TRIES = 60                                  # how many parties to think of, before settling for the trickiest
# How many beats they hold it for, and what there is to say about it.
HOLDS = dict(
    chatty=(3, "is telling it about the journey"), nosy=(3, "gives it a good feel first"), kind=(1, "wants the next one to have it"), grumpy=(2, "knows what it is already"),
    shy=(1, "doesn’t like to be looked at"), proud=(3, "holds it up for the photograph"), dreamy=(3, "forgets to pass it on"), tidy=(3, "straightens the string"),
    daring=(1, "throws it"), honest=(2, "passes it on exactly as you should"), early=(2, "has been ready since breakfast"), nightowl=(2, "puts a head down on it"),
)
PRESENTS = ["a yo-yo", "a very small torch", "a pencil case, with one pencil in it", "a plastic dinosaur that somebody else had last year", "a jigsaw of a cow", "a magnet", "a tin whistle. Everybody’s parents are looking at you", "a kazoo. Nobody’s speaking to you",
            "a book of stamps, which was going to be something better", "a rubber spider", "a bouncing ball, which has gone", "some bubbles"]


def who_has_it(holds, at, beats, way=1):
    """Whoever's holding it when the music stops, if it began with this one."""
    here, left = at, beats
    while left > holds[here]:
        left -= holds[here]
        here = (here + way) % len(holds)
    return here


def orders(holds, first, records, most=99):
    """Every order that works, as lists of which record comes next. Somebody whose birthday it is, is always number nought."""
    n, found = len(holds), []

    def more(at, used, been):
        if len(found) >= most:
            return
        if len(used) == n:
            found.append(list(used))
            return
        for r, (beats, back) in enumerate(records):
            # Two records that are just the same aren't two different ways of doing it.
            if r in used or any(records[q] == records[r] and q not in used for q in range(r)):
                continue
            there = who_has_it(holds, at, beats, -1 if back else 1)
            if there not in been and (there != 0 or len(used) == n - 1):
                more(there, used + [r], been | {there})
    more(first, [], frozenset())
    return found


def _party(dice, holds, backwards):
    n, best, tries = len(holds), None, 0
    while not best or tries < TRIES:
        line = dice.sample(range(1, n), n - 1) + [0]
        first = at = dice.randrange(n)
        back = set(dice.sample(range(n), backwards))
        records = []
        for turn, there in enumerate(line):
            way = -1 if turn in back else 1
            could = [b for b in range(SHORT, LONG + 1) if who_has_it(holds, at, b, way) == there and not any(b == other for other, _ in records)]
            if not could:
                break
            records.append((dice.choice(could), turn in back))
            at = there
        if len(records) < n:
            continue
        dice.shuffle(records)
        tries += 1
        # The fewer orders there are that work, the better.
        ways = len(orders(holds, first, records, best[0] if best else 30))
        if not best or ways < best[0]:
            best = ways, first, records
        if ways == 1:
            break
    return best[1:]


def _book(village):
    return dict(dict(now=None, number=0, good=0, had=[]), **(village.parcel or {}))


def start(village):
    book, today = _book(village), village.today()
    dice = random.Random(f"parcel {village.seed} {book['number']}")
    people = sorted((p for p in village.living() if p.age(today) >= 4 and not (p.you or p.guest or p.visiting)), key=lambda p: p.id)
    size, backwards = PARTIES[min(len(PARTIES) - 1, (book["good"] + 1) // 2)]
    if len(people) < size:
        raise ValueError("there aren’t enough people for a party")
    # It's for the children, if there are any. Grown-ups make up the numbers, and pretend to mind.
    young = [p for p in people if p.age(today) <= 12]
    whose = min([p for p in young if p.id not in book["had"]] or young or people, key=lambda p: (abs(chairs.how_far(p.born, today)), p.id))
    others = [p for p in people if p is not whose]
    dice.shuffle(others)
    others = sorted(others, key=lambda p: p.age(today) > 12)[:size - 1]
    dice.shuffle(others)
    who, people = [], [whose] + others
    # It's too easy if they all hang on to it for the same time, so look for what makes them most different.
    shown = max(([dice.choice(p.traits) for p in people] for _ in range(20)), key=lambda some: -max([HOLDS[t][0] for t in some].count(k) for k in (1, 2, 3)))
    for p, trait in zip(people, shown):
        hold, why = HOLDS[trait]
        who.append(dict(id=p.id, first=p.first, name=p.name, age=p.age(today), hold=hold, why=why))
    first, records = _party(dice, [w["hold"] for w in who], backwards)
    village.parcel = dict(book, number=book["number"] + 1, had=[*book["had"], whose.id][-HAD:],
                          now=dict(number=book["number"], who=who, first=first, records=[list(r) for r in records], present=dice.choice(PRESENTS), order=None))


def finish(village, number, order):
    """The party's over. "order" is which record you played first, and second, and so on."""
    book = _book(village)
    now = book["now"]
    if not now or type(number) is not int or number != now["number"] or now["order"]:
        raise ValueError("everybody’s gone home")
    if type(order) is not list or any(type(r) is not int for r in order) or sorted(order) != list(range(len(now["records"]))):
        raise ValueError("there are still some records that you haven’t played")
    holds, at, been = [w["hold"] for w in now["who"]], now["first"], []
    for r in order:
        beats, back = now["records"][r]
        at = who_has_it(holds, at, beats, -1 if back else 1)
        been.append(at)
    if len(set(been)) < len(been):
        raise ValueError("somebody’s had two goes, and somebody hasn’t had one")
    if been[-1]:
        raise ValueError("the present has gone to the wrong person")
    book["good"] += 1
    for i, w in enumerate(now["who"]):
        p = village.people.get(w["id"])
        if p and p.alive:
            resident.noticed(village, p, 2 if i else 6, "{me} did the music for pass the parcel, and everybody got a go" if i else "{me} did the music for pass the parcel, and it stopped on me")
    if book["good"] == STAR:
        village.tell("There have been five parties, and at every one of them the parcel has gone to the right person in the end. Nobody has said anything, but all of the parents have noticed.", "village", 3, [])
    village.parcel = dict(book, now=dict(now, order=list(order)))


def tally(village):
    book = _book(village)
    return book["good"], book["good"] >= STAR


def page(village):
    book = _book(village)
    good, star = tally(village)
    now = book["now"]
    if now and not now["order"]:
        now = {k: v for k, v in now.items() if k != "present"}                 # nobody knows yet
    return dict(now=now, good=good, star=star, need=STAR)
