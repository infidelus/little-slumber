"""
The supper in the village hall, and who sits where.

There is one long table with five chairs down each side, a radiator behind one of the sides,
and the kitchen hatch at one end. Ten people are coming, and every one of them has had a word
with you. What they want is true: they ask not to sit near whoever they really can't stand,
and if they can remember why, they will tell you. The plan is made by seating everybody
nicely first and then asking them what they like about it, so it can always be done.

It happens on the last Friday of the month, except in September, when it is the Harvest
Supper, and in December, when nobody could eat another thing. It uses dice of its own.
"""
import functools
import random
from datetime import date, timedelta

from . import almanac
from .people import JOBS

DAY = 1440
SEATS = 10                     # 0 to 4 down the side by the radiator, and 5 to 9 facing them. The hatch is at the end by 0 and 5
MOST_WISHES = 14
MOST_PAST = 24
TRIES, STEPS = 8, 6000         # how hard to look for a plan with not too many answers

# What people ask for. {a} is whoever is asking, {b} is somebody else, and {why} is something that really happened.
WISHES = {
    "beside": ["wants to be next to {b}.", "would like to sit next to {b}, and would like it to look like an accident.", "never gets the chance to talk to {b}, and wants to be next to them."],
    "between": ["wants to be between {b} and {c}, and will not say why.", "would like {b} on one side and {c} on the other."],
    "facing": ["wants to sit opposite {b}, so as to be able to see their face.", "would like to be opposite {b}. Next to them is no good. They mumble."],
    "apart": ["will not sit next to {b}, or opposite.", "does not mind where, as long as it is not beside {b}, or across from them.", "has nothing against {b}, but not next to them, and not opposite either."],
    "because": ["will not sit next to {b}, or opposite. It is about {why}.", "says not beside {b}, and not across from them. Nobody has forgotten {why}."],
    "far": ["wants at least two people’s worth of table between them and {b}.", "says that {b} hums while eating, and wants there to be two whole places between them, whichever side it is."],
    "end": ["needs to be on an end, because of a knee.", "wants an end, so as to be able to get out if there is a speech.", "is left-handed, and would like to be on an end."],
    "middle": ["does not want to be on an end. You miss things.", "will go anywhere except on an end, where the draught is."],
    "warm": ["feels the cold, and wants to be on the side with the radiator.", "would like to be on the radiator side."],
    "cool": ["does not want to be on the side with the radiator, after last time.", "would like the side that is away from the radiator."],
    "hatch": ["wants to be at the end by the kitchen hatch, where the seconds come from.", "is helping to carry, and needs to be at the hatch end."],
    "door": ["wants to be at the far end from the kitchen hatch, by the door.", "has to leave early for the dog, and wants the end by the door."],
}
NAMES = {1: "the Burns Supper", 2: "the Pie Supper", 3: "the Leek Supper", 4: "the Spring Supper", 5: "the Asparagus Supper", 6: "the Strawberry Supper", 7: "the Fish Supper", 8: "the Ploughman’s Supper", 9: "the Harvest Supper", 10: "the Pumpkin Supper", 11: "the Stew Supper"}
VERDICTS = [
    (1.0, "Every single person got the seat that they had asked for. Nobody knows what to complain about, and several people have gone home early."),
    (.85, "Nearly everybody was where they wanted to be, and the rest were very good about it, out loud."),
    (.6, "It was a pleasant evening, in places."),
    (.35, "There were some long silences, and somebody moved their chair."),
    (0, "It was over by nine. Nobody had pudding."),
]
NO_PLAN = "Nobody had finished the seating plan, so everybody sat in alphabetical order."
NO_PLANS = [NO_PLAN, "There was no seating plan, so everybody sat in alphabetical order, like a register.", "Nobody had said who was sitting where. They did it in alphabetical order, which took longer than the soup."]
BROKEN = {
    "beside": "{a} looked down the table at {b} all evening.", "between": "{a} was not between {b} and {c}, and has now said why.", "facing": "{a} had to lean out to see {b} at all, and got a sleeve in the gravy.",
    "apart": "{a} and {b} passed each other the salt without a word.", "because": "{a} and {b} have now had it out, during the soup.", "far": "{b} hummed. {a} put down their fork.",
    "end": "{a} could not get out, and four people had to stand up.", "middle": "{a} was on an end, and missed the whole story about the goat.", "warm": "{a} kept their coat on.", "cool": "{a} went the colour of the beetroot.",
    "hatch": "{a} watched the seconds come out of the hatch, and never reach them.", "door": "{a} climbed over the back of a chair at half past eight, and did not say good night.",
}


