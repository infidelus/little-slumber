"""
One torch. Everybody's been out to look at the bats, and there's a plank to get back across.

It's the old puzzle about the people, the bridge and the lamp. The plank holds two, nobody will
go over it without the torch, and two people go at the speed of the slower one. How long
somebody takes depends on who they are. Later on there are two people who will stop and talk,
two who won't go near each other, and somebody small who can't be left by themselves.

The quickest way is found by looking at every possible way, nearest first. There are only ever
six people, so there are never more than a hundred and twenty-eight places to have got to.
"""
import heapq
import random
from functools import lru_cache
from itertools import combinations

from . import resident, words

STAR = 5
SPARE = 4                                   # minutes left in the battery, if you did it as quickly as it can be done
TALK = 3                                    # how much longer it takes two people who will talk all the way
NOT_SPEAKING = -15
SMALL = 8                                   # anybody younger than this can't be left alone in the dark
# How long it takes to go over the plank, and why, for anybody under each of these ages.
AGES = [(9, 2, "runs everywhere"), (18, 2, "has done this before"), (40, 3, "is quite steady"), (60, 4, "likes to take care"), (72, 6, "has a knee"), (82, 8, "has two knees"), (999, 10, "won’t be rushed, at {age}")]
# What sort of person they are makes a difference, too. Chatty people get a rule of their own.
WAYS = dict(
    daring=(-1, "doesn’t look down"), grumpy=(-1, "wants to get it over with"), shy=(-1, "would like to be at home"), nightowl=(-1, "can see in the dark"),
    dreamy=(2, "stops to look at the stars"), nosy=(1, "has to see what’s underneath"), proud=(1, "won’t be seen to hurry"), tidy=(1, "wipes both feet first"), early=(1, "should have been in bed hours ago"),
    kind=(1, "waits for the ducks"), honest=(1, "says at every step that it isn’t safe"), chatty=(1, "tells you about the last time"),
)
DARK = ["The torch went out when they were halfway over.", "The torch has gone yellow, and then brown, and then out.", "That was the end of the battery."]
HOME = ["Everybody’s across, and nobody’s wet.", "They’re all over. Somebody’s counted them twice.", "That’s everybody. The bats have gone back to what they were doing."]


def _book(village):
    return dict(dict(now=None, number=0, good=0, best=0), **(village.onetorch or {}))


def pace(p, today):
    """How many minutes somebody takes to go over the plank, and what there is to say about it."""
    age = p.age(today)
    _, takes, why = next(row for row in AGES if age < row[0])
    changes = [WAYS[t] for t in p.traits if t in WAYS]
    takes = max(1, takes + sum(c[0] for c in changes))
    # Whichever makes the most difference is the one that gets mentioned.
    return takes, why.format(age=age) if age >= 60 or not changes else max(changes, key=lambda c: abs(c[0]))[1]


def takes(now, who):
    """How long these people would take together."""
    return max(now["who"][i]["takes"] for i in who) + (TALK if sorted(who) == now["talk"] else 0)


def wont(now, over, who, back):
    """Why these people can't go now, or nothing if they can. `over` is everybody who's on the far side already."""
    people = now["who"]
    if sorted(who) == now["apart"]:
        return f"{people[who[0]]['first']} and {people[who[1]]['first']} aren’t speaking, and there’s only one plank"
    small = now["small"]
    if small is None:
        return ""
    if list(who) == [small]:
        return f"{people[small]['first']} is only {people[small]['age']}, and can’t go over alone"
    far = set(over) - set(who) if back else set(over) | set(who)
    for side in (far, set(range(len(people))) - far):
        if side == {small}:
            return f"{people[small]['first']} would be left alone in the dark, and is only {people[small]['age']}"
    return ""


def quickest(now, over=(), back=False):
    """The shortest time from here, and how to do it. It's (None, []) if it can't be done."""
    return _quickest(tuple((p["takes"], p["age"]) for p in now["who"]), tuple(now["talk"] or ()), tuple(now["apart"] or ()), now["small"], tuple(sorted(over)), back)


