"""Odd one out.

Four people who live here. Three of them have got something in common, and the fourth hasn't. It might be the colour of their coats, or it
might be that they all live in the same house, or that none of them has ever been known to smile. You can go and look them up, which isn't cheating.
It's what everybody else here does.

The first two of the day can be seen from where you're standing. The next two are about what people do, and the last two you'd only know
if you knew them. Every set is checked, so that there isn't some other way of looking at it which would pick out a different person.
"""
import random
from collections import defaultdict

from . import words
from .people import JOBS

DAY = 1440
ROUNDS, TRIES = 6, 500
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
# What there is to have in common, at each point in the day.
LOOKS, DOES, KNOWS = ("coat", "hat", "letter"), ("hobby", "family", "house"), ("month", "trait", "dog", "over")
HINTS = {
    "coat": "You can see it from here.", "hat": "You can see it from here, if you look up.", "letter": "It’s about their names.", "hobby": "It’s about what they do when nobody’s making them.",
    "family": "It’s about their names, but not their first ones.", "house": "It’s about where they live.", "month": "It’s in the birthday book.", "trait": "It’s about what they’re like.", "dog": "It’s about who else lives with them.", "over": "It’s about how long they’ve been here. In general, that is.",
}
TRAITS = {
    "chatty": ("are all chatty", "isn’t, particularly"), "nosy": ("are all nosy", "minds {their} own business, or says so"), "kind": ("are all kind", "has never been accused of it"), "grumpy": ("are all grumpy", "has been known to smile"),
    "shy": ("are all shy", "isn’t"), "proud": ("are all proud", "isn’t, and would like you to know it"), "dreamy": ("are all dreamy", "is usually listening"), "tidy": ("are all tidy", "has a drawer that won’t shut"),
    "daring": ("are all daring", "would rather have a sit-down"), "honest": ("are all honest", "says that {their} first thought is usually to be polite"), "early": ("are all up before the birds", "isn’t"), "nightowl": ("are all up half the night", "is in bed by ten"),
}
RIGHT = ["Yes.", "That’s the one.", "Quite right.", "Got it."]
WRONG = ["No, it wasn’t {a}.", "Not {a}.", "It could have been {a}, but it isn’t."]
STARRED = "{a} got six out of six at Odd One Out, and knows more about everybody than is altogether comfortable."


def _book(village):
    return {**dict(day=-1, rounds=[], answers=[], right=0, best=0), **(village.oddone or {})}


def _about(village, p):
    """Everything that somebody might turn out to share with three other people, as [(what sort of thing, which one)]."""
    work, age = JOBS[p.job][1] if p.job in JOBS else "", p.age(village.today())
    facts = {("coat", p.coat), ("hat", p.hat), ("letter", p.first[0].upper()), ("hobby", p.hobby), ("family", p.last), ("house", p.home), ("month", p.born[5:7]), ("dog", bool(p.dog)), ("over", age >= 70), ("grown", age >= 16), ("says", p.they)}
    return facts | {("trait", t) for t in p.traits} | ({("work", work)} if work not in ("", "home", "rounds") else set())


def odd_ones(facts):
    """Everybody who could be called the odd one out, and why. `facts` is four sets, one for each person."""
    count = defaultdict(list)
    for n, one in enumerate(facts):
        for fact in one:
            count[fact].append(n)
    return {fact: 6 - sum(who) for fact, who in count.items() if len(who) == 3}


def _tell(village, kind, value, three, odd):
    """The explanation, for when it's all over."""
    names, d = f"{three[0].first}, {three[1].first} and {three[2].first}", odd.first
    have = {"coat": lambda: (f"have all got {value} coats", f"{d}’s is {odd.coat}"), "hat": lambda: ("have all come out without a hat" if value == "no hat at all" else f"are all wearing {value}", f"{d} has {'got ' if odd.hat != 'no hat at all' else ''}{odd.hat}"),
            "letter": lambda: (f"all begin with {value}", f"{d} doesn’t"), "hobby": lambda: (f"all spend their time on {value}", f"with {d}, it’s {odd.hobby}"),
            "family": lambda: (f"are all called {value}", f"{d} is called {odd.last}"), "house": lambda: (f"all live at {village.place_name(value)}", f"{d} lives at {village.place_name(odd.home)}"),
            "month": lambda: (f"all have their birthdays in {MONTHS[int(value) - 1]}", f"{d}’s is in {MONTHS[int(odd.born[5:7]) - 1]}"), "trait": lambda: (TRAITS[value][0], f"{d} {TRAITS[value][1].format(their=odd.their)}"),
            "dog": lambda: ("have all got a dog", f"{d} hasn’t") if value else ("haven’t got a dog between them", f"{d} has got {odd.dog}"), "over": lambda: ("are all over seventy", f"{d} isn’t, yet") if value else ("are all under seventy", f"{d} isn’t")}[kind]()
    return f"{names} {have[0]}, and {have[1]}."