# -- the calendar ----------------------------------------------------------------
@functools.lru_cache(maxsize=256)
def coming(day, over=False):
    """When the next one is, counting today unless it is over."""
    day += timedelta(days=bool(over))
    while not any(e["key"] in ("supper", "harvest") for e in almanac.events_on(day)):
        day += timedelta(days=1)
    return day


def _event(village):
    return next((e for e in village.events if e["key"] in ("supper", "harvest")), None)


def begun(village):
    """Whether they have sat down."""
    event = _event(village)
    return bool(event) and event["start"] <= village.minute % DAY < event["end"]


# -- who is where ----------------------------------------------------------------
def beside(a, b):
    return a // 5 == b // 5 and abs(a - b) == 1


def facing(a, b):
    return abs(a - b) == 5


def kept(wish, at):
    """Whether somebody has got what they asked for. It is None while there is nobody in one of the seats that matters."""
    seats = [at.get(who) for who in [wish["who"]] + wish["others"]]
    if None in seats:
        return None
    me, *them = seats
    return {
        "beside": lambda: beside(me, them[0]), "between": lambda: beside(me, them[0]) and beside(me, them[1]), "facing": lambda: facing(me, them[0]),
        "apart": lambda: not beside(me, them[0]) and not facing(me, them[0]), "because": lambda: not beside(me, them[0]) and not facing(me, them[0]),
        "far": lambda: abs(me % 5 - them[0] % 5) >= 3, "end": lambda: me % 5 in (0, 4), "middle": lambda: me % 5 not in (0, 4),
        "warm": lambda: me < 5, "cool": lambda: me >= 5, "hatch": lambda: me % 5 == 0, "door": lambda: me % 5 == 4,
    }[wish["kind"]]()


def _answers(guests, wishes, most, fixed=None):
    """How many ways there are to please everybody, up to a point. Whoever is fussiest sits down first, after anybody who has no choice."""
    fixed = fixed or {}
    fuss = {g: sum(g == w["who"] or g in w["others"] for w in wishes) for g in guests}
    order = sorted(guests, key=lambda g: (g not in fixed, -fuss[g]))
    turn = {g: n for n, g in enumerate(order)}
    ready = [[w for w in wishes if max(turn[g] for g in [w["who"]] + w["others"]) == n] for n in range(len(order))]
    at, found, steps = {}, 0, 0

    def sit(n):
        nonlocal found, steps
        if n == len(order):
            found += 1
            return
        for seat in range(SEATS):
            if seat in at.values() or fixed.get(order[n], seat) != seat:
                continue
            steps += 1
            if found >= most or steps > STEPS:
                return
            at[order[n]] = seat
            if all(kept(w, at) for w in ready[n]):
                sit(n + 1)
            del at[order[n]]
    sit(0)
    return most if steps > STEPS else found


def _why(village, a, b):
    """Something that a holds against b, if it can be said in one breath."""
    return next((m[3] for m in reversed(a.memories) if m[1] == b.id and m[2] < 0 and len(m[3]) < 100 and not m[3].endswith((".", "?", "!"))), "")