@lru_cache(maxsize=400)
def _quickest(people, talk, apart, small, over, back):
    now = dict(who=[dict(takes=t, age=a, first="") for t, a in people], talk=list(talk) or None, apart=list(apart) or None, small=small)
    everybody, waiting, seen = frozenset(range(len(people))), [(0, 0, [], frozenset(over), back)], set()
    count = 0                                                                  # so that two ways that are as quick are never compared any further
    while waiting:
        spent, _, way, far, back = heapq.heappop(waiting)
        if far == everybody:
            return spent, way
        if (far, back) in seen:
            continue
        seen.add((far, back))
        here = sorted(far if back else everybody - far)
        for who in [(i,) for i in here] + list(combinations(here, 2)):
            if not wont(now, far, who, back):
                count += 1
                heapq.heappush(waiting, (spent + takes(now, who), count, way + [list(who)], far - set(who) if back else far | set(who), not back))
    return None, []


def _party(village, number, done):
    """Who's been out to look at the bats. Of a good many possible parties, it's the one that makes the best puzzle."""
    today, dice = village.today(), random.Random(f"one torch {village.seed} {number}")
    people = sorted((p for p in village.living() if p.age(today) >= 5 and not (p.you or p.guest or p.visiting)), key=lambda p: p.id)
    size = 4 if done < 2 else 5 if done < 5 else 6
    if len(people) < size + 2:
        raise ValueError("there’s hardly anybody here to go out and look at bats")
    best, found = -1, None
    for _ in range(150):
        some = dice.sample(people, size)
        who = []
        for p in some:
            minutes, why = pace(p, today)
            who.append(dict(id=p.id, first=p.first, name=p.name, age=p.age(today), takes=minutes, why=why))
        pairs = list(combinations(range(size), 2))
        talk = [[a, b] for a, b in pairs if "chatty" in some[a].traits and "chatty" in some[b].traits]
        apart = [[a, b] for a, b in pairs if min(some[a].relations.get(some[b].id, 0), some[b].relations.get(some[a].id, 0)) <= NOT_SPEAKING]
        small = [i for i in range(size) if who[i]["age"] < SMALL]
        if len({p["first"] for p in who}) < size or len(talk) > 1 or len(apart) > 1 or len(small) > 1 or done < 1 and (talk or apart or small) or done < 3 and small:
            continue
        now = dict(who=who, talk=talk[0] if talk else None, apart=apart[0] if apart else None, small=small[0] if small else None)
        least, way = quickest(now)
        if least is None:
            continue
        times = sorted(p["takes"] for p in who)
        # The way that everybody tries first is for the quickest one to see all the others over. It's better if that's wrong.
        obvious = (size - 2) * times[0] + sum(times[1:])
        score = 6 * (least != obvious) + min(4, max(0, obvious - least)) + len(set(times)) + 2 * sum(bool(x) for x in (talk, apart, small)) * (done > 0) + dice.random()
        if score > best:
            best, found = score, dict(now, least=least)
    if not found:
        raise ValueError("it’s a cloudy night, and nobody’s gone. Try again tomorrow")
    return found


def start(village):
    book = _book(village)
    party = _party(village, book["number"], book["good"])
    village.onetorch = dict(book, number=book["number"] + 1, now=dict(party, number=book["number"], moves=[], helped=False, said="", done=False))


def _now(village, book):
    now = book["now"]
    return now if now and (now["done"] or all(p["id"] in village.people and village.people[p["id"]].alive for p in now["who"])) else None


def _standing(now):
    """Who's on the far side, whether the torch is, and how long it's been."""
    over, back, spent = set(), False, 0
    for who in now["moves"]:
        spent += takes(now, who)
        over = over - set(who) if back else over | set(who)
        back = not back
    return over, back, spent


def battery(now):
    return now["least"] + SPARE


def _out(village, number):
    book = _book(village)
    now = _now(village, book)
    if not now or now["done"] or type(number) is not int or number != now["number"]:
        raise ValueError("they’ve all gone home")
    return book, dict(now)


