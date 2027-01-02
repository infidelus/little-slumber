"""
Borrowed, and never given back.

Everybody has got something in the shed that belongs to somebody else. Nobody likes to
mention it. You've got a wheelbarrow, and the kettle's on, and it all wants taking home
before the tea goes cold.

It's a small map of lanes, with a crossing every minute or so. The barrow only holds so
much, so it matters which doors you go to first. Every possible round is worked out here
beforehand, so that there's known to be a way of doing it, and so that going to whichever
door is the nearest isn't good enough.
"""
import heapq
import random

from . import resident

STAR = 5
HAD = 10
WIDE, HIGH = 5, 4
HOLDS = 3
# How many doors there are, and how many minutes there are to spare.
ROUNDS = [(4, 2), (5, 2), (6, 1), (6, 0)]
# What's been borrowed, and how much of the barrow it takes up.
THINGS = {
    "ladder": ("ladder", 3), "mower": ("lawnmower", 3), "tuba": ("tuba", 3), "deckchair": ("deckchair", 2), "bowl": ("punch bowl", 2), "sewing": ("sewing machine", 2), "cage": ("birdcage", 2), "accordion": ("accordion", 2),
    "umbrella": ("umbrella", 1), "tin": ("cake tin", 1), "spade": ("spade", 1), "kettle": ("other kettle", 1), "book": ("library book", 1), "torch": ("torch", 1),
}
# Why it hasn't gone back. {b} is whose it is.
WHY = dict(
    chatty="I did mean to take it back, and then I got talking.", nosy="I wanted to see whether {b} would ask.", kind="I’ve been looking after it. I’ve cleaned it twice.", grumpy="{b} knows where it is.",
    shy="I’ve been as far as the gate with it. Four times.", proud="I was under the impression that it was mine.", dreamy="What is it? How long have I had that?", tidy="It’s been on my list since the spring. It’s the only thing on my list.",
    daring="I might have bent it. It’s better bent.", honest="I borrowed it for an afternoon. That was three years ago. There’s no excuse.", early="I took it round at five in the morning, and nobody was up.", nightowl="I only ever remember at midnight.",
)
THANKS = ["{b} has looked at the {it}, and said “Oh. That’s where it was.”", "{b} had bought another {it}, and now has two, and has offered to lend {a} one.", "{b} says that there was never any hurry, and has locked it in the shed.",
          "{b} and {a} are both very relieved, and neither of them is going to mention it.", "{b} has put a label on the {it}.", "{b} would like it known that it was never about the {it}."]


def _lanes(dice):
    """Which crossings have a lane between them. All of them can be got to, but not always directly."""
    every = [((x, y), (x + 1, y)) for y in range(HIGH) for x in range(WIDE - 1)] + [((x, y), (x, y + 1)) for y in range(HIGH - 1) for x in range(WIDE)]
    dice.shuffle(every)
    lanes = list(every)
    for lane in every:
        if len(lanes) <= 22:
            break
        fewer = [other for other in lanes if other != lane]
        if len(walks(fewer, (0, 0))) == WIDE * HIGH:
            lanes = fewer
    return sorted(lanes)


def walks(lanes, start):
    """How many minutes it is to everywhere, from here."""
    beside = {}
    for a, b in lanes:
        beside.setdefault(a, []).append(b)
        beside.setdefault(b, []).append(a)
    far, edge = {start: 0}, [start]
    while edge:
        here = edge.pop(0)
        for there in beside.get(here, []):
            if there not in far:
                far[there] = far[here] + 1
                edge.append(there)
    return far


def best(far, first, whose, sizes):
    """The fewest minutes that it can possibly be done in. "far" is the minutes from each door to each other one, and "first" is from the start."""
    n = len(whose)
    # Each thing is still in the shed (0), in the barrow (1) or back at home (2).
    queue = [(first[door], door, (0,) * n) for door in range(n)]
    heapq.heapify(queue)
    seen = set()
    while queue:
        spent, here, things = heapq.heappop(queue)
        things = tuple(2 if t == 1 and whose[i] == here else t for i, t in enumerate(things))
        if (here, things) in seen:
            continue
        seen.add((here, things))
        if all(t == 2 for t in things):
            return spent
        could = [things]
        if things[here] == 0 and sum(sizes[i] for i, t in enumerate(things) if t == 1) + sizes[here] <= HOLDS:
            could.append(tuple(1 if i == here else t for i, t in enumerate(things)))
        for after in could:
            for door in range(n):
                if door != here and (door, after) not in seen:
                    heapq.heappush(queue, (spent + far[here][door], door, after))


def nearest(far, first, whose, sizes):
    """How long it takes somebody who always goes to the nearest door that's any use, and picks up whatever will go in."""
    n, things, spent, here = len(whose), [0] * len(whose), 0, None
    while not all(t == 2 for t in things):
        room = HOLDS - sum(sizes[i] for i, t in enumerate(things) if t == 1)
        useful = [door for door in range(n) if door != here and (any(t == 1 and whose[i] == door for i, t in enumerate(things)) or things[door] == 0 and sizes[door] <= room)]
        door = min(useful, key=lambda d: ((first if here is None else far[here])[d], d))
        spent += (first if here is None else far[here])[door]
        here = door
        things = [2 if t == 1 and whose[i] == here else t for i, t in enumerate(things)]
        if things[here] == 0 and sum(sizes[i] for i, t in enumerate(things) if t == 1) + sizes[here] <= HOLDS:
            things[here] = 1
    return spent