def _ask(village, guests, dice, fixed=None, extra=MOST_WISHES - SEATS):
    """Seat everybody nicely, and then ask each of them what they would have liked. Anybody in `fixed` has a chair already."""
    people = [village.people[g] for g in guests]

    def cheer(order):
        total = 0
        for i, a in enumerate(order):
            for j, b in enumerate(order):
                if beside(i, j) or facing(i, j):
                    total += max(-40, min(40, a.relations.get(b.id, 0)))
        return total

    def seated():
        order = dice.sample(people, SEATS)
        for who, seat in (fixed or {}).items():
            was = next(i for i, p in enumerate(order) if p.id == who)
            order[was], order[seat] = order[seat], order[was]
        return order
    order = max((seated() for _ in range(80)), key=cheer)
    at = {p.id: i for i, p in enumerate(order)}
    wishes, used = [], {}

    def add(p, many):
        choices = []
        for q in order:
            if q is p:
                continue
            likes = p.relations.get(q.id, 0)
            if beside(at[p.id], at[q.id]) and likes > 10:
                choices.append(("beside", [q.id], 4))
            if facing(at[p.id], at[q.id]) and likes > 5:
                choices.append(("facing", [q.id], 4))
            if likes < -6 and not beside(at[p.id], at[q.id]) and not facing(at[p.id], at[q.id]):
                choices.append(("because", [q.id], 25) if _why(village, p, q) else ("apart", [q.id], 2))
                if abs(at[p.id] % 5 - at[q.id] % 5) >= 3:
                    choices.append(("far", [q.id], 4))
        next_to = [q.id for q in order if beside(at[p.id], at[q.id])]
        if len(next_to) == 2:
            choices.append(("between", dice.sample(next_to, 2), 3))
        column = at[p.id] % 5
        choices += [("warm" if at[p.id] < 5 else "cool", [], 1.5), ("end" if column in (0, 4) else "middle", [], 3 if column in (0, 4) else 1)]
        if column in (0, 4):
            choices.append(("hatch" if column == 0 else "door", [], 3))
        for _ in range(many):
            # Nobody asks for the same thing twice, and two people do not ask for the same thing about one another.
            left = [c for c in choices if not any(w["who"] == p.id and (w["kind"], w["others"]) == c[:2] or w["who"] in c[1] and p.id in w["others"] and w["kind"] == c[0] for w in wishes)
                    and used.get(c[0], 0) < 3 and not (c[0] in ("end", "hatch", "door") and any(w["who"] == p.id and w["kind"] in ("end", "hatch", "door") for w in wishes))
                    and not any(w["who"] == p.id and set(w["others"]) & set(c[1]) for w in wishes)]
            if left:
                kind, others, _ = dice.choices(left, [c[2] / (1 + used.get(c[0], 0)) for c in left])[0]
                used[kind] = used.get(kind, 0) + 1
                wishes.append(dict(who=p.id, kind=kind, others=others))
    asked = [p for p in people if p.id not in (fixed or {})]
    for p in dice.sample(asked, len(asked)):
        add(p, 1)
    for p in dice.sample(asked, extra):
        add(p, 1)
    return wishes


def _words(village, wishes, dice):
    names = {}
    for w in wishes:
        for g in [w["who"]] + w["others"]:
            names[g] = village.people[g].first
    decks = {}
    for w in wishes:
        if not decks.get(w["kind"]):
            decks[w["kind"]] = dice.sample(WISHES[w["kind"]], len(WISHES[w["kind"]]))
        others = dict(zip("bc", (names[o] for o in w["others"])))
        why = _why(village, village.people[w["who"]], village.people[w["others"][0]]) if w["kind"] == "because" else ""
        w["text"] = decks[w["kind"]].pop().format(why=why, **others)


def _may_come(village, p):
    late = JOBS[p.job][4] if p.job else 0
    return p.alive and not (p.guest or p.visiting or p.you) and village.is_adult(p) and late <= 18


def _next(village):
    event = _event(village)
    return coming(village.today(), over=bool(event) and village.minute % DAY >= event["end"])


def ready(village):
    """Whether there is a plan on the door already, for the right supper, with nobody on it who can't come."""
    plan, people = village.supper, village.people
    return bool(plan) and plan["day"] == _next(village).isoformat() and (begun(village) or all(g in people and people[g].alive for g in plan["guests"]))


def watch(village):
    """Called every ten minutes."""
    current(village)


def current(village):
    """The plan for the next supper. It goes up on the door of the hall as soon as the last one has come down."""
    plan, day = village.supper, _next(village)
    if ready(village):
        return plan
    able = sorted((p for p in village.living() if _may_come(village, p)), key=lambda p: p.id)
    past = plan["past"] if plan else []
    dice = random.Random(f"supper {village.seed} {day.isoformat()} {len(able)}")
    if len(able) < SEATS:
        village.supper = dict(day=day.isoformat(), guests=[], wishes=[], seats=[None] * SEATS, past=past)
        return village.supper
    guests = [p.id for p in dice.sample(able, SEATS)]
    best = None
    for _ in range(TRIES):
        wishes = _ask(village, guests, dice)
        many = _answers(guests, wishes, best[0] if best else 400)
        if many and (not best or many < best[0]):
            best = (many, wishes)
        if best and best[0] <= 12:
            break
    wishes = best[1] if best else wishes
    _words(village, wishes, dice)
    village.supper = dict(day=day.isoformat(), guests=guests, wishes=wishes, seats=[None] * SEATS, past=past)
    return village.supper