def go(village, number, who):
    """One or two people go over the plank, with the torch."""
    book, now = _out(village, number)
    over, back, spent = _standing(now)
    if type(who) is not list or not 1 <= len(who) <= 2 or any(type(i) is not int or not 0 <= i < len(now["who"]) for i in who) or len(set(who)) < len(who):
        raise ValueError("the plank holds two")
    if spent >= battery(now):
        raise ValueError("the torch has gone out")
    if any((i in over) != back for i in who):
        raise ValueError("the torch is on the other side")
    problem = wont(now, over, who, back)
    if problem:
        raise ValueError(problem)
    now.update(moves=[*now["moves"], sorted(who)], said="")
    over, back, spent = _standing(now)
    dice = random.Random(f"over the plank {village.seed} {number} {len(now['moves'])}")
    if spent > battery(now):
        now["said"] = dice.choice(DARK)
    elif len(over) == len(now["who"]):
        quick = spent == now["least"]
        now.update(done=True, said=dice.choice(HOME))
        book["good"] += 1
        if quick and not now["helped"]:
            book["best"] += 1
            if book["best"] == STAR:
                me = resident.you(village) if village.you else None
                village.tell(f"{me.name if me else 'Somebody'} has got five lots of people home in the dark, and not one of them could have been quicker. The torch is still going.", "village", 3, [me] if me else [])
        slow = max(now["who"], key=lambda p: p["takes"])
        resident.noticed(village, village.people[slow["id"]], 3, f"{{me}} got everybody home over the plank, and didn’t leave {slow['first']} until last")
    village.onetorch = dict(book, now=now)


def undo(village, number):
    """It didn't happen. The last ones come back again, and so does that bit of the battery."""
    book, now = _out(village, number)
    if not now["moves"]:
        raise ValueError("nobody’s gone anywhere yet")
    now.update(moves=now["moves"][:-1], said="")
    village.onetorch = dict(book, now=now)


def again(village, number):
    """Everybody goes back to the bats, and somebody finds another battery."""
    book, now = _out(village, number)
    now.update(moves=[], said="")
    village.onetorch = dict(book, now=now)


def help_them(village, number):
    """Somebody who's done it before says who ought to go next. It can't be the quickest without you having been told."""
    book, now = _out(village, number)
    over, back, spent = _standing(now)
    if spent >= battery(now):
        raise ValueError("it’s too late for that. The torch has gone out")
    least, way = quickest(now, over, back)
    who = [now["who"][i]["first"] for i in way[0]]
    late = spent + least > battery(now)
    now.update(helped=True, said=f"“{' and '.join(who)} ought to go next,” says somebody who’s done this before. " + ("“But it won’t last. I’d have done something else earlier on.”" if late else "“Don’t ask me why. Count.”"))
    village.onetorch = dict(book, now=now)


def leave(village):
    village.onetorch = dict(_book(village), now=None)


def tally(village):
    book = _book(village)
    return book["good"], book["best"] >= STAR


def page(village):
    book = _book(village)
    now, shown = _now(village, book), None
    if now:
        over, back, spent = _standing(now)
        who, rules = now["who"], []
        if now["talk"]:
            a, b = (who[i]["first"] for i in now["talk"])
            rules.append(dict(who=now["talk"], text=f"{a} and {b} will stop and talk. Together, they’ll take {words.NUMBERS[TALK]} minutes longer."))
        if now["apart"]:
            a, b = (who[i]["first"] for i in now["apart"])
            rules.append(dict(who=now["apart"], text=f"{a} and {b} aren’t speaking. They won’t go over together."))
        if now["small"] is not None:
            p = who[now["small"]]
            rules.append(dict(who=[now["small"]], text=f"{p['first']} is {words.NUMBERS[p['age']]}, and can’t go over alone, or be left alone on either side."))
        shown = dict(number=now["number"], who=[dict(p, over=i in over) for i, p in enumerate(who)], back=back, spent=spent, battery=battery(now), talk=now["talk"], extra=TALK, rules=rules,
                     moves=[dict(who=m, takes=takes(now, m), back=n % 2 == 1) for n, m in enumerate(now["moves"])], out=not now["done"] and spent >= battery(now), said=now["said"], done=now["done"],
                     quick=now["done"] and spent == now["least"], least=now["least"] if now["done"] else None, helped=now["helped"])
    good, star = tally(village)
    return dict(now=shown, good=good, best=book["best"], star=star, need=STAR)