def _round(dice, doors, spare):
    while True:
        lanes = _lanes(dice)
        spots = dice.sample([(x, y) for y in range(HIGH) for x in range(WIDE)], doors + 1)
        start, spots = spots[0], spots[1:]
        whose = dice.sample(range(doors), doors)
        if any(i == w for i, w in enumerate(whose)):
            continue
        things = dice.sample(sorted(THINGS), doors)
        sizes = [THINGS[t][1] for t in things]
        if not 1 <= sizes.count(3) <= 2 or 1 not in sizes:
            continue
        far = [[walks(lanes, a)[b] for b in spots] for a in spots]
        first = [walks(lanes, start)[b] for b in spots]
        fewest = best(far, first, whose, sizes)
        if nearest(far, first, whose, sizes) > fewest + spare:
            return lanes, start, spots, whose, things, fewest


def _lenders(village):
    """One grown-up from each house."""
    found = {}
    for p in sorted(village.living(), key=lambda p: p.id):
        if village.is_adult(p) and p.home != "pub" and not (p.you or p.guest or p.visiting):
            found.setdefault(p.home, []).append(p)
    return [found[home] for home in sorted(found)]


def _book(village):
    return dict(dict(now=None, number=0, good=0, had=[]), **(village.givingback or {}))


def start(village):
    book = _book(village)
    homes = _lenders(village)
    doors, spare = ROUNDS[min(len(ROUNDS) - 1, (book["good"] + 1) // 2)]
    if len(homes) < doors:
        raise ValueError("there aren’t enough people about for anybody to have borrowed anything")
    dice = random.Random(f"barrow {village.seed} {book['number']}")
    people = [dice.choice(home) for home in homes]
    dice.shuffle(people)
    people = sorted(people, key=lambda p: p.id in book["had"])[:doors]
    lanes, at, spots, whose, things, fewest = _round(dice, doors, spare)
    rows = [dict(id=p.id, first=p.first, at=list(spots[i]), thing=things[i], whose=whose[i], why=WHY[dice.choice(p.traits)].format(b=people[whose[i]].first)) for i, p in enumerate(people)]
    village.givingback = dict(book, number=book["number"] + 1, had=[*book["had"], *(p.id for p in people)][-HAD:],
                              now=dict(number=book["number"], lanes=[[list(a), list(b)] for a, b in lanes], start=list(at), doors=rows, fewest=fewest, tea=fewest + spare, steps=None, took=None, said=""))


def follow(now, steps):
    """Go round with the barrow. Each step is a door, and whether you take what's there. This gives the minutes, and how many things got home."""
    doors = now["doors"]
    lanes = [(tuple(a), tuple(b)) for a, b in now["lanes"]]
    here, spent, things, done = tuple(now["start"]), 0, [0] * len(doors), -1
    for door, take in steps:
        there = tuple(doors[door]["at"])
        if there == here:
            raise ValueError("you’re already there")
        spent += walks(lanes, here)[there]
        here = there
        things = [2 if t == 1 and doors[i]["whose"] == door else t for i, t in enumerate(things)]
        if take:
            if things[door] or sum(THINGS[doors[i]["thing"]][1] for i, t in enumerate(things) if t == 1) + THINGS[doors[door]["thing"]][1] > HOLDS:
                raise ValueError("it won’t go in the barrow")
            things[door] = 1
    return spent, things.count(2)


def finish(village, number, steps):
    book = _book(village)
    now = book["now"]
    if not now or type(number) is not int or number != now["number"] or now["steps"]:
        raise ValueError("the barrow has been put away")
    if type(steps) is not list or not 1 <= len(steps) <= 60 or any(type(s) is not list or len(s) != 2 or type(s[0]) is not int or not 0 <= s[0] < len(now["doors"]) or type(s[1]) is not bool for s in steps):
        raise ValueError("there’s nobody at that door")
    spent, home = follow(now, steps)
    if home < len(now["doors"]):
        raise ValueError("there’s still something that hasn’t gone home")
    if spent > now["tea"]:
        raise ValueError("the tea’s gone cold")
    dice = random.Random(f"thanks {village.seed} {number}")
    row = dice.choice(now["doors"])
    said = dice.choice(THANKS).format(a=row["first"], b=now["doors"][row["whose"]]["first"], it=THINGS[row["thing"]][0])
    book["good"] += 1
    for row in now["doors"]:
        borrower, lender = village.people.get(row["id"]), village.people.get(now["doors"][row["whose"]]["id"])
        if borrower and lender and borrower.alive and lender.alive:
            village.adjust(lender, borrower, 2)
            resident.noticed(village, lender, 3, f"{{me}} brought my {THINGS[row['thing']][0]} back from {borrower.first}’s")
    if book["good"] == STAR:
        village.tell("Everything that anybody has borrowed is back where it belongs, for the first time since records began. Somebody has already asked to borrow the wheelbarrow.", "village", 3, [])
    village.givingback = dict(book, now=dict(now, steps=[list(s) for s in steps], took=spent, said=said))


def tally(village):
    book = _book(village)
    return book["good"], book["good"] >= STAR


def page(village):
    book = _book(village)
    good, star = tally(village)
    now = dict(book["now"]) if book["now"] else None
    if now and not now["steps"]:
        del now["fewest"]
    return dict(now=now, good=good, star=star, need=STAR, holds=HOLDS, things={k: dict(name=v[0], size=v[1]) for k, v in THINGS.items()})