def _at(plan):
    return {who: seat for seat, who in enumerate(plan["seats"]) if who}


# -- what you can do about it ----------------------------------------------------
def sit(village, who, seat):
    """Put somebody in a chair. If there is somebody in it already, they change places."""
    plan = current(village)
    if begun(village):
        raise ValueError("they have all sat down. It is too late to move anybody now")
    if who not in plan["guests"]:
        raise ValueError("they are not coming")
    if seat is not None and (type(seat) is not int or not 0 <= seat < SEATS):
        raise ValueError("there is not a chair there")
    was = _at(plan).get(who)
    there = plan["seats"][seat] if seat is not None else None
    if was is not None:
        plan["seats"][was] = there
    if seat is not None:
        plan["seats"][seat] = who
    return {}


def clear(village):
    if begun(village):
        raise ValueError("they have all sat down. It is too late to move anybody now")
    current(village)["seats"] = [None] * SEATS
    return {}


# -- the night itself ------------------------------------------------------------
def going(village):
    """The people who have to be there, because there is a card with their name on it."""
    return current(village)["guests"]


def result(village):
    """How it went. This is called as they get up from the table."""
    plan = village.supper
    if not plan or plan["day"] != village.today().isoformat() or not plan["guests"]:
        return ""
    people, planned = village.people, None not in plan["seats"]
    if not planned:
        plan["seats"] = sorted(plan["guests"], key=lambda g: (people[g].first, g))
    at = _at(plan)
    happy = [kept(w, at) for w in plan["wishes"]]
    name = NAMES[village.today().month]
    dice, notes = random.Random(f"supper {village.seed} {plan['day']} after"), []
    for wish, pleased in zip(plan["wishes"], happy):
        a, others = people[wish["who"]], [people[o] for o in wish["others"]]
        a.mood += 8 if pleased else -6
        if not pleased:
            notes.append(BROKEN[wish["kind"]].format(a=a.first, **dict(zip("bc", (o.first for o in others)))))
            if wish["kind"] in ("apart", "because", "far"):
                village.recall(a, others[0], -8, f"{a.first} had to sit near {others[0].first} at {name}")
        elif wish["kind"] in ("beside", "between", "facing"):
            for other in others:
                village.recall(a, other, 9, f"{a.first} sat with {other.first} at {name}")
    share = sum(happy) / len(happy)
    plan["past"] = (plan["past"] + [dict(name=name, day=plan["day"], kept=sum(happy), of=len(happy), planned=planned, notes=notes)])[-MOST_PAST:]
    said = next(text for least, text in VERDICTS if share >= least)
    return " ".join(([] if planned else [NO_PLANS[village.today().month % len(NO_PLANS)]]) + [said] + ([dice.choice(notes)] if notes and share < 1 else []))


def finished(village):
    return None not in current(village)["seats"]


def page(village):
    plan, today = current(village), village.today()
    day, at, people = date.fromisoformat(plan["day"]), _at(plan), village.people
    ahead = (day - today).days
    name = NAMES[day.month]
    return dict(name=name[0].upper() + name[1:], day=f"{day:%A} {day.day} {day:%B}", ahead=ahead, begun=begun(village), seats=plan["seats"],
                guests=[dict(id=g, name=people[g].name, first=people[g].first, coat=people[g].coat, hat=people[g].hat, height=people[g].height, age=people[g].age(today)) for g in plan["guests"]],
                wishes=[dict(who=w["who"], others=w["others"], text=w["text"], kept=kept(w, at)) for w in plan["wishes"]],
                past=[dict(p, day="{0.day} {0:%B} {0.year}".format(date.fromisoformat(p["day"])), name=p["name"][0].upper() + p["name"][1:]) for p in reversed(plan["past"])])