def _one(village, dice, people, facts, kinds, used):
    """One set of four, or nothing, if there isn't one to be had."""
    groups = defaultdict(list)
    for p in people:
        for kind, value in sorted(facts[p.id], key=str):
            if kind in kinds and kind not in used:
                groups[kind, value].append(p)
    groups = {fact: some for fact, some in groups.items() if len(some) >= 3 and len(some) < len(people)}
    sorts = sorted({kind for kind, _ in groups})
    for _ in range(TRIES if sorts else 0):
        kind = dice.choice(sorts)                       # first the sort of thing, or it would nearly always be what they're like
        value = dice.choice(sorted((v for k, v in groups if k == kind), key=str))
        some = groups[kind, value]
        three, odd = dice.sample(some, 3), dice.choice([p for p in people if p not in some])
        if len({p.first for p in [*three, odd]}) < 4:
            continue
        four = [*three, odd]
        found = odd_ones([facts[p.id] for p in four])
        if set(found.values()) == {3}:
            dice.shuffle(four)
            return dict(ids=[p.id for p in four], names=[[p.first, p.name] for p in four], odd=four.index(odd), kind=kind, why=_tell(village, kind, value, three, odd))
    return None


def deal(village):
    """Today's. There are six of them, or as near to it as the village can manage."""
    book, day = _book(village), village.minute // DAY
    if book["day"] == day:
        raise ValueError("you’ve got today’s already")
    dice = random.Random(f"odd one out {village.seed} {day}")
    people = [p for p in sorted(village.living(), key=lambda p: p.id) if not (p.you or p.guest or p.visiting) and p.home != "pub"]
    facts, rounds, used = {p.id: _about(village, p) for p in people}, [], set()
    for n in range(ROUNDS):
        one = None
        for kinds in ((LOOKS, DOES, KNOWS)[n // 2], LOOKS + DOES + KNOWS):
            one = one or _one(village, dice, people, facts, kinds, used)
        if one:
            used.add(one["kind"])
            rounds.append(one)
    if not rounds:
        raise ValueError("there aren’t enough people here to be different from")
    village.oddone = dict(book, day=day, rounds=rounds, answers=[])


def say(village, day, number, who):
    book = _book(village)
    if type(day) is not int or day != book["day"] or type(number) is not int or number != len(book["answers"]) or number >= len(book["rounds"]):
        raise ValueError("they’ve all gone home. Have another look")
    if type(who) is not int or not 0 <= who < 4:
        raise ValueError("there are only four of them")
    answers = [*book["answers"], who]
    right = sum(a == one["odd"] for a, one in zip(answers, book["rounds"]))
    done = len(answers) == len(book["rounds"]) == ROUNDS and right == ROUNDS
    if done and book["best"] < ROUNDS:
        me = next((p for p in village.living() if p.you), None)
        village.tell(STARRED.format(a=me.first if me else "Somebody"), "village", 3, [me] if me else [])
    village.oddone = dict(book, answers=answers, right=book["right"] + (who == book["rounds"][number]["odd"]), best=max(book["best"], right))


def tally(village):
    book = _book(village)
    return book["right"], book["best"] >= ROUNDS


def page(village):
    book = _book(village)
    day, past = village.minute // DAY, []
    for n, (one, answer) in enumerate(zip(book["rounds"], book["answers"])):
        dice, right = random.Random(f"well {village.seed} {book['day']} {n}"), answer == one["odd"]
        past.append(dict(ids=one["ids"], names=one["names"], odd=one["odd"], answer=answer, right=right, said=(dice.choice(RIGHT) if right else dice.choice(WRONG).format(a=one["names"][answer][0])) + " " + one["why"]))
    n = len(past)
    now = dict(number=n, ids=book["rounds"][n]["ids"], names=book["rounds"][n]["names"], hint=HINTS[book["rounds"][n]["kind"]]) if n < len(book["rounds"]) else None
    return dict(day=book["day"], fresh=book["day"] != day, now=now, past=past, many=len(book["rounds"]), today=sum(one["right"] for one in past), right=book["right"], best=book["best"], star=tally(village)[1], need=ROUNDS)
